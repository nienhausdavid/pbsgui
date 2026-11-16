import os
import sys
from pathlib import Path

# Die Tests prüfen deutsche Texte; die Sprache muss vor dem Import der Module feststehen (tr() läuft teils beim Import).
os.environ.setdefault("PBSGUI_LANG", "de")

import pytest

from pbsgui.core.models import Profile
from pbsgui.core.paths import Paths

FAKE = str(Path(__file__).parent / "fake_pbs_client.py")


@pytest.fixture
def fake_env(tmp_path, monkeypatch):
    monkeypatch.setenv("FAKE_PBS_DIR", str(tmp_path / "fake"))
    monkeypatch.setenv("PBSGUI_CLIENT", FAKE)
    monkeypatch.delenv("FAKE_PBS_EXPECT_PASSWORD", raising=False)
    monkeypatch.delenv("FAKE_PBS_FAIL", raising=False)
    monkeypatch.delenv("CREDENTIALS_DIRECTORY", raising=False)
    return tmp_path / "fake"


@pytest.fixture
def paths(tmp_path):
    return Paths("user", tmp_path / "cfg", tmp_path / "units", tmp_path / "cfg/creds", tmp_path / "state")


@pytest.fixture
def profile():
    return Profile(name="Laptop", server="pbs.example", datastore="store1",
                   auth_id="pbsgui-laptop@pbs!backup", fingerprint="AA:BB",
                   backup_id="laptop", sources=["/home/david", "/etc"], excludes=["*.tmp"], encrypt=False)


FAKE_MOUNTS = None


@pytest.fixture
def fake_mounts(monkeypatch):
    """Feste Mount-Tabelle: /boot (intern), /data (intern), USB unter /media, Bind-Duplikat."""
    from pbsgui.core import modes
    mounts = [modes.MountInfo("/boot", "ext4", "/dev/sda2"), modes.MountInfo("/data", "xfs", "/dev/sdb1"),
              modes.MountInfo("/media/david/STICK", "vfat", "/dev/sdc1", usb=True),
              modes.MountInfo("/srv/dup", "xfs", "/dev/sdb1", bind=True)]
    monkeypatch.setattr(modes, "detect_mounts", lambda *a, **k: mounts)
    monkeypatch.setattr("pbsgui.cli.main.detect_mounts", lambda *a, **k: mounts)
    return mounts


@pytest.fixture(autouse=True)
def _allow_user_code_as_root(monkeypatch):
    """Die Tests laufen aus einem Entwickler-Checkout (gehört dem Benutzer): die Root-Code-Prüfung bewusst abschalten.
    Die Prüfung selbst testet tests/test_security.py mit entfernter Variable."""
    monkeypatch.setenv("PBSGUI_ALLOW_USER_CODE_AS_ROOT", "1")


@pytest.fixture(autouse=True)
def _local_desktop_session(monkeypatch):
    """Die TUI-Tests laufen wie in einer lokalen Desktop-Sitzung: Kopieren geht über copy_text (in den Tests ersetzt), nicht
    über das Terminal. Die SSH- und Terminal-Fälle prüft tests/test_terminal_clipboard.py ausdrücklich."""
    monkeypatch.setenv("WAYLAND_DISPLAY", "wayland-test")
    for var in ("SSH_CONNECTION", "SSH_TTY", "SSH_CLIENT"):
        monkeypatch.delenv(var, raising=False)


@pytest.fixture(autouse=True)
def _no_real_system_scope(tmp_path, monkeypatch):
    """Der System-Scope (/etc/pbsgui, /var/lib/pbsgui) zeigt in den Tests in ein leeres Verzeichnis: Auf einem Rechner mit
    installiertem pbsgui würden sonst echte Profile, Läufe und Zeitpläne in die Tests hineinwirken."""
    orig = Paths.for_scope.__func__
    root = tmp_path / "system-scope"

    def for_scope(cls, scope):
        if scope == "system":
            return cls("system", root / "etc/pbsgui", root / "etc/systemd/system", root / "etc/pbsgui/creds", root / "var/lib/pbsgui")
        return orig(cls, scope)
    monkeypatch.setattr(Paths, "for_scope", classmethod(for_scope))


@pytest.fixture(autouse=True)
def _no_real_cache(tmp_path, monkeypatch):
    """Der Zwischenspeicher der Dateilisten (~/.cache/pbsgui) liegt in den Tests im Wegwerf-Ordner: sonst landen Listen der
    Test-Snapshots beim Entwickler, und eine alte Liste gleichen Namens verfälscht den nächsten Lauf."""
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "xdg-cache"))
