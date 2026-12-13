import os

import pytest

from pbsgui.cli.admin import apply
from pbsgui.core.manager import ProfileManager
from pbsgui.core.paths import Paths
from pbsgui.core.secrets import FileStore
from pbsgui.core.store import ProfileStore
from test_scheduler_secrets import FakeRun


def test_manager_save_user_scope_no_schedule(profile, paths):
    m = ProfileManager(paths, FileStore(paths.creds))
    m.save(profile, token="tok", keypass="kp")
    assert [p.name for p in m.profiles()] == ["Laptop"]
    assert m.secrets.get("laptop", "token") == "tok"
    assert not (paths.units).exists()


def test_admin_apply_writes_system_copy(profile, tmp_path):
    sp = Paths("system", tmp_path / "etc/pbsgui", tmp_path / "units", tmp_path / "etc/pbsgui/creds", tmp_path / "var")
    profile.scope, profile.schedule = "system", "daily"
    store = FileStore(sp.creds)
    run = FakeRun()
    apply({"profile": profile.to_dict(), "secrets": {"token": "tok", "keypass": None}, "schedule": "install"},
          paths=sp, store=store, run=run)
    assert ProfileStore(sp.profiles).load("Laptop").scope == "system"
    assert store.get("laptop", "token") == "tok"
    assert ["systemctl", "enable", "--now", "pbsgui-laptop.timer"] in run.calls
    apply({"profile": profile.to_dict(), "delete": True}, paths=sp, store=store, run=run)
    assert store.get("laptop", "token") is None and not (sp.units / "pbsgui-laptop.timer").exists()


# -- Passwortabfragen: so wenige Root-Aufrufe wie möglich ------------------------------------------------
def _system_manager(paths, monkeypatch, profile):
    """Manager mit System-Profil; der Root-Helfer schreibt hier direkt in den (Test-)System-Scope und zählt die Aufrufe."""
    calls = []
    m = ProfileManager(paths, FileStore(paths.creds))

    def admin(self, request):
        calls.append(request)
        sp = Paths.for_scope("system")
        apply(request, paths=sp, store=FileStore(sp.creds), run=FakeRun())
    monkeypatch.setattr(ProfileManager, "_admin", admin)
    profile.scope = "system"
    return m, calls


def test_unchanged_system_profile_is_saved_without_root(profile, paths, monkeypatch):
    """„Jetzt sichern“ speichert erst das Profil: ohne Änderung darf das keine zweite Passwortabfrage auslösen."""
    m, calls = _system_manager(paths, monkeypatch, profile)
    m.save(profile, token="tok")
    m.save(profile)
    assert len(calls) == 1
    profile.excludes, profile.schedule = ["*.iso"], "daily"
    m.save(profile)                                           # geändert: muss in die System-Kopie
    m.save(profile, schedule="install")                       # Zeitplan: braucht root, auch ohne Änderung
    m.save(profile, keypass="neu")                            # neues Geheimnis: ebenso
    assert len(calls) == 4 and ProfileStore(Paths.for_scope("system").profiles).load("Laptop").excludes == ["*.iso"]


def test_cancelled_root_action_is_repeated_next_time(profile, paths, monkeypatch):
    """Bricht der Benutzer die Passwortabfrage ab, steht die Änderung nur in der Benutzer-Kopie: beim nächsten Speichern wieder versuchen."""
    m, calls = _system_manager(paths, monkeypatch, profile)
    m.save(profile, token="tok")
    def cancelled(self, request):
        calls.append(request)
        raise RuntimeError("abgebrochen")
    monkeypatch.setattr(ProfileManager, "_admin", cancelled)
    profile.excludes = ["*.iso"]
    for _ in range(2):
        with pytest.raises(RuntimeError):
            m.save(profile)
    assert len(calls) == 3                                    # beide Male versucht, nicht als „schon gespeichert“ übersprungen


def test_create_saves_token_and_new_key_with_one_root_call(profile, paths, monkeypatch, fake_env):
    m, calls = _system_manager(paths, monkeypatch, profile)
    assert m.create(profile, "tok") is True
    assert len(calls) == 1 and calls[0]["secrets"]["token"] == "tok" and calls[0]["secrets"]["key"]
    assert profile.encrypt and profile.key_fingerprint and m.secrets.get("laptop", "key")
    assert m.create(profile, None) is False and len(calls) == 1          # Schlüssel schon da: nichts Neues zu speichern


def test_create_without_encryption_makes_no_key(profile, paths):
    m = ProfileManager(paths, FileStore(paths.creds))
    profile.encrypt = False
    assert m.create(profile, "tok", encrypt=False) is False and not m.secrets.get("laptop", "key")


def test_root_command_uses_the_package_helper_only_for_the_installed_code(tmp_path, monkeypatch):
    from pbsgui.core import manager
    helper = tmp_path / "pbsgui-root"
    helper.write_text("#!/bin/sh\n")
    monkeypatch.setattr(manager, "ROOT_HELPER", str(helper))
    assert manager.root_command("admin")[1] == "env"                     # Entwicklungs-Checkout: dessen eigener Code
    monkeypatch.setattr(manager, "SYSTEM_SITE", manager.package_root())
    assert manager.root_command("admin") == ["pkexec", str(helper), "admin"]
    assert manager.root_command("run", "laptop", "--mode", "data") == ["pkexec", str(helper), "run", "laptop", "--mode", "data"]
    helper.unlink()
    assert manager.root_command("run", "laptop")[-4:] == ["pbsgui.cli.run", "laptop", "--scope", "system"]


def test_root_helper_accepts_only_its_two_actions(monkeypatch):
    from pbsgui.cli import root
    monkeypatch.setattr(root.os, "geteuid", lambda: 1000)
    assert root.main(["admin"]) == 1                                       # nicht als root gestartet
    monkeypatch.setattr(root.os, "geteuid", lambda: 0)
    monkeypatch.setenv("PBSGUI_PROGRESS", "")       # der Helfer setzt sie: nach dem Test wieder wie vorher (sonst messen alle späteren Tests mit)
    ran = []
    monkeypatch.setattr("pbsgui.cli.run.main", lambda argv: ran.append((argv, os.environ["PBSGUI_PROGRESS"])) or 0)
    assert root.main(["run", "laptop"]) == 0 and root.main(["run", "laptop", "--mode", "data"]) == 0
    assert ran == [(["laptop", "--scope", "system"], "1"), (["laptop", "--scope", "system", "--mode", "data"], "1")]
    for bad in (["run", "laptop", "--scope", "user"], ["run", "--scope"], ["run"], ["shell"], ["admin", "x"], []):
        assert root.main(bad) == 2, bad
    assert len(ran) == 2


def test_polkit_action_belongs_to_the_helper_and_keeps_the_password_briefly():
    import xml.etree.ElementTree as ET
    from pathlib import Path
    from pbsgui.core import manager
    root_dir = Path(__file__).resolve().parent.parent
    action = ET.parse(root_dir / "packaging/io.github.nienhausdavid.pbsgui.policy").getroot().find("action")
    exec_path = action.find("annotate[@key='org.freedesktop.policykit.exec.path']").text
    assert exec_path == manager.ROOT_HELPER and exec_path in (root_dir / "scripts/build-deb.sh").read_text()
    defaults = action.find("defaults")
    assert defaults.find("allow_active").text == "auth_admin_keep"           # eine Abfrage für einige Minuten, nicht je Aufruf
    assert defaults.find("allow_any").text == "auth_admin"                   # ohne aktive lokale Sitzung (SSH): jedes Mal
