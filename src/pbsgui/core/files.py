"""Dateien eines Snapshots durchsuchen und gezielt wiederherstellen (File-Level-Restore).

Der Client kann kein Teil-Restore: Der Dateibaum kommt aus `catalog dump` (der Client entschlüsselt den Katalog
selbst, daher geht das auch bei verschlüsselten Backups), die Daten werden per `mount` (FUSE, schreibgeschützt)
gelesen und die gewählten Pfade kopiert. Optional kann an den Originalort zurückgeschrieben werden, aber nur
innerhalb des Home-Verzeichnisses und mit Sicherheitskopie der überschriebenen Dateien.
"""
from __future__ import annotations

import os
import re
import shutil
import stat
import subprocess
import tempfile
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable, Iterator

from ..i18n import tr
from .client import ClientError, PbsClient
from .models import Profile, Snapshot, logical_archive


class FilesError(RuntimeError):
    pass


# -- Katalog ----------------------------------------------------------------------------------
@dataclass(slots=True)
class CatalogEntry:
    kind: str            # "d" Ordner, "f" Datei, "l" Symlink, andere (Sockets, Geräte …)
    path: str            # innerhalb des Archivs, mit führendem "/" (Wurzel = "/")
    size: int | None = None
    mtime: str = ""

    @property
    def name(self) -> str:
        return self.path.rsplit("/", 1)[-1] or "/"

    @property
    def parent(self) -> str:
        p = self.path.rsplit("/", 1)[0]
        return p or "/"


_ESC = {"\\": "\\", '"': '"', "'": "'", "n": "\n", "t": "\t", "r": "\r", "0": "\0"}


def unescape(s: str) -> str:
    """Rust-Debug-Quoting des Clients: \\\\ \\" \\' \\n \\t \\r \\0 und \\u{…}; Unicode steht unmaskiert da.

    Bytes, die kein gültiges UTF-8 sind (alte Latin-1-Namen), schreibt Rust als \\xNN. Sie werden so zurückgegeben, wie Python
    solche Dateinamen selbst darstellt (surrogateescape): nur dann findet sich die Datei im eingehängten Archiv wieder."""
    if "\\" not in s:                # der Normalfall; die Schleife unten kostet bei einer Million Einträgen viele Sekunden
        return s
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            n = s[i + 1]
            if n == "u" and s[i + 2:i + 3] == "{":
                end = s.index("}", i)
                out.append(chr(int(s[i + 3:end], 16)))
                i = end + 1
                continue
            if n == "x" and len(s) >= i + 4 and all(h in "0123456789abcdefABCDEF" for h in s[i + 2:i + 4]):
                b = int(s[i + 2:i + 4], 16)
                out.append(chr(b if b < 0x80 else 0xDC00 + b))
                i += 4
                continue
            out.append(_ESC.get(n, n))
            i += 2
            continue
        out.append(c)
        i += 1
    return "".join(out)


_LINE = re.compile(r'^(?P<kind>\S) "(?P<path>(?:[^"\\]|\\.)*)"(?:\s+(?P<size>\d+)\s+(?P<mtime>\S+))?\s*$')


def iter_catalog(lines: Iterable[str], hint: Callable[[str], bool] | None = None) -> Iterator[tuple[str, CatalogEntry]]:
    """`catalog dump`-Zeilen -> (Archivname, Eintrag), einer nach dem anderen und ohne den ganzen Baum im Speicher zu halten.

    `hint` sortiert Zeilen vor dem Zerlegen aus (siehe `line_hint`): bei der Suche über viele große Snapshots zählt das.
    """
    for line in lines:
        if hint is not None and not hint(line):
            continue
        m = _LINE.match(line.rstrip("\n"))
        if not m:
            continue
        path = unescape(m["path"])
        if not path.startswith("./"):
            continue
        parts = path[2:].split("/", 1)
        archive = logical_archive(parts[0]) or parts[0].removesuffix(".didx").removesuffix(".fidx")
        inner = "/" + (parts[1] if len(parts) > 1 else "")
        yield archive, CatalogEntry(m["kind"], inner, int(m["size"]) if m["size"] else None, m["mtime"] or "")


def parse_catalog(text: str) -> dict[str, list[CatalogEntry]]:
    """`catalog dump`-Ausgabe -> {Archivname: Einträge}. Oberste Ebene des Katalogs sind die Archive (`x.pxar.didx`)."""
    archives: dict[str, list[CatalogEntry]] = {}
    for archive, entry in iter_catalog(text.splitlines()):
        archives.setdefault(archive, []).append(entry)
    return archives


