# Changelog

[English](CHANGELOG.md) · **Deutsch**

Alle nennenswerten Änderungen stehen hier. Format nach [Keep a Changelog](https://keepachangelog.com/de/1.1.0/),
Versionen nach [Semantic Versioning](https://semver.org/lang/de/): `MAJOR.MINOR.PATCH`
(MAJOR = inkompatible Änderung, MINOR = neue Funktion, PATCH = Fehlerbehebung). Eine vierte Zahl (`0.9.8.1`) ist eine kleine Nachlieferung zu diesem Release.
Version 0.x: die Schnittstellen (Profilformat, Befehle) können sich noch ändern.

## [Unreleased]

## [0.9.8.2] - 2026-12-13

### Behoben
- Vollbackups fragten immer wieder nach dem Administrator-Passwort: bei jedem Speichern des Profils (nach dem Anlegen oft viermal und öfter) und zweimal bei „Jetzt sichern“. Das Paket bringt jetzt einen eigenen Root-Helfer mit polkit-Regel mit, die das Passwort einige Minuten behält (`auth_admin_keep`, wie bei `update-alternatives`). Unverändertes Speichern braucht kein root mehr, und ein neues Profil wird mit seinem Schlüssel in einem Schritt gespeichert. Über SSH ohne lokale Sitzung fragt polkit weiterhin jedes Mal.
- Der Dateibrowser (`pbsgui files`, die Dateidialoge von GUI und TUI, `pbsgui restore --path`) holte die Dateiliste jedes Mal neu vom Server. Er nutzt jetzt denselben Zwischenspeicher wie Suche und Vergleich.
- Dateinamen ohne gültiges UTF-8 (alte Latin-1-Namen) wurden falsch angezeigt (`cafxE9.txt`) und ließen sich nicht einzeln wiederherstellen. Die Kommandozeile gibt sie jetzt Byte für Byte aus, und das Wiederherstellen einer solchen Datei funktioniert. GUI und TUI können das ungültige Byte selbst weiterhin nicht darstellen.
- pbstui: Wer den Dialog für Datenbank-Dumps schloss, bevor die Suche nach Containern fertig war, konnte das Programm mit einem Fehler beenden (`NoMatches: #db-list`).

### Geändert
- Tests: Eine Suche über Snapshots mit einer Million Einträgen muss unter 100 MiB bleiben, damit ein Speicherproblem wie in 0.9.7 vor einem Release auffällt. Die Tests schreiben keine Dateilisten mehr in den eigenen Zwischenspeicher des Entwicklers.

## [0.9.8.1] - 2026-11-16

### Behoben
- Die erste Suche nach einem neuen Backup hielt die ganze Dateiliste des neuen Snapshots im Speicher (rund 1,3 GiB auf einem Server mit 940.000 Einträgen). Die Liste läuft jetzt vom Client direkt in die gepackte Datei des Zwischenspeichers: 184 MiB auf demselben Rechner.

## [0.9.8] - 2026-11-16

### Behoben
- Die Suche in allen Snapshots und „alle Fassungen einer Datei“ hielten die Dateibäume sämtlicher Snapshots im Speicher. Auf einem Server mit 17 Snapshots zu je rund 940.000 Einträgen dauerte das fast 7 Minuten und brauchte 7,7 GiB Speicher, auch wenn alle Dateilisten schon zwischengespeichert waren. Jetzt werden die Snapshots nacheinander und zeilenweise gelesen: 13 Sekunden und 29 MiB auf demselben Rechner.
- Das Lesen einer Dateiliste ist schneller (Vergleich zweier großer Snapshots: 55 s → 34 s).
- pbstui: Vergleich und Dateivorschau zeigten das Ende des Textes statt des Anfangs.
- Englische Oberfläche: „aktiv“/„inaktiv“ in `pbsgui list` und `pbsgui status`, „letzter Lauf“ in `pbsgui show` und der Titel „Datenbank-Dumps“ waren nicht übersetzt.

### Geändert
- Die Suche in allen Snapshots und die Dateifassungen zeigen, welche Dateiliste gerade gelesen wird („Dateiliste 3 von 17“); wird der Dialog geschlossen, endet der Durchlauf nach dem aktuellen Snapshot.
- Snapshot-Listen zeigen die Archivnamen (`root.pxar, dbdumps.pxar`) statt der internen Dateinamen (`root.ppxar.didx, root.mpxar.didx, …`), die die Spalte füllten, ohne etwas zu sagen. `pbsgui snapshots --json` bleibt unverändert.

## [0.9.7] - 2026-11-16

### Behoben
- Restore-Test: Der Vergleich mit dem Original fand nie statt („0 mit dem Original verglichen“), weil der Client die Ortszeit in den Katalog schreibt und pbsgui sie mit UTC verglich. Unveränderte Dateien werden jetzt wieder per SHA-256 verglichen.
- Restore-Test und Dateien zurückholen bei einem Vollbackup ohne Administrator-Rechte: Dateien, die nur root lesen darf, wurden als „nicht im Archiv“ gemeldet und als Fehler gezählt; der Test schlug fehl, obwohl das Backup in Ordnung war. Sie werden jetzt als gesperrt gezeigt, sind kein Fehler, und der Test zieht stattdessen andere Dateien. Ein Test, bei dem nichts lesbar war, gilt nicht als bestanden.
- Dashboard: Ein Token ohne Audit-Recht auf dem Datastore führte zu „0 B von 0 B belegt (0 %)“; jetzt steht dort, dass die Belegung nicht abrufbar ist.
- pbstui: Der rechte Bereich war so breit wie der ganze Bildschirm und rechts abgeschnitten (lange Zeilen, der rechte Rand, die Haken im Verlauf). Er passt jetzt auf den Bildschirm; lange Werte in der Übersicht brechen in ihrer Spalte um, die Tabelle im Dashboard passt sich der Breite an, und das Laden der Snapshots zeigt eine Anzeige.
- pbsgui: Tabellenköpfe stehen bündig über ihren Spalten, die Zustandspunkte sind auf dem gewählten Profil besser zu erkennen, und „Server hinzufügen“ passt in die schmale Seitenleiste.

## [0.9.6] - 2026-11-16

### Geändert
- pbstui: Die Übersicht ist eine zweispaltige Tabelle mit Abschnitten, Probleme stehen in Rot, ein gelungener letzter Lauf in Grün. Jedes Profil hat einen Punkt für seinen letzten Lauf. Die Fußzeile zeigt nur die häufigen Tasten; `?` listet alle Tasten nach Gruppen. Dialoge tragen ihren Titel im Rahmen, jedes Eingabefeld behält seinen Namen im Rahmen, auch beim Tippen, und die Knöpfe stehen nebeneinander. Im Verlauf belegt die Filterzeile nicht mehr den halben Bildschirm.
- pbstui: Eine Rückfrage beginnt auf „Nein“ (ein versehentliches Enter bestätigt nichts) und nimmt `j`/`y` und `n` an.
- pbsgui: Profile zeigen einen Punkt für den letzten Lauf (grün, rot, blau während eines Laufs, grau ohne Lauf). Dashboard und Verlauf kennzeichnen das Ergebnis mit Farbe und Punkt. Knopfreihen brechen um, statt die Mindestbreite des Fensters zu bestimmen (der rechte Rand der Kästen war abgeschnitten). Der Snapshot-Tab sagt bei leerer Liste, was zu tun ist. Tabellenköpfe sind linksbündig, Auswahlfelder haben einen sauberen Pfeil, Knöpfe zeigen den Tastaturfokus. „Server hinzufügen“ scrollt auf kleinen Bildschirmen. Qts eigene Texte (Ja/Nein/Abbrechen, Dateiauswahl) folgen der Sprache der Oberfläche.

### Sicherheit
- Schlüsseldateien: Der Export eines Schlüssels oder des privaten Master-Schlüssels folgt keinem symbolischen Link am Ziel mehr (GUI, TUI, Kommandozeile), und die Datei bekommt die Rechte 0600, bevor das Geheimnis geschrieben wird.
- pbsgui: Ein kopierter Schlüssel ist für Zwischenablage-Verläufe als Geheimnis markiert (KDE Klipper und andere bewahren ihn nicht auf) und wird auch beim Beenden des Programms aus der Zwischenablage entfernt, nicht nur nach zwei Minuten.
- pbsgui: Der Ordner für die gezeichneten Symbole in `/tmp` wird geprüft (eigener Ordner, Rechte 0700, kein Link). Vorher konnte ein anderer lokaler Benutzer ihn als Link vorbereiten und so Dateien dieses Benutzers überschreiben lassen.
- Web-Oberfläche der Rettungs-ISO: Methoden, die die HTTP-Bibliothek nicht kennt (TRACE, PROPFIND …), und unlesbare Anfragen zählen für das Rate Limit und bekommen eine leere Antwort statt der Fehlerseite der Bibliothek. Die Listen der gesperrten Adressen sind begrenzt.
- Wiederherstellung auf eine kleinere Platte: Beschädigte LVM-Metadaten im Backup ergeben eine Fehlermeldung, statt den Assistenten zu beenden.

### Behoben
- pbsgui und pbstui: „Server hinzufügen“ mit dem Namen eines vorhandenen Profils ersetzte dieses Profil samt Token stillschweigend (der vorgeschlagene Name ist der Rechnername, der zweite Server eines Rechners traf also genau das). Der Name wird jetzt abgelehnt, bevor der Zugang angelegt wird.
- pbsgui: Nach einem Profilwechsel konnten noch die Snapshots des vorherigen Profils benutzt werden („Schlüssel zurückholen“ nahm sie; eine späte Antwort füllte die Tabelle des neuen Profils). Sie werden jetzt verworfen.
- pbstui: Die Auswahl eines Datenbank-Containers im Datenbank-Dialog änderte das gewählte Profil hinter dem Dialog (bei nur einem Profil war danach keines mehr gewählt).
- pbstui: Mehrere Fehler beendeten das Programm, statt eine Meldung zu zeigen: das Speichern des privaten Master-Schlüssels oder des zurückgeholten Schlüssels in einen Ordner, den es nicht gibt oder der nicht beschreibbar ist (der ungesicherte Master-Schlüssel ging dabei verloren), ein Port, der keine Zahl ist, eine Master-Schlüssel-Datei, die kein Text ist, ein Restore-Ziel, das eine Datei ist, ein unerwarteter Fehler während eines Backups.
- pbstui: Meldungen mit eckigen Klammern (`[r]`, `[k]`) erschienen ohne den Teil in Klammern.
- Rettungs-Assistent: „Beenden“ während einer laufenden Wiederherstellung fragt noch einmal nach (ein Abbruch hinterlässt eine halb beschriebene Platte). Ein fehlendes `nmtui` und ein scheiterndes Trennen des VPN zeigen eine Meldung. Der Hinweis nach einem gescheiterten Update nennt die richtigen Tasten (F2, F3).
- pbsgui: Das Speichern des Notfallblatts oder eines Schlüssels an einem Ort ohne Schreibrecht zeigt eine Meldung. Das Wiederherstellen eines Snapshots in einen nicht leeren Ordner fragt vorher nach.
- Englische Oberfläche: Einige Texte waren noch deutsch (Zustand des Zeitplans, Umfang des Profils, Hinweise beim Verkleinern einer Platte, Ergebnisse des Restore-Tests, die dadurch auch nicht eingefärbt waren).

## [0.9.5] - 2026-11-16

### Hinzugefügt
- Schlüssel mit dem Master-Schlüssel direkt im Rettungs-Assistenten zurückholen (Knopf im ersten Schritt, findet `master-private.pem` auf USB-Sticks), in der Web-Oberfläche der Rettungs-ISO und in pbstui (Taste `K`). Der Schlüssel kommt aus dem neuesten Snapshot mit Schlüsselkopie und bleibt nur im Arbeitsspeicher. `pbsgui rescue recover-key` fragt die Passphrase nur noch ab, wenn der Master-Schlüssel eine hat.

### Sicherheit
- Web-Oberfläche der Rettungs-ISO: Der TLS-Handshake hat ein Zeitlimit (stumme Verbindungen belegten sonst dauerhaft alle 48 Plätze), abgebrochene Verbindungen schreiben keinen Stacktrace mehr ins Log im RAM, und Pfade oder Methoden aus dem Netz kommen ohne Steuerzeichen auf die Konsole (keine Terminal-Escape-Folgen).
- Web-Oberfläche: Der Name der WireGuard-Schnittstelle wird geprüft, bevor er Teil eines Dateipfads wird (vorher konnte ein angemeldeter Benutzer damit beliebige `.conf`-Dateien schreiben).
- Wiederherstellung: Token und Passphrasen aus der Umgebung erreichen nur noch den Schritt, der mit dem Server spricht, nicht mehr die übrigen Werkzeuge und das chroot ins Zielsystem. Gerätenamen gehen bei VM-Abbildern als Argumente statt als Shell-Text. USB-Sticks werden mit `nosuid,nodev,noexec` eingehängt. Die Kommandozeile lässt keine Temp-Datei mit den Verbindungsdaten mehr liegen.
- Dateien zurückholen: Pfade mit `..` und Ordner-Links im Archiv können nie Dateien dieses Rechners lesen oder aus dem Zielordner heraus schreiben. Snapshots mit unzulässigem Typ oder unzulässiger Backup-ID vom Server werden verworfen (sie würden zu Programmargumenten und Dateinamen).
- Vollbackup: Ein LUKS-Header aus der Zeit, als das Profil noch verschlüsselt war, bleibt nicht mehr im Wiederherstellungs-Ordner eines inzwischen unverschlüsselten Backups liegen.
- NetBird: Die Management-URL muss `https://` sein (die Meldung sagte das schon, `http://` wurde aber angenommen). OpenVPN- und Datenbank-Passwörter mit Zeilenumbruch werden abgelehnt.

### Behoben
- Web-Oberfläche: Nach einem Trockenlauf wurde der Zugang gelöscht; der echte Lauf danach leerte die Platte und scheiterte dann beim Zurückspielen. Der Zugang bleibt jetzt bis zum echten Lauf, und ohne Zugang startet kein Lauf mehr.
- Master-Schlüssel: Kommt der private Teil nie beim Benutzer an (Zieldatei existiert schon, Speichern scheitert, Dialog abgebrochen), wird der öffentliche Teil wieder ausgetragen. Vorher blieb ein Master-Schlüssel eingetragen, zu dem es keinen privaten Teil gab, und ein neuer ließ sich nicht einrichten.
- Profilnamen wie `.` oder `..` ergeben keinen Ordnernamen mehr, der auf das Zustandsverzeichnis selbst zeigt.
- Tests: Der System-Scope (`/etc/pbsgui`, `/var/lib/pbsgui`) zeigt in ein leeres Verzeichnis; auf einem Rechner mit installiertem pbsgui schlugen sonst drei Tests fehl und `scripts/release.sh` brach ab.

## [0.9.4] - 2026-11-15

### Geändert
- pbstui: „Schlüssel kopieren“ erkennt das Terminal (XTVERSION/DA2). Terminals ohne Zwischenablage über SSH (GNOME Terminal und andere VTE-Terminals, Terminal.app unter macOS) zeigen den Text zum Markieren mit der Maus; bei unbekannten Terminals schickt pbstui ihn in die Zwischenablage und zeigt ihn zusätzlich.

## [0.9.3] - 2026-11-15

### Hinzugefügt
- Master-Schlüssel ohne Passphrase: Passphrase leer lassen (GUI, TUI) oder `pbsgui key master-create NAME --no-passphrase`; das Paar erzeugt openssl, die private Datei ist dann der einzige Schutz.

### Behoben
- APT-Repository: Indizes für amd64 und arm64 ergänzt; `apt update` meldet nicht mehr, das Depot unterstütze amd64 nicht.
- pbstui über SSH: „Schlüssel kopieren“ nutzt jetzt die Terminal-Zwischenablage (OSC 52) und füllt damit die Zwischenablage des lokalen PCs; vorher wurden die Zwischenablage-Programme des entfernten Rechners benutzt.

## [0.9.2] - 2026-10-24

### Hinzugefügt
- **Master-Schlüssel (Versicherung gegen Schlüsselverlust):** einrichten in der GUI („Master-Schlüssel einrichten …“), der TUI (`M`) oder mit
  `pbsgui key master-create NAME --output DATEI|--clipboard`. pbsgui erzeugt mit dem Client ein 4096-Bit-RSA-Paar (die Passphrase geht über ein
  Pseudo-Terminal, nie als Argument), trägt den **öffentlichen** Teil in die Profile ein (standardmäßig in alle verschlüsselten Profile, damit ein privater
  Schlüssel für alle Geräte reicht) und gibt den **privaten** Teil einmal zum Sichern aus (Zwischenablage oder 0600-Datei; pbsgui speichert ihn nie). Der Dialog
  schließt erst, wenn bestätigt ist, dass privater Schlüssel und Passphrase gesichert sind. Danach enthält jeder Snapshot eine Kopie des Schlüssels, die nur der
  private Master-Schlüssel öffnet. Vorhandene öffentliche Schlüssel anderer Geräte lassen sich verwenden (`key master-use`, GUI „Öffentlichen Master-Schlüssel verwenden …“).
- **Schlüssel zurückholen:** `pbsgui key recover NAME --master-key DATEI --output DATEI` (GUI „Schlüssel zurückholen …“), und in der Rettungs-ISO ohne Profil
  `pbsgui rescue recover-key --server … --master-key DATEI --output key.json`; das Ergebnis dient als `--keyfile`. Nur Snapshots, die mit Master-Schlüssel erstellt
  wurden, enthalten die Kopie. `key recover --install` setzt den Schlüssel im Profil wieder ein, wenn der alte verloren ist.
- Dashboard, `pbsgui key info`, GUI und Notfallblatt zeigen, ob ein Master-Schlüssel eingerichtet und sein privater Teil als gesichert bestätigt ist.

## [0.9.1] - 2026-10-24

### Hinzugefügt
- **Schlüssel und Notfall-Set in die Zwischenablage kopieren:** GUI-Knöpfe „Schlüssel kopieren“, „Schlüssel + Notfallblatt kopieren“ und „Notfallblatt kopieren“,
  dieselben Knöpfe in der Übersicht der TUI (und Taste `y`), `pbsgui key copy|copy-kit|copy-sheet NAME` (nutzt `wl-copy`, sonst `xclip` oder `xsel`; das Paket `pbstui` hängt jetzt von `wl-clipboard` ab;
  der Text geht über stdin). Das Notfall-Set enthält das Notfallblatt und den geheimen Schlüssel; die GUI leert die Zwischenablage nach 2 Minuten.
  Schlüssel und Set gelten als gesicherter Export und lösen die Sperre des verschlüsselten Vollbackups.
- **Backup startet nach dem Sichern von selbst:** Ist das Vollbackup noch gesperrt, bietet die GUI (und die TUI mit `b`) an, Schlüssel und Notfallblatt
  gleich in die Zwischenablage zu kopieren; danach läuft das Backup ohne weiteren Export-Dialog los.

### Behoben
- Tray: Das Untermenü „Jetzt sichern“ konnte verschwinden (Referenz wurde nicht gehalten).

## [0.9.0] - 2026-10-24

### Hinzugefügt
- **Server nachträglich ändern:** Server, Port, Fingerprint, Datastore, Namespace und Token eines vorhandenen Profils lassen sich ändern
  (`pbsgui server NAME …`, GUI „Server ändern …“ im Backup-Tab, TUI `i`). Profilname, Schlüssel, Quellen, Zeitplan und Verlauf bleiben.
  Die neuen Angaben werden vor dem Speichern mit dem echten Client geprüft (sonst bleibt alles unverändert); eine geänderte Token-ID braucht ihr
  Secret, ein neuer Fingerprint muss ausdrücklich bestätigt werden. Vorhandene Snapshots bleiben auf dem alten Ziel, das nächste Backup lädt am
  neuen alles neu hoch (der Schlüssel passt weiter).
- **Zweisprachig: Deutsch und Englisch.** GUI, Terminal-Oberfläche, Kommandozeile, Rettungs-Assistent und Web-Oberfläche (`index.en.html`)
  folgen der Systemsprache (`LANG`); ausdrücklich mit `pbsgui language de|en|auto` (Datei `~/.config/pbsgui/language`, in der GUI links unten)
  oder `PBSGUI_LANG`. Die Quelltexte sind deutsch und zugleich die Schlüssel (`tr("Text {0}", wert)`), die Übersetzungen stehen in
  `src/pbsgui/i18n/en_*.py`; ein Test prüft, dass jeder Text übersetzt ist und die Platzhalter passen. README, Installation, Wiederherstellung,
  Sicherheit und CHANGELOG gibt es auf Englisch (`README.md`, `docs/INSTALLATION.md`, `docs/RESTORE.md`, `SECURITY.md`, `CHANGELOG.md`);
  die deutschen Fassungen heißen `*.de.md`.

### Hinzugefügt
- **VM-Backups von Proxmox VE auf physische Platten (V2P)** mit der Rettungs-ISO: Snapshots `vm/<id>/…` mit Abbild-Archiven
  (`drive-*.img`) lassen sich auf eine oder mehrere Platten zurückspielen (Kommandozeile `pbsgui rescue vm-snapshots|vm-run`,
  Haken im Terminal-Assistenten, „Art der Wiederherstellung“ in der Web-Oberfläche). Zuordnung Quell- zu Ziel-Platte, Boot-Platte aus der
  VM-Konfiguration, Bestätigung durch Eintippen aller Ziel-Platten. Danach automatische, einzeln abschaltbare Reparaturen für
  Debian/Ubuntu-Gäste: Partition, LUKS, LVM und Dateisystem auf eine größere Platte vergrößern, Initramfs mit allen Treibern
  (`MODULES=most`), GRUB (UEFI mit Fallback oder BIOS), Netzwerk-Schnittstellennamen, `qemu-guest-agent` und `cloud-init`. Geprüft in
  QEMU/UEFI (VM mit LUKS, LVM, zwei Platten, größere Ziel-Platten: bootet, Daten stimmen) und mit echten Loop-Geräten.
  Windows/Solaris-Gäste und kleinere Ziel-Platten werden abgelehnt.

### Hinzugefügt
- **Restore und Suche über alle Snapshots** (GUI, TUI, Kommandozeile):
  - **Dateiversionen:** `pbsgui versions NAME /Pfad/datei` zeigt alle Fassungen einer Datei aus allen Snapshots (gleiche Größe und
    Änderungszeit = dieselbe Fassung), `--restore NR --target ORDNER` holt eine davon. GUI: Dateibrowser → „Fassungen …“ mit Vorschau
    jeder Fassung; TUI: `v` im Dateibrowser.
  - **Suche in allen Snapshots:** `pbsgui find NAME MUSTER` findet auch längst gelöschte Dateien (Spalte „Im neuesten“). GUI:
    Snapshots → „Suche in allen Snapshots …“; TUI: `g`. Die Dateilisten werden pro Snapshot zwischengespeichert
    (`~/.cache/pbsgui/catalogs`, nur für den Benutzer lesbar; bei verschlüsselten Backups stehen dort Dateinamen im Klartext),
    der erste Durchlauf ist langsam, weitere gehen schnell.
  - **Vergleich zweier Snapshots:** `pbsgui diff NAME [ALT] [NEU]` (Standard: vorheriger gegen neuesten), neue/geänderte/gelöschte
    Dateien, ganze Ordner zusammengefasst. GUI: „Vergleichen …“; TUI: `x`.
  - **Vorschau** im Dateibrowser (GUI: Text, Bilder, Hexdump rechts neben dem Baum; TUI: `p`; `pbsgui preview NAME PFAD`), ohne
    wiederherzustellen. Symbolische Links werden nie verfolgt.
  - **Restore-Test:** `pbsgui restore-test NAME` holt zufällige Dateien in einen Wegwerf-Ordner (im Arbeitsspeicher) und prüft
    Lesbarkeit, Größe und, wenn das Original unverändert ist, den SHA-256. Exitcode 1 bei Fehler, damit sich der Test per Zeitplan
    nutzen lässt. GUI: „Restore-Test …“; TUI: `w`. Das letzte Ergebnis erscheint im Dashboard.
- **Überblick und Betrieb:**
  - **Dashboard** (`pbsgui dashboard`, GUI-Tab, TUI `e`): je Profil Status, letztes Backup, Dauer, Größe, Zuwachs gegenüber dem
    vorherigen Snapshot und vor 30 Tagen, Zahl der Snapshots, Warnungen (überfälliges Backup, Fehler, Schlüssel nicht gesichert);
    dazu Belegung des Datastores und Deduplizierungsfaktor (Stand der letzten Müllsammlung), falls der Token sie lesen darf.
    Die Deduplizierung pro Profil lässt sich vom Client aus nicht genau ermitteln, deshalb gilt der Wert für den ganzen Datastore.
  - **Verlauf** (`pbsgui history`, GUI-Tab, TUI `h`): jeder Lauf (Zeitplan oder manuell) wird mit Ausgabe gespeichert
    (`<state>/history`, je Profil die letzten 200), filterbar nach Profil, „nur Fehler“, Zeitraum und Text.
  - **Tray-Icon:** zeigt „läuft“, „Fehler“ oder „in Ordnung“, Menü „Jetzt sichern“ je Profil, meldet neue Fehler auf dem Desktop.
    Wahlweise läuft die Oberfläche beim Schließen im Hintergrund weiter und startet beim Anmelden (`pbsgui tray`, beides im
    Tray-Menü einstellbar). Die Zeitpläne laufen weiter unabhängig davon über systemd.

### Hinzugefügt
- **Web-Oberfläche für die Wiederherstellung** (Rettungs-ISO, für VPS und Server ohne bequeme Konsole): `pbsgui web --daemon`, `F5` oder
  Knopf „Web“ im Assistenten. Zeigt Adresse, ein zufälliges Passwort (4 Wörter, jedes mit einer Zahl dahinter, etwa 78 Bit) und den TLS-Fingerabdruck.
  Im Browser dieselben Schritte wie im Terminal-Assistenten: VPN, Server, Snapshot, Platte und Verschlüsselung, Plan, Bestätigung
  durch Eintippen des Gerätenamens, Live-Log, Neustart. Nur Standardbibliothek (HTTPS, selbstsigniertes Zertifikat).
  Schutz: Rate Limiting, Sperren mit wachsender Dauer, Abschaltung nach zu vielen Fehlversuchen, **Honeypot** (unsichtbares
  Formularfeld und Köder-Adressen wie `/wp-login.php`, `/.env`: Treffer werden gesperrt und auf der Konsole gemeldet), eine Sitzung
  mit Leerlauf- und Gesamtzeit, CSRF-Token, Content-Security-Policy, begrenzte Anfragegröße und Verbindungen. `--bind`, `--port`,
  `--timeout`, `--status`, `--stop`.

### Hinzugefügt
- **Rettungs-ISO mit VPN:** WireGuard, OpenVPN und NetBird sind enthalten (NetBird aus dem NetBird-Repository). Im Assistenten mit `F3` oder dem Knopf „VPN“
  (Konfiguration vom USB-Stick suchen, verbinden, trennen, Status), auf der Kommandozeile mit `pbsgui vpn status|find|up|down`.
  Passwörter und Setup-Keys gehen nie als Programmargument (OpenVPN-Zugangsdaten nur kurz in einer 0600-Datei im RAM, NetBird per
  Umgebung `NB_SETUP_KEY`).
- **Programme aktualisieren sich beim Start der ISO:** `pbsgui-update.timer` startet beim Booten (und wiederholt alle 2 Minuten, bis es
  klappt) `pbsgui update`: Paketlisten holen und `pbstui`, `proxmox-backup-client`, `netbird`, `wireguard-tools`, `openvpn`
  nur aktualisieren, wenn installiert. Quellen: pbsgui-Repository, Proxmox, NetBird, Debian (jetzt auch im fertigen Live-System).
  Der Assistent wartet beim Start bis zu 45 s auf das Ergebnis (eine Taste überspringt); von Hand mit `F4` im Assistenten oder
  `pbsgui update`; nach einem Update von `pbstui` startet sich der Assistent auf Wunsch neu.

## [0.8.3] - 2026-10-24

### Geändert
- **Zwei Debian-Pakete:** `pbstui` (Kern, Kommandozeile `pbsgui`, Terminal-Oberfläche `pbstui`, Zeitpläne `pbsgui-run`; ohne Qt, für
  Server) und `pbsgui` (Qt-Oberfläche und Starter; hängt von `pbstui` gleicher Version ab, enthält es also mit). Bisher war alles
  in einem Paket, die Qt-Teile nur empfohlen. Ein Upgrade von 0.8.2 oder früher klappt ohne Handarbeit (`Replaces`/`Breaks`;
  im Container getestet). Der Installer `scripts/install.sh --no-gui` installiert nur `pbstui`; die Rettungs-ISO enthält nur
  `pbstui`. `pbsgui` ohne Argumente erklärt, wie man die GUI nachinstalliert, wenn nur `pbstui` da ist.

## [0.8.2] - 2026-10-24

### Sicherheit
Prüfung mit `ruff`, `bandit`, `pip-audit` und Durchsicht der sicherheitskritischen Stellen; keine schweren Funde, aber diese Härtungen:
- **Kein Root-Code aus Benutzerordnern:** Vollbackup (`pkexec`) und Systemzeitpläne starten Python nur noch als root, wenn Code
  und Interpreter root gehören und für andere nicht beschreibbar sind (Debian-Paket). In einem Entwicklungs-Checkout oder
  einer virtuellen Umgebung wird das verweigert, mit Hinweis; Ausnahme nur mit `PBSGUI_ALLOW_USER_CODE_AS_ROOT=1`.
- **Root-Helfer** (`pbsgui.cli.admin`) akzeptiert nur noch die bekannten Geheimnis-Arten (`token`, `keypass`, `key`, `dbdump`) und
  Zeitplan-Aktionen; vorher hätte ein Name wie `../../x` eine Datei außerhalb des Geheimnis-Ordners angelegt.
- **systemd-Units:** Profilname und Zeitplan werden von Steuerzeichen (Zeilenumbruch) und `%` befreit, damit sie keine eigenen
  Anweisungen einschleusen; zusätzlich `ProtectKernelModules`, `ProtectControlGroups`, `LockPersonality`, `RestrictSUIDSGID`.
- **Schlüssel im RAM:** Der kurzzeitig entschlüsselte Schlüssel liegt auch als root (wo `XDG_RUNTIME_DIR` fehlt) in `/run` oder
  `/dev/shm`, nicht mehr im plattengestützten `/tmp`. Ein exportierter Schlüssel bekommt immer Rechte 0600, auch wenn die Datei
  schon existierte.
- **PBS-API:** Datastore- und Token-Namen werden im Pfad maskiert.
- `assert` als Laufzeitprüfung durch echte Fehlerprüfungen ersetzt (wirkt auch mit `python -O`); stilles `except: pass`
  in der Rettungs-Oberfläche meldet jetzt den Grund.
- **CI:** neuer Job „Sicherheitsprüfungen“ (`ruff`, `bandit`, `pip-audit`); neue Tests `tests/test_security.py`;
  `SECURITY.md` beschreibt Schutzmaßnahmen und Grenzen.

## [0.8.1] - 2026-10-24

### Hinzugefügt
- **Dark Mode** in der GUI: Umschalter oben rechts mit „System“ (folgt dem Desktop, auch bei Wechsel zur Laufzeit), „Hell“ und
  „Dunkel“; die Wahl wird gemerkt.
- **Eigene Titelleiste mit Minimieren, Maximieren/Wiederherstellen und Schließen** oben rechts (GNOME zeigt Minimieren und
  Maximieren sonst nicht an). Verschieben per Ziehen der Leiste, Doppelklick maximiert, Vergrößern an allen Rändern
  und Ecken. Mit `PBSGUI_NATIVE_FRAME=1` bleibt der Rahmen des Systems.

### Geändert
- **Höherer Kontrast** in der GUI: Text mindestens 7:1, Nebentext mindestens 4,5:1, Rahmen mindestens 3:1 (per Test
  abgesichert); Haken, Auswahl und Tabs deutlicher, einheitliche Farben auch in Dialogen.

## [0.8.0] - 2026-10-24

### Hinzugefügt
- **Wiederherstellung auf einer kleineren Platte** („Größe anpassen“; Assistent: Haken bei zu kleiner Platte,
  `pbsgui rescue run --shrink`, interaktiv wird es angeboten). EFI und `/boot` behalten ihre Größe, Swap wird
  proportional (mind. 1 GiB) verkleinert, die übrigen Partitionen und LVs teilen sich den Rest proportional, aber nie
  unter belegtem Platz + 20 % Reserve (mind. 2 GiB); sonst Fehlermeldung mit der nötigen Mindestgröße. UUIDs bleiben
  erhalten, die LVM-Metadaten werden für das kleinere Physical Volume umgeschrieben, die Partitionstabelle neu
  geschrieben (GPT-Backup-Header am Plattenende). Der Plan zeigt alt -> neu. Funktioniert mit allen drei
  Verschlüsselungs-Modi. Nicht unterstützt: VGs über mehrere Platten, Thin-Pools/Snapshots/RAID, erweiterte MBR-Partitionen.
  Geprüft in QEMU/UEFI mit einem echten Vollbackup (477-GB-Laptop, 33 GiB belegt) auf eine 64-GB-Platte: alle UUIDs
  gleich, das System bootet bis zur Anmeldung.
- Vollbackups legen den belegten Platz je Einhängepunkt als `fsusage.json` in den Wiederherstellungsdaten ab (Grundlage
  für „Größe anpassen“; bei älteren Backups wird er aus der Snapshot-Größe geschätzt).

### Geändert
- **GUI schneller:** Der Start dauerte ca. 4 s, weil das Geheimnis des Schlüssels zweimal per `systemd-creds` entschlüsselt wurde,
  nur um „Schlüssel vorhanden?“ anzuzeigen. Jetzt genügt ein Dateicheck (`SecretStore.exists`); Start und Profilwechsel
  dauern ca. 0,1 s.
- **GUI überarbeitet:** einheitliches Aussehen (Fusion-Stil, Stylesheet auf Basis der Systempalette, hell und dunkel),
  Kopfzeile mit Server und Umfang, Einstellungen in Gruppen und scrollbar, feste Aktionsleiste („Jetzt sichern“),
  Protokoll in eigenem, verschiebbarem Bereich. Das Fenster lässt sich auf ca. 700 × 490 verkleinern (vorher
  mindestens 780 × 780) und merkt sich Größe und Lage.

## [0.7.0] - 2026-10-24

### Hinzugefügt
- **Passwortloser Dump-Zugang für MariaDB, ganz ohne Root-Passwort:** `pbsgui dbdump NAME --setup-access CONTAINER` (TUI:
  Knopf „Ohne Passwort einrichten“ in `p`, GUI: gleicher Knopf im Dialog „Datenbanken und Zugänge“) legt im Container
  einen Benutzer `mysql` mit der Anmeldeart `unix_socket` an (nur Leserechte; gilt nur für den gleichnamigen
  Betriebssystem-Benutzer im Container, also für alle, die `docker exec` dürfen, wie bei Postgres). Dafür wird kein
  Passwort gebraucht und keines gespeichert: Der Container wird einmalig für etwa 15 bis 40 Sekunden sauber gestoppt,
  ein Wegwerf-Container mit demselben Image und denselben Daten führt per `--init-file` die SQL-Datei aus, danach läuft
  der Original-Container wieder (auch bei Fehlern, sonst mit Hinweis `docker start …`). Ist der Zugang eingerichtet, wird
  er beim Dump bevorzugt; ein hinterlegtes Passwort bleibt als Rückfall. Gemessen mit `mariadb:11`: Dump ohne Passwort
  geht, `DROP`/`INSERT`/`CREATE USER` werden abgelehnt, als `root` im Container wird der Benutzer abgelehnt.

## [0.6.1] - 2026-10-24

### Geändert
- **Datenbank-Dumps werden unkomprimiert gesichert** (`*.sql` statt `*.sql.gz`). PBS komprimiert die Blöcke selbst und
  erkennt unveränderte Teile wieder; ein gzip-Strom ändert sich dagegen komplett und wurde bei jedem Lauf voll
  hochgeladen (gemessen: 140 MiB je Lauf für den Immich-Dump). Ein neuer Dump ersetzt den alten `.sql.gz` des Containers;
  schlägt der neue Dump fehl, bleibt der alte erhalten.

## [0.6.0] - 2026-10-23

### Hinzugefügt
- **Änderungserkennung (`--change-detection-mode metadata`):** Der Client liest nur noch Dateien, deren Metadaten sich seit
  dem letzten Backup geändert haben, statt jede Datei jedes Mal komplett zu lesen (gemessen: 0 MiB Lesemenge bei
  unveränderten Daten). Beim Anlegen in GUI, TUI und `pbsgui add` standardmäßig an (`--change-detection legacy`
  schaltet es ab); bestehende Profile bleiben klassisch und lassen sich umstellen: GUI (Backup-Tab), TUI (`c`),
  `pbsgui detection NAME [metadata|legacy]`. Das erste Backup nach dem Umstellen liest einmal alles. Braucht einen
  PBS-Server ab Version 3.3. Der Fortschrittsbalken zeigt dann „nur geänderte Dateien“ statt einer Prozentzahl.
- **Wöchentlicher Prüflauf im Modus `data` (standardmäßig an):** Ein zweiter systemd-Timer (`pbsgui-NAME-data.timer`,
  Standard sonntags 03:00 Uhr) liest einmal pro Woche wieder alles, prüft so auch Dateien mit unveränderten Metadaten
  und fängt Lesefehler in selten benutzten Dateien ab. Er entsteht nur mit Änderungserkennung `metadata` und einem
  Zeitplan. Einstellbar beim Anlegen (GUI, TUI, `pbsgui add --weekly-data/--no-weekly-data --data-schedule`) und danach
  (GUI Backup-Tab, TUI `c`, `pbsgui detection NAME --weekly-data on|off --data-schedule …`); `pbsgui backup NAME --data`
  liest einmalig alles; `pbsgui status` zeigt den Timer.
- **Sperre pro Profil:** Es läuft nie mehr als ein Backup desselben Profils gleichzeitig (Zeitplan, wöchentlicher Lauf und
  manueller Start). Ein zweiter Lauf wartet bis zu 4 Stunden auf den ersten, statt mit einem PBS-Fehler abzubrechen.

### Geändert
- Snapshots im neuen Modus enthalten geteilte Archive (`x.mpxar.didx` + `x.ppxar.didx` statt `x.pxar.didx`). pbsgui
  behandelt beide als dasselbe Archiv `x.pxar` (Dateibrowser, Wiederherstellung, Rettungs-ISO); `restore` und `mount`
  des Clients akzeptieren den Namen `x.pxar` weiterhin.

## [0.5.0] - 2026-10-23

### Hinzugefügt
- **TUI, Server hinzufügen:** Dropdowns für **Datastore** und **Namespace** (gefüllt nach „Verbindung prüfen“; Namespace
  zusätzlich „Wurzel“ und mit Weg A „Neuen Namespace anlegen …“). Die Eingabefelder bleiben als Rückfall und bleiben mit
  der Auswahl synchron. (Die GUI hatte editierbare Auswahllisten bereits.)
- **Zeitplan beim Anlegen** (GUI, TUI und `pbsgui add --schedule`): Auswahl von stündlich bis wöchentlich oder eigener
  OnCalendar-Ausdruck mit Vorschau des nächsten Laufs. Ein ungültiger Ausdruck wird geprüft, bevor ein Zugang angelegt
  wird. Bei einem Vollbackup mit automatischem Schlüssel wird der Zeitplan erst nach dem Schlüssel-Export eingerichtet
  (TUI `k`, GUI „Schlüssel exportieren“, `pbsgui key export|confirm`).
- **Erstes Backup direkt starten** (GUI, TUI und `pbsgui add --backup-now`). Bei gesperrtem Vollbackup (Schlüssel noch
  nicht exportiert) wird erklärt, was fehlt, statt zu scheitern; mit Datenbank-Dumps kommt zuerst die Zugangs-Einrichtung.
- **Datenbank-Dumps (optional)** in GUI, TUI und Kommandozeile: Postgres- und MariaDB/MySQL-Container werden vor dem
  Backup gedumpt und als eigenes Archiv `dbdumps.pxar` mitgesichert. Erkennung über alle Docker-kompatiblen Sockets
  (System-Daemon und rootless-Daemons aller Benutzer) anhand der eingehängten Datenverzeichnisse, nicht nach Namen;
  gestoppte Container werden nicht gedumpt. Postgres braucht keinen Zugang. Für MariaDB/MySQL wird ein Zugang
  ausdrücklich hinterlegt (verschlüsselt, nie aus `.env` oder der Container-Umgebung gelesen) oder ein Dump-Benutzer mit
  reinen Leserechten angelegt; Passwörter gehen nur über stdin. Ein fehlgeschlagener Dump verhindert das Backup nie, der
  letzte gute Dump bleibt erhalten. Dumps werden pro Container überschrieben; Dateien von Containern, die länger als
  14 Tage nicht mehr erkannt werden, räumt pbsgui auf (erkannte Container nie).
  Bedienung: Checkbox beim Anlegen, TUI `p`, GUI „Datenbanken und Zugänge …“, `pbsgui add --db-dump`,
  `pbsgui dbdump NAME [--on|--off|--set|--create-user|--remove|--run]`.

## [0.4.0] - 2026-10-23

### Hinzugefügt
- **Lizenz:** AGPL-3.0-or-later (`LICENSE`, Paket-Metadaten, Debian-`copyright`).
- **Installation mit einem Befehl:** `scripts/install.sh` richtet APT-Repositories und alle Pakete ein (`--no-gui`, `--no-client`,
  `--version`, `--uninstall`); neue Anleitung `docs/INSTALLATION.md`.
- Signiertes APT-Repository auf GitHub Pages (`https://nienhausdavid.github.io/pbsgui`).
- **Fortschritt beim Backup:** Balken mit Prozent, Menge, Geschwindigkeit und Restzeit in GUI (Backup-Tab), TUI
  (Log-Tab) und Kommandozeile (`pbsgui backup`). Der Client gibt beim Backup selbst keinen Fortschritt aus; die App misst
  den Lesezähler des Clients und vergleicht ihn mit der Größe des letzten Backups (beim ersten Vollbackup mit dem
  belegten Platz, beim ersten Home-Backup unbestimmt). Gegen den echten Server geprüft: 480 von 480 MB gelesen.

### Behoben
- Release-Workflow: Die ISO wird in einem Debian-13-Container gebaut (der `live-build` der Ubuntu-Runner war zu alt);
  mit `workflow_dispatch` und `tag=vX.Y.Z` lässt sich eine ISO nachträglich an ein vorhandenes Release hängen.
- `.sha256`-Datei der ISO enthält den Dateinamen ohne Pfad.
- `pbsgui-run` und `pbsgui backup` geben Ausgaben sofort aus (vorher gepuffert, wenn sie in eine Pipe liefen).

## [0.3.0] - 2026-10-18

Erste veröffentlichte Version. (Die Zwischenstände 0.1.0 und 0.2.0 waren nur interne Entwicklungsstände.)

### Hinzugefügt
- **Oberflächen:** Qt-GUI (`pbsgui`), Terminal-Oberfläche (`pbstui` / `pbsgui tui`) und Kommandozeile
  (`pbsgui list|show|add|probe|mounts|backup|snapshots|files|restore|schedule|status|key|recovery|rescue|remove`).
- **Einrichten:** Weg A (einmalig als root: Benutzer, Token, Namespace und ACLs werden angelegt) oder Weg B
  (vorhandener API-Token); Fingerprint-Pinning, Datastore- und Namespace-Prüfung.
- **Backup:** Home oder ganzes System (Dateiebene), wählbare Laufwerke (intern/USB/Bind-Duplikate erkannt),
  clientseitige Verschlüsselung standardmäßig an mit automatisch erzeugtem Schlüssel.
- **Zeitpläne:** systemd-Timer als Benutzer- oder System-Units; Geheimnisse über `systemd-creds`.
- **Wiederherstellung auf neuem PC:** Datenträger-Metadaten und Notfallblatt, Pflicht-Schlüsselexport,
  Rettungs-ISO (Debian 13, UEFI/BIOS) mit geführtem Assistenten (`pbsgui rescue`); LUKS wie im Original,
  neu verschlüsselt oder ohne Verschlüsselung.
- **Einzelne Dateien wiederherstellen:** Dateibrowser (GUI/TUI/CLI) mit Suche; Überschreiben am Originalort nur im
  Home-Verzeichnis, mit Sicherung der alten Dateien.
- **Paketierung:** `.deb`-Paket, signiertes APT-Repository-Skript, GitHub-Workflows (CI, Release, ISO).
- `pbsgui --version` und Versionsanzeige in GUI und TUI.

### Bekannte Einschränkungen
- Nicht auf echter Hardware, mit BIOS-Boot der ISO, Secure Boot oder WLAN getestet (Tests liefen in QEMU/UEFI).
- System-Scope-Zeitpläne und Root-Passwort-Login mit 2FA sind nur eingeschränkt praktisch getestet.
- Die Rettungs-ISO bringt kein FUSE mit; der Dateibrowser dort ist nicht vorgesehen.

[Unreleased]: https://github.com/nienhausdavid/pbsgui/compare/v0.9.8.2...HEAD
[0.9.8.2]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.9.8.2
[0.9.8.1]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.9.8.1
[0.9.8]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.9.8
[0.9.7]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.9.7
[0.9.6]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.9.6
[0.9.5]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.9.5
[0.9.4]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.9.4
[0.9.3]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.9.3
[0.9.2]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.9.2
[0.9.1]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.9.1
[0.9.0]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.9.0
[0.8.3]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.8.3
[0.8.2]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.8.2
[0.8.1]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.8.1
[0.8.0]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.8.0
[0.7.0]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.7.0
[0.6.1]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.6.1
[0.6.0]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.6.0
[0.5.0]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.5.0
[0.4.0]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.4.0
[0.3.0]: https://github.com/nienhausdavid/pbsgui/releases/tag/v0.3.0
