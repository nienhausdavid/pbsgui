"""`pbsgui-root admin | run PROFIL [--mode data]` — der Root-Helfer des Debian-Pakets, gestartet per pkexec.

Das Paket legt dazu eine eigene polkit-Aktion an (packaging/io.github.nienhausdavid.pbsgui.policy, `auth_admin_keep`):
Nach einer Passworteingabe laufen weitere pbsgui-Aktionen einige Minuten ohne neue Abfrage. Ohne eigenen Helfer fragte
pkexec bei jedem Speichern eines System-Profils und bei jedem Vollbackup erneut. Der Helfer kann nur diese beiden Dinge.
"""
from __future__ import annotations

import os
import sys

from ..i18n import tr


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if os.geteuid() != 0:
        print(tr("Muss als root laufen (pkexec)."), file=sys.stderr)
        return 1
    if args == ["admin"]:
        from .admin import main as admin_main
        return admin_main()
    if len(args) in (2, 4) and args[0] == "run" and not args[1].startswith("-") and args[2:] in ([], ["--mode", "data"]):
        from .run import main as run_main
        os.environ["PBSGUI_PROGRESS"] = "1"          # Fortschritt für die Oberfläche, die auf die Ausgabe wartet
        return run_main([args[1], "--scope", "system", *args[2:]])
    print(tr("Aufruf: pbsgui-root admin | run PROFIL [--mode data]"), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