def name_test(pattern: str) -> Callable[[str], bool]:
    """Prüft einen kleingeschriebenen Dateinamen: `*` und `?` als Platzhalter, sonst Teilstring."""
    pat = pattern.lower()
    if any(ch in pat for ch in "*?"):
        rx = re.compile(re.escape(pat).replace(r"\*", ".*").replace(r"\?", "."))
        return lambda name: rx.fullmatch(name) is not None
    return lambda name: pat in name


def line_hint(text: str, fold: bool = False) -> Callable[[str], bool] | None:
    """Schneller Vorfilter für Katalogzeilen: Kommt `text` nicht in der Zeile vor, kann der Name ihn nicht enthalten.

    Das stimmt nur für Zeichen, die der Client nie maskiert, also druckbares ASCII ohne \\ " und '. Für alles andere
    (und für leeren Text) gibt es keinen Vorfilter. `text` darf Platzhalter enthalten: benutzt wird das längste feste Stück.
    """
    chunk = max(re.split(r"[*?]", text) if fold else [text], key=len)
    if not chunk or not chunk.isascii() or not chunk.isprintable() or any(c in chunk for c in "\\\"'"):
        return None
    if fold:
        chunk = chunk.lower()
        return lambda line: chunk in line.lower()
    return lambda line: chunk in line


class Catalog:
    """Dateibaum eines Archivs mit schnellem Zugriff auf den Inhalt eines Ordners."""

    def __init__(self, entries: list[CatalogEntry]):
        self.entries = entries
        self.by_path = {e.path: e for e in entries}
        self._children: dict[str, list[CatalogEntry]] = {}
        for e in entries:
            if e.path != "/":
                self._children.setdefault(e.parent, []).append(e)
        for kids in self._children.values():
            kids.sort(key=lambda e: (e.kind != "d", e.name.lower()))

    def children(self, path: str = "/") -> list[CatalogEntry]:
        return self._children.get(path or "/", [])

    def walk(self, path: str) -> Iterator[CatalogEntry]:
        """Eintrag und alles darunter."""
        root = self.by_path.get(path)
        if root:
            yield root
        stack = [path]
        while stack:
            for c in self._children.get(stack.pop(), []):
                yield c
                if c.kind == "d":
                    stack.append(c.path)

    def search(self, pattern: str, limit: int = 500) -> list[CatalogEntry]:
        """Groß-/Kleinschreibung egal; `*` und `?` als Platzhalter, sonst Teilstring des Namens."""
        test = name_test(pattern)
        out = []
        for e in self.entries:
            if e.path != "/" and test(e.name.lower()):
                out.append(e)
                if len(out) >= limit:
                    break
        return out

    def count(self, paths: list[str]) -> tuple[int, int]:
        """(Dateien, Bytes) der Auswahl inklusive Unterordnern."""
        files = size = 0
        seen: set[str] = set()
        for p in paths:
            for e in self.walk(p):
                if e.path not in seen and e.kind != "d":
                    seen.add(e.path)
                    files += 1
                    size += e.size or 0
        return files, size


def load_catalog(client: PbsClient, snapshot: Snapshot) -> dict[str, Catalog]:
    return {name: Catalog(entries) for name, entries in parse_catalog(client.catalog(snapshot)).items()}


# -- Einhängen -----------------------------------------------------------------------------------
def _fusermount() -> list[str]:
    return [os.environ.get("PBSGUI_FUSERMOUNT") or shutil.which("fusermount3") or "fusermount", "-u"]


@contextmanager
def mounted(client: PbsClient, snapshot: Snapshot, archive: str, timeout: float = 30) -> Iterator[Path]:
    """Hängt ein Archiv schreibgeschützt per FUSE ein und hängt es am Ende sicher wieder aus."""
    if not archive.endswith(".pxar"):
        raise FilesError(tr("{0} ist kein Datei-Archiv (.pxar)", archive))
    mp = Path(tempfile.mkdtemp(prefix="pbsgui-mnt-"))
    try:
        try:
            client.mount(snapshot, archive, str(mp))
        except ClientError as e:
            raise FilesError(tr("Einhängen fehlgeschlagen: {0} (ist FUSE installiert? `fusermount3` nötig)", e)) from None
        end = time.time() + timeout
        while not (os.path.ismount(mp) or any(mp.iterdir()) or mp.is_symlink()) and time.time() < end:
            time.sleep(0.2)
        yield mp
    finally:
        for flag in ([], ["-z"]):                 # normal, dann lazy
            r = subprocess.run([*_fusermount(), *flag, str(mp)], capture_output=True)
            if r.returncode == 0:
                break
        try:
            mp.unlink() if mp.is_symlink() else mp.rmdir()
        except OSError:
            pass


