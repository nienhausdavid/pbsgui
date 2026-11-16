"""Suche und Fassungen über Snapshots mit einer Million Einträgen: der Speicherbedarf darf nicht mit der Dateiliste wachsen.

Ein echter Server (17 Snapshots zu je 940.000 Einträgen) brauchte dafür einmal 7,7 GiB; mit den kleinen Bäumen der übrigen
Tests fällt so etwas nicht auf. Gemessen wird in einem eigenen Prozess, damit der Wert nicht von anderen Tests abhängt.
"""
import os
import stat
import subprocess
import sys
from pathlib import Path

ENTRIES = 1_000_000
LIMIT_MIB = 100          # die Dateiliste allein hat als Text rund 100 MiB je Snapshot

CLIENT = '''#!{python}
import shutil, sys
if sys.argv[1:3] != ["catalog", "dump"]:
    sys.exit("unerwarteter Aufruf: " + " ".join(sys.argv[1:]))
with open({listing!r}, "rb") as fh:
    shutil.copyfileobj(fh, sys.stderr.buffer)          # wie der echte Client: die Liste kommt auf stderr
'''

RUN = '''
import resource, sys
from pbsgui.core.client import PbsClient
from pbsgui.core.models import Profile, Snapshot
from pbsgui.core.versions import CatalogCache, file_versions, search_snapshots
prof = Profile(name="Gross", server="pbs.example", datastore="s", auth_id="u@pbs!t", backup_id="srv", sources=["/"], encrypt=False)
snaps = [Snapshot("host", "srv", 1_760_000_000 + i) for i in range(2)]
load = CatalogCache(sys.argv[1]).loader(PbsClient(prof, "secret", binary=sys.argv[2]), prof)
for _round in range(2):                                # erst vom "Server" holen, dann aus dem Zwischenspeicher
    res = search_snapshots(snaps, load, "nadel")
    assert not res.errors and [h.path for h in res.hits] == ["/d999/nadel.txt"], (res.errors, res.hits)
found = file_versions(snaps, load, "/d999/nadel.txt")
assert len(found.versions) == 1 and len(found.versions[0].snapshots) == 2, found
print(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)
'''


def test_search_and_versions_need_little_memory_for_a_million_entries(tmp_path):
    listing = tmp_path / "liste.txt"
    pad = "x" * 40
    with open(listing, "w", encoding="utf-8") as fh:
        fh.write('d "./root.pxar.didx"\n')
        for d in range(1000):
            fh.write(f'd "./root.pxar.didx/d{d}"\n')
            fh.writelines(f'f "./root.pxar.didx/d{d}/datei-{n:04d}-{pad}.bin" 1234 2026-10-18T12:00:00Z\n'
                          for n in range(ENTRIES // 1000 - 1))
        fh.write('f "./root.pxar.didx/d999/nadel.txt" 5 2026-10-18T12:00:00Z\n')
    assert listing.stat().st_size > 90 * 1024 * 1024
    client = tmp_path / "client"
    client.write_text(CLIENT.format(python=sys.executable, listing=str(listing)))
    client.chmod(client.stat().st_mode | stat.S_IXUSR)
    src = str(Path(__file__).resolve().parent.parent / "src")
    p = subprocess.run([sys.executable, "-c", RUN, str(tmp_path / "cache"), str(client)], capture_output=True, text=True,
                       env=dict(os.environ, PYTHONPATH=src), timeout=300)
    assert p.returncode == 0, p.stderr[-2000:]
    peak = int(p.stdout.strip())
    assert peak < LIMIT_MIB, f"{peak} MiB für {ENTRIES} Einträge: die Dateiliste liegt wieder ganz im Speicher"