# -- Kopieren -------------------------------------------------------------------------------------
@dataclass
class CopyResult:
    copied: int = 0
    skipped: list[str] = field(default_factory=list)
    safety_copies: int = 0
    safety_dir: Path | None = None
    bytes: int = 0
    denied: int = 0        # davon übersprungen, weil dieser Benutzer sie im Archiv nicht lesen darf


def _within(path: Path, root: Path) -> bool:
    try:
        path.resolve(strict=False).relative_to(root.resolve())
        return True
    except ValueError:
        return False


def _copy_file(src: Path, dest: Path) -> None:
    """Atomar: erst neben das Ziel schreiben, dann ersetzen (auch bei schreibgeschützten Dateien)."""
    tmp = dest.with_name(dest.name + f".pbsgui-{os.getpid()}.tmp")
    try:
        shutil.copy2(src, tmp, follow_symlinks=False)
        os.replace(tmp, dest)
    finally:
        tmp.unlink(missing_ok=True)


def copy_selection(src_root: Path, rels: list[str], dest_root: Path, *, overwrite: bool = False,
                   confine: Path | None = None, safety_dir: Path | None = None,
                   on_line: Callable[[str], None] = lambda _l: None) -> CopyResult:
    """Kopiert die gewählten Pfade (mit Pfadstruktur) von src_root nach dest_root.

    overwrite=False: vorhandene Dateien bleiben unangetastet (übersprungen).
    overwrite=True : vorhandene Dateien werden ersetzt; vorher wandert die alte Fassung nach safety_dir.
    confine: Zielpfade müssen (nach Auflösen von Symlinks) darin liegen, sonst wird abgebrochen.
    """
    res = CopyResult(safety_dir=safety_dir)
    src_root = Path(src_root)
    if confine is None:
        confine = Path(dest_root)        # ohne Vorgabe: nie aus dem Zielordner heraus (".." oder Links im Ziel)

    def dest_for(rel: str) -> Path:
        return dest_root / rel.lstrip("/")

    def guard(dest: Path) -> None:
        # Das Ziel selbst darf der erlaubte Ordner sein; sonst muss der (aufgelöste) Elternordner darin liegen,
        # damit ein Symlink im Ziel nie aus dem Bereich herausführen kann.
        if dest.resolve(strict=False) == confine.resolve() or _within(dest.parent, confine):
            return
        raise FilesError(tr("Zielpfad liegt außerhalb des erlaubten Bereichs: {0}", dest))

    def one(src: Path, rel: str) -> None:
        dest = dest_for(rel)
        guard(dest)
        st = src.lstat()
        if not stat.S_ISLNK(st.st_mode) and not os.access(src, os.R_OK | (os.X_OK if stat.S_ISDIR(st.st_mode) else 0)):
            res.skipped.append(tr("{0} (kein Zugriff: nur mit Administrator-Rechten lesbar)", rel))
            res.denied += 1
            return
        if stat.S_ISDIR(st.st_mode):
            dest.mkdir(parents=True, exist_ok=True)
            guard(dest / "x")
            for child in sorted(src.iterdir()):
                one(child, f"{rel.rstrip('/')}/{child.name}")
            try:
                shutil.copystat(src, dest, follow_symlinks=False)
            except OSError:
                pass
            return
        if not (stat.S_ISREG(st.st_mode) or stat.S_ISLNK(st.st_mode)):
            res.skipped.append(tr("{0} (Sonderdatei)", rel))
            return
        dest.parent.mkdir(parents=True, exist_ok=True)
        guard(dest)
        if os.path.lexists(dest):
            if not overwrite:
                res.skipped.append(tr("{0} (existiert schon)", rel))
                return
            if os.path.isdir(dest) and not os.path.islink(dest):
                res.skipped.append(tr("{0} (am Ziel ist ein Ordner)", rel))
                return
            if safety_dir is not None:                    # alte Fassung sichern, bevor sie ersetzt wird
                keep = safety_dir / rel.lstrip("/")
                keep.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(dest, keep, follow_symlinks=False)
                res.safety_copies += 1
        if stat.S_ISLNK(st.st_mode):
            if os.path.lexists(dest):
                dest.unlink()
            os.symlink(os.readlink(src), dest)
        else:
            _copy_file(src, dest)
            res.bytes += st.st_size
        res.copied += 1

    for rel in rels:
        src = src_root / rel.lstrip("/")
        # Pfade kommen aus dem Katalog des Servers: ".." oder ein Ordner-Link im Archiv dürfen nie auf Dateien dieses Rechners zeigen
        if ".." in Path(rel).parts or not (src == src_root or _within(src.parent, src_root)):
            raise FilesError(tr("Pfad liegt außerhalb des Archivs: {0}", rel))
        try:
            os.lstat(src)
        except PermissionError:      # liegt im Archiv, gehört aber einem anderen Benutzer (z. B. root bei einem Vollbackup)
            res.skipped.append(tr("{0} (kein Zugriff: nur mit Administrator-Rechten lesbar)", rel))
            res.denied += 1
            continue
        except OSError:
            res.skipped.append(tr("{0} (nicht im Archiv)", rel))
            continue
        on_line(tr("Kopiere {0}", rel))
        one(src, rel)
    return res


# -- Originalort (nur Home) -------------------------------------------------------------------------
@dataclass
class OriginalPath:
    rel: str
    dest: Path
    in_home: bool
    exists: bool


def archive_origin(profile: Profile, archive: str) -> str | None:
    """Ursprünglicher Quellordner eines Archivs (z. B. home-david.pxar -> /home/david)."""
    for spec in profile.archive_specs():
        name, _, source = spec.partition(":")
        if name == archive:
            return source
    return None


def map_to_original(profile: Profile, archive: str, rels: list[str], home: Path | None = None) -> list[OriginalPath]:
    """Wohin würden die Pfade am Originalort zurückgeschrieben, und liegen sie im Home-Verzeichnis?"""
    home = (home or Path.home()).resolve()
    origin = archive_origin(profile, archive)
    if origin is None:
        raise FilesError(tr("Der Originalort von {0} ist unbekannt: Zurückschreiben nicht möglich", archive))
    out = []
    for rel in rels:
        dest = Path(os.path.normpath(Path(origin) / rel.lstrip("/")))
        out.append(OriginalPath(rel, dest, _within(dest, home), os.path.lexists(dest)))
    return out


def require_home_only(items: list[OriginalPath]) -> None:
    outside = [i.dest for i in items if not i.in_home]
    if outside:
        raise FilesError(tr("Überschreiben am Originalort ist nur im Home-Verzeichnis erlaubt. Außerhalb: ")
                         + ", ".join(str(p) for p in outside[:5]) + (" …" if len(outside) > 5 else ""))


def safety_dir_for(home: Path | None = None) -> Path:
    return (home or Path.home()) / ".local/share/pbsgui/overwritten" / time.strftime("%Y%m%d-%H%M%S")


def restore_to_original(client: PbsClient, profile: Profile, snapshot: Snapshot, archive: str, rels: list[str],
                        home: Path | None = None, on_line: Callable[[str], None] = lambda _l: None) -> CopyResult:
    """Schreibt die gewählten Pfade an den Originalort zurück: nur Home, mit Sicherheitskopie der alten Dateien."""
    home = (home or Path.home()).resolve()
    items = map_to_original(profile, archive, rels, home)
    require_home_only(items)
    origin = Path(archive_origin(profile, archive) or "/")
    safety = safety_dir_for(home)
    with mounted(client, snapshot, archive) as mp:
        # relativ zum Originalordner kopieren: dest_root = Quellordner des Archivs, Zielpfade auf Home begrenzt
        return copy_selection(mp, rels, origin, overwrite=True, confine=home, safety_dir=safety, on_line=on_line)


def restore_to_folder(client: PbsClient, snapshot: Snapshot, archive: str, rels: list[str], target: Path,
                      on_line: Callable[[str], None] = lambda _l: None) -> CopyResult:
    """Kopiert die gewählten Pfade in einen Zielordner (nichts wird überschrieben)."""
    target = Path(target).expanduser()
    if target.exists() and not target.is_dir():
        raise FilesError(tr("{0} ist kein Ordner", target))
    target.mkdir(parents=True, exist_ok=True)
    with mounted(client, snapshot, archive) as mp:
        return copy_selection(mp, rels, target, overwrite=False, on_line=on_line)
