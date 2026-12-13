# Changelog

**English** · [Deutsch](CHANGELOG.de.md)

All notable changes are listed here. Format after [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
versions after [Semantic Versioning](https://semver.org/): `MAJOR.MINOR.PATCH`
(MAJOR = incompatible change, MINOR = new feature, PATCH = bug fix). A fourth number (`0.9.8.1`) is a small follow-up to that release.
Version 0.x: the interfaces (profile format, commands) may still change.

## [Unreleased]

## [0.9.8.2] - 2026-12-13

### Fixed
- Full system backups asked for the administrator password again and again: for each save of the profile (after creating it often four times or more) and twice for "Back up now". The package now has its own root helper with a polkit rule that keeps the password for a few minutes (`auth_admin_keep`, as `update-alternatives` does), saving an unchanged profile no longer needs root, and a new profile is stored together with its key in one step. Over SSH without a local session polkit still asks every time.
- The file browser (`pbsgui files`, the file dialogs of GUI and TUI, `pbsgui restore --path`) fetched the file list from the server every time. It now uses the same cache as search and comparison.
- File names that are not valid UTF-8 (old Latin-1 names) were shown wrongly (`cafxE9.txt`) and could not be restored on their own. The command line prints them byte for byte now, and restoring such a file works. GUI and TUI still cannot display the invalid byte itself.
- pbstui: closing the database dump dialog before its container search had finished could end the program with an error (`NoMatches: #db-list`).

### Changed
- Tests: a search over snapshots with a million entries must stay below 100 MiB, so a memory problem like the one in 0.9.7 shows up before a release. The tests no longer write file lists into the developer's own cache.

## [0.9.8.1] - 2026-11-16

### Fixed
- The first search after a new backup held the whole file list of the new snapshot in memory (about 1.3 GiB on a server with 940,000 entries). The list now runs from the client straight into the compressed cache file: 184 MiB on the same machine.

## [0.9.8] - 2026-11-16

### Fixed
- Search in all snapshots and "all versions of a file" kept the file trees of every snapshot in memory. On a server with 17 snapshots of about 940,000 entries each this took almost 7 minutes and 7.7 GiB of memory, even with all file lists cached. Now the snapshots are processed one after the other and line by line: 13 seconds and 29 MiB on the same machine.
- Reading a file list is faster (comparison of two large snapshots: 55 s → 34 s).
- pbstui: comparison and file preview showed the end of the text instead of the beginning.
- English interface: "aktiv"/"inaktiv" in `pbsgui list` and `pbsgui status`, "letzter Lauf" in `pbsgui show` and the title "Datenbank-Dumps" were not translated.

### Changed
- Search in all snapshots and file versions show which file list is being read ("file list 3 of 17"), and closing the dialog stops the run after the current snapshot.
- Snapshot lists show the archive names (`root.pxar, dbdumps.pxar`) instead of the internal file names (`root.ppxar.didx, root.mpxar.didx, …`), which filled the column without saying anything. `pbsgui snapshots --json` is unchanged.

## [0.9.7] - 2026-11-16

### Fixed
- Restore test: the comparison with the original never took place ("0 compared with the original"), because the client writes local time into the catalog and pbsgui compared it with UTC. Unchanged files are now compared by SHA-256 again.
- Restore test and file restore of a full backup without administrator rights: files that only root may read were reported as "not in the archive" and counted as errors, so the test failed although the backup was fine. They are now shown as locked, are not an error, and the test draws other files instead. A test in which nothing could be read does not pass.
- Dashboard: a token without audit right on the datastore led to "0 B of 0 B used (0 %)"; it now says that the usage cannot be queried.
- pbstui: the right-hand panel was as wide as the whole screen and was cut off on the right (long lines, the right border, the check boxes in the history). It now fits the screen; long values in the overview wrap inside their column, the dashboard table adapts to the width, and loading the snapshots shows an indicator.
- pbsgui: table headers are aligned with their columns, the status dots are easier to see on the selected profile, and "Add server" fits into the narrow side bar.

## [0.9.6] - 2026-11-16

### Changed
- pbstui: the overview is a two-column table with sections, problems are shown in red, a successful last run in green. Each profile has a dot for its last run. The footer shows the common keys only; `?` lists all keys by group. Dialogs carry their title in the frame, every input field keeps its name in the frame while you type, and the buttons sit side by side. The history tab no longer wastes half the screen on the filter row.
- pbstui: a confirmation starts on "No" (an accidental Enter confirms nothing) and takes `y`/`j` and `n`.
- pbsgui: profiles show a dot for the last run (green, red, blue while running, grey for none). Dashboard and history mark the result with colour and a dot. Button rows wrap instead of setting the minimum width of the window (the right edge of the boxes was cut off). The snapshot tab says what to do while the list is empty. Table headers are left-aligned, selection boxes have a proper arrow, buttons show the keyboard focus. "Add server" scrolls on small screens. Qt's own texts (Yes/No/Cancel, file dialogs) follow the language of the interface.

### Security
- Key files: exporting a key or the private master key no longer follows a symbolic link at the target (GUI, TUI, command line), and the file gets mode 0600 before the secret is written.
- pbsgui: a copied key is marked as a secret for clipboard managers (KDE Klipper and others do not keep it in their history) and is also removed from the clipboard when the program quits, not only after two minutes.
- pbsgui: the folder for the drawn icons in `/tmp` is checked (own, mode 0700, no link). Before, another local user could prepare it as a link and have files of this user overwritten.
- Web interface of the rescue ISO: methods the HTTP library does not know (TRACE, PROPFIND …) and unreadable requests are counted by the rate limit and get an empty answer instead of the library's error page. The lists of locked addresses are bounded.
- Restore to a smaller disk: damaged LVM metadata in the backup yields an error message instead of ending the wizard.

### Fixed
- pbsgui and pbstui: "Add server" with the name of an existing profile silently replaced that profile and its token (the default name is the host name, so the second server of a computer hit this). The name is now refused before the access is created.
- pbsgui: after switching the profile, the snapshots of the previous profile could still be used ("Recover key" took them; a late answer filled the table of the new profile). They are dropped now.
- pbstui: choosing a database container in the database dialog changed the selected profile behind the dialog (with a single profile, none was selected afterwards).
- pbstui: several errors ended the program instead of showing a message: saving the private master key or the recovered key to a folder that does not exist or is not writable (the unsaved master key was lost with it), a port that is not a number, a master key file that is not text, a restore target that is a file, an unexpected error during a backup.
- pbstui: messages with square brackets (`[r]`, `[k]`) were shown without the bracketed part.
- Rescue wizard: "Quit" during a running restore asks once more (an abort leaves a half-written disk). A missing `nmtui` and a failing VPN disconnect show a message. The hint after a failed update names the right keys (F2, F3).
- pbsgui: saving the emergency sheet or a key to a place without write permission shows a message. Restoring a snapshot into a folder that is not empty asks first.
- English interface: several texts were still German (state of the schedule, scope of the profile, notes when shrinking a disk, results of the restore test, which were also not coloured).

## [0.9.5] - 2026-11-16

### Added
- Recover the key with the master key directly in the rescue wizard (button in step 1, finds `master-private.pem` on USB sticks), in the web interface of the rescue ISO and in pbstui (key `K`). The key is fetched from the newest snapshot with a key copy and stays in memory only. `pbsgui rescue recover-key` asks for the passphrase only if the master key has one.

### Security
- Web interface of the rescue ISO: the TLS handshake has a time limit (silent connections used to hold all 48 slots forever), aborted connections no longer write a stack trace to the log in RAM, and paths or methods from the network reach the console without control characters (no terminal escape sequences).
- Web interface: the name of the WireGuard interface is checked before it becomes part of a file path (before, a logged-in user could write arbitrary `.conf` files with it).
- Restore: token and passphrases from the environment only reach the step that talks to the server, no longer the other tools and the chroot into the target system. For VM images device names are passed as arguments instead of shell text. USB sticks are mounted with `nosuid,nodev,noexec`. The command line no longer leaves a temp file with the connection data behind.
- Restoring files: paths with `..` and directory links inside the archive can never read files of this computer or write outside the target folder. Snapshots with an invalid type or backup ID from the server are dropped (they would become program arguments and file names).
- Full backup: a LUKS header from the time the profile was still encrypted no longer stays in the recovery folder of a backup that is now unencrypted.
- NetBird: the management URL must be `https://` (the message already said so, but `http://` was accepted). OpenVPN and database passwords with a line break are rejected.

### Fixed
- Web interface: after a dry run the access data was cleared; the real run afterwards wiped the disk and then failed when restoring the files. The access data now stays until the real run, and no run starts without it.
- Master key: if the private part never reaches the user (target file already exists, saving fails, dialog cancelled), the public part is removed again. Before, a master key stayed registered that had no private part, and a new one could not be set up.
- Profile names like `.` or `..` no longer yield a folder name that points to the state directory itself.
- Tests: the system scope (`/etc/pbsgui`, `/var/lib/pbsgui`) points to an empty directory; on a computer with pbsgui installed three tests failed otherwise and `scripts/release.sh` aborted.

## [0.9.4] - 2026-11-15

### Changed
- pbstui: "Copy key" detects the terminal (XTVERSION/DA2). Terminals without clipboard access over SSH (GNOME Terminal and other VTE terminals, macOS Terminal.app) get the text shown for selecting with the mouse; for unknown terminals pbstui sends it to the clipboard and also shows it.

## [0.9.3] - 2026-11-15

### Added
- Master key without a passphrase: leave the passphrase empty (GUI, TUI) or use `pbsgui key master-create NAME --no-passphrase`; the pair is created with openssl and the private file is then the only protection.

### Fixed
- APT repository: indexes for amd64 and arm64 added; `apt update` no longer reports that the repository does not support amd64.
- pbstui over SSH: "Copy key" now uses the terminal clipboard (OSC 52) and thus fills the clipboard of the local PC; before, the clipboard tools of the remote machine were used.

## [0.9.2] - 2026-10-24

### Added
- **Master key (insurance against losing the encryption key):** set up in the GUI (“Set up the master key …”), the TUI (`M`) or with
  `pbsgui key master-create NAME --output FILE|--clipboard`. pbsgui creates a 4096-bit RSA pair with the client (the passphrase goes through a
  pseudo terminal, never as an argument), enters the **public** part into the profiles (all encrypted profiles by default, so one private key
  serves all devices) and hands out the **private** part once for you to back up (clipboard or a 0600 file; pbsgui never stores it). The dialog
  only closes after you confirm that the private key and its passphrase are backed up. From then on every snapshot contains a copy of the key that only
  the private master key opens. Existing public keys of other devices can be used (`key master-use`, GUI “Use a public master key …”).
- **Recover the key:** `pbsgui key recover NAME --master-key FILE --output FILE` (GUI “Recover the key …”), and on the rescue ISO without a profile
  `pbsgui rescue recover-key --server … --master-key FILE --output key.json`; use the result as `--keyfile`. Only snapshots created with a master key contain
  the copy. `key recover --install` puts the key back into the profile if the old one is lost.
- The dashboard, `pbsgui key info`, the GUI and the emergency sheet show whether a master key is set up and whether its private part is confirmed as backed up.

## [0.9.1] - 2026-10-24

### Added
- **Copy the key and emergency kit to the clipboard:** GUI buttons “Copy key”, “Copy key + emergency sheet” and “Copy emergency sheet”,
  the same buttons in the TUI overview (and key `y`), `pbsgui key copy|copy-kit|copy-sheet NAME` (uses `wl-copy`, otherwise `xclip` or `xsel`; the package `pbstui` now depends on `wl-clipboard`;
  the text goes through stdin). The emergency kit contains the emergency sheet and the secret key; the GUI clears the clipboard after 2 minutes.
  Key and kit count as a safe export and lift the block on the encrypted full backup.
- **The backup starts by itself after the key is backed up:** if the full backup is still blocked, the GUI (and the TUI with `b`) offers to copy the key
  and emergency sheet to the clipboard right away; afterwards the backup starts without a further export dialog.

### Fixed
- Tray: the “Back up now” submenu could disappear (a reference was not kept).

## [0.9.0] - 2026-10-24

### Added
- **Change the server afterwards:** the server, port, fingerprint, datastore, namespace and token of an existing profile can be changed
  (`pbsgui server NAME …`, GUI “Change server …” in the Backup tab, TUI `i`). Profile name, key, sources, schedule and history stay.
  The new settings are checked with the real client before saving (otherwise everything stays unchanged); a changed token ID needs its
  secret, a new fingerprint must be confirmed explicitly. Existing snapshots stay on the old target, the next backup uploads everything again
  to the new one (the key still fits).
- **Bilingual: German and English.** GUI, terminal interface, command line, rescue wizard and web interface (`index.en.html`)
  follow the system language (`LANG`); choose explicitly with `pbsgui language de|en|auto` (file `~/.config/pbsgui/language`, in the GUI at the bottom left)
  or `PBSGUI_LANG`. The source strings are German and double as keys (`tr("Text {0}", value)`), the translations live in
  `src/pbsgui/i18n/en_*.py`; a test checks that every text is translated and the placeholders match. README, installation, restore,
  security and the CHANGELOG exist in English (`README.md`, `docs/INSTALLATION.md`, `docs/RESTORE.md`, `SECURITY.md`, `CHANGELOG.md`);
  the German versions are called `*.de.md`.

### Added
- **VM backups from Proxmox VE onto physical disks (V2P)** with the rescue ISO: snapshots `vm/<id>/…` with image archives
  (`drive-*.img`) can be written to one or more disks (command line `pbsgui rescue vm-snapshots|vm-run`,
  tick box in the terminal wizard, “Kind of restore” in the web interface). Mapping of source to target disks, boot disk from the
  VM configuration, confirmation by typing all target disks. Afterwards automatic repairs that can be switched off individually, for
  Debian/Ubuntu guests: enlarge partition, LUKS, LVM and file system to a larger disk, initramfs with all drivers
  (`MODULES=most`), GRUB (UEFI with fallback, or BIOS), network interface names, `qemu-guest-agent` and `cloud-init`. Checked in
  QEMU/UEFI (VM with LUKS, LVM, two disks, larger target disks: boots, data matches) and with real loop devices.
  Windows/Solaris guests and smaller target disks are rejected.

### Added
- **Restore and search across all snapshots** (GUI, TUI, command line):
  - **File versions:** `pbsgui versions NAME /path/file` shows all versions of a file from all snapshots (same size and
    modification time = same version), `--restore NO --target FOLDER` fetches one of them. GUI: file browser → “Versions …” with a preview
    of every version; TUI: `v` in the file browser.
  - **Search in all snapshots:** `pbsgui find NAME PATTERN` also finds long-deleted files (column “In newest”). GUI:
    Snapshots → “Search in all snapshots …”; TUI: `g`. The file lists are cached per snapshot
    (`~/.cache/pbsgui/catalogs`, readable only by the user; for encrypted backups file names are stored there in plain text),
    the first run is slow, further ones are fast.
  - **Compare two snapshots:** `pbsgui diff NAME [OLD] [NEW]` (default: previous against newest), new/changed/deleted
    files, whole folders summarized. GUI: “Compare …”; TUI: `x`.
  - **Preview** in the file browser (GUI: text, images, hex dump next to the tree; TUI: `p`; `pbsgui preview NAME PATH`), without
    restoring. Symbolic links are never followed.
  - **Restore test:** `pbsgui restore-test NAME` fetches random files into a throwaway folder (in RAM) and checks
    readability, size and, if the original is unchanged, the SHA-256. Exit code 1 on error, so the test can be used from a
    schedule. GUI: “Restore test …”; TUI: `w`. The last result appears in the dashboard.
- **Overview and operation:**
  - **Dashboard** (`pbsgui dashboard`, GUI tab, TUI `e`): per profile status, last backup, duration, size, growth against the
    previous snapshot and 30 days ago, number of snapshots, warnings (overdue backup, errors, key not backed up);
    plus datastore usage and deduplication factor (as of the last garbage collection) if the token may read them.
    Deduplication per profile cannot be determined exactly from the client, so the value applies to the whole datastore.
  - **History** (`pbsgui history`, GUI tab, TUI `h`): every run (scheduled or manual) is stored with its output
    (`<state>/history`, the last 200 per profile), filterable by profile, “errors only”, period and text.
  - **Tray icon:** shows “running”, “error” or “all good”, a “Back up now” menu per profile, reports new errors on the desktop.
    Optionally the interface keeps running in the background when closed and starts at login (`pbsgui tray`, both
    can be set in the tray menu). The schedules keep running independently through systemd.

### Added
- **Web interface for the restore** (rescue ISO, for VPS and servers without a convenient console): `pbsgui web --daemon`, `F5` or
  the “Web” button in the wizard. Shows the address, a random password (4 words, each followed by a number, about 78 bits) and the TLS fingerprint.
  In the browser the same steps as in the terminal wizard: VPN, server, snapshot, disk and encryption, plan, confirmation
  by typing the device name, live log, restart. Standard library only (HTTPS, self-signed certificate).
  Protection: rate limiting, lockouts of growing length, shutdown after too many failed attempts, **honeypot** (invisible
  form field and decoy addresses such as `/wp-login.php`, `/.env`: hits are locked out and reported on the console), a single session
  with idle and total time limits, CSRF token, content security policy, limited request size and connections. `--bind`, `--port`,
  `--timeout`, `--status`, `--stop`.

### Added
- **Rescue ISO with VPN:** WireGuard, OpenVPN and NetBird are included (NetBird from the NetBird repository). In the wizard with `F3` or the “VPN” button
  (find a configuration on a USB stick, connect, disconnect, status), on the command line with `pbsgui vpn status|find|up|down`.
  Passwords and setup keys are never passed as a program argument (OpenVPN credentials only briefly in a 0600 file in RAM, NetBird through the
  environment `NB_SETUP_KEY`).
- **Programs update themselves when the ISO starts:** `pbsgui-update.timer` runs `pbsgui update` at boot (and repeats every 2 minutes until it
  works): fetch package lists and update `pbstui`, `proxmox-backup-client`, `netbird`, `wireguard-tools`, `openvpn`
  only if installed. Sources: pbsgui repository, Proxmox, NetBird, Debian (now also in the finished live system).
  The wizard waits up to 45 s for the result at start (any key skips); by hand with `F4` in the wizard or
  `pbsgui update`; after an update of `pbstui` the wizard restarts on request.

## [0.8.3] - 2026-10-24

### Changed
- **Two Debian packages:** `pbstui` (core, command line `pbsgui`, terminal interface `pbstui`, schedules `pbsgui-run`; without Qt, for
  servers) and `pbsgui` (Qt interface and launcher; depends on `pbstui` of the same version, so it includes it). Until now everything was
  in one package, with the Qt parts only recommended. An upgrade from 0.8.2 or earlier works without manual steps (`Replaces`/`Breaks`;
  tested in a container). The installer `scripts/install.sh --no-gui` installs only `pbstui`; the rescue ISO contains only
  `pbstui`. `pbsgui` without arguments explains how to install the GUI later if only `pbstui` is present.

## [0.8.2] - 2026-10-24

### Security
Review with `ruff`, `bandit`, `pip-audit` and a walk through the security-critical places; no serious findings, but these hardenings:
- **No root code from user folders:** full backup (`pkexec`) and system schedules only start Python as root if the code
  and the interpreter belong to root and are not writable by others (Debian package). In a development checkout or
  a virtual environment this is refused, with a hint; exception only with `PBSGUI_ALLOW_USER_CODE_AS_ROOT=1`.
- **Root helper** (`pbsgui.cli.admin`) now only accepts the known kinds of secrets (`token`, `keypass`, `key`, `dbdump`) and
  schedule actions; before, a name such as `../../x` would have created a file outside the secret folder.
- **systemd units:** profile name and schedule are stripped of control characters (line break) and `%` so that they cannot smuggle in their own
  directives; additionally `ProtectKernelModules`, `ProtectControlGroups`, `LockPersonality`, `RestrictSUIDSGID`.
- **Key in RAM:** the briefly decrypted key lives in `/run` or `/dev/shm` also as root (where `XDG_RUNTIME_DIR` is missing),
  no longer in the disk-backed `/tmp`. An exported key always gets mode 0600, even if the file already existed.
- **PBS API:** datastore and token names are escaped in the path.
- `assert` as a runtime check replaced by real error checks (also effective with `python -O`); silent `except: pass`
  in the rescue interface now reports the reason.
- **CI:** new job “Security checks” (`ruff`, `bandit`, `pip-audit`); new tests `tests/test_security.py`;
  `SECURITY.md` describes protections and limits.

## [0.8.1] - 2026-10-24

### Added
- **Dark mode** in the GUI: switch at the top right with “System” (follows the desktop, also when it changes at runtime), “Light” and
  “Dark”; the choice is remembered.
- **Own title bar with minimize, maximize/restore and close** at the top right (GNOME otherwise shows neither minimize nor
  maximize). Move by dragging the bar, double-click maximizes, resizing at all edges
  and corners. With `PBSGUI_NATIVE_FRAME=1` the system frame stays.

### Changed
- **Higher contrast** in the GUI: text at least 7:1, secondary text at least 4.5:1, borders at least 3:1 (secured by a
  test); ticks, selection and tabs clearer, uniform colors also in dialogs.

## [0.8.0] - 2026-10-24

### Added
- **Restore onto a smaller disk** (“resize”; wizard: tick box when the disk is too small,
  `pbsgui rescue run --shrink`, offered interactively). EFI and `/boot` keep their size, swap is shrunk
  proportionally (at least 1 GiB), the remaining partitions and LVs share the rest proportionally, but never
  below used space + 20 % reserve (at least 2 GiB); otherwise an error message with the required minimum size. UUIDs are
  kept, the LVM metadata is rewritten for the smaller physical volume, the partition table rewritten
  (GPT backup header at the end of the disk). The plan shows old -> new. Works with all three
  encryption modes. Not supported: VGs across several disks, thin pools/snapshots/RAID, extended MBR partitions.
  Checked in QEMU/UEFI with a real full backup (477 GB laptop, 33 GiB used) onto a 64 GB disk: all UUIDs
  the same, the system boots up to the login.
- Full backups store the used space per mount point as `fsusage.json` in the recovery data (basis
  for “resize”; for older backups it is estimated from the snapshot size).

### Changed
- **Faster GUI:** starting took about 4 s because the key secret was decrypted twice through `systemd-creds`,
  only to display “key present?”. Now a file check is enough (`SecretStore.exists`); start and profile switch
  take about 0.1 s.
- **Reworked GUI:** uniform look (Fusion style, stylesheet based on the system palette, light and dark),
  header with server and scope, settings in groups and scrollable, fixed action bar (“Back up now”),
  log in its own movable area. The window can be shrunk to about 700 × 490 (before at least
  780 × 780) and remembers its size and position.

## [0.7.0] - 2026-10-24

### Added
- **Passwordless dump access for MariaDB, entirely without a root password:** `pbsgui dbdump NAME --setup-access CONTAINER` (TUI:
  button “Set up without a password” in `p`, GUI: the same button in the dialog “Databases and access”) creates a user `mysql`
  with the login type `unix_socket` in the container (read-only; only applies to the operating system user of the same name in the
  container, i.e. to everyone allowed to `docker exec`, as with Postgres). No password is needed and none is stored: the container
  is stopped cleanly once for about 15 to 40 seconds, a throwaway container with the same image and the same data runs the SQL file
  with `--init-file`, then the original container runs again (also on errors, otherwise with the hint `docker start …`). Once the access
  is set up it is preferred for the dump; a stored password remains as a fallback. Measured with `mariadb:11`: dump without a password
  works, `DROP`/`INSERT`/`CREATE USER` are rejected, as `root` in the container the user is rejected.

## [0.6.1] - 2026-10-24

### Changed
- **Database dumps are backed up uncompressed** (`*.sql` instead of `*.sql.gz`). PBS compresses the blocks itself and
  recognizes unchanged parts; a gzip stream on the other hand changes completely and was uploaded in full on every run
  (measured: 140 MiB per run for the Immich dump). A new dump replaces the old `.sql.gz` of the container;
  if the new dump fails, the old one is kept.

## [0.6.0] - 2026-10-23

### Added
- **Change detection (`--change-detection-mode metadata`):** the client only reads files whose metadata changed since
  the last backup, instead of reading every file completely every time (measured: 0 MiB read for
  unchanged data). On by default when creating in the GUI, TUI and `pbsgui add` (`--change-detection legacy`
  switches it off); existing profiles stay classic and can be switched: GUI (Backup tab), TUI (`c`),
  `pbsgui detection NAME [metadata|legacy]`. The first backup after switching reads everything once. Needs a
  PBS server from version 3.3. The progress bar then shows “changed files only” instead of a percentage.
- **Weekly check run in mode `data` (on by default):** a second systemd timer (`pbsgui-NAME-data.timer`,
  Sundays 03:00 by default) reads everything again once a week, thereby also checks files with unchanged metadata
  and catches read errors in rarely used files. It only exists with change detection `metadata` and a
  schedule. Adjustable at creation (GUI, TUI, `pbsgui add --weekly-data/--no-weekly-data --data-schedule`) and afterwards
  (GUI Backup tab, TUI `c`, `pbsgui detection NAME --weekly-data on|off --data-schedule …`); `pbsgui backup NAME --data`
  reads everything once; `pbsgui status` shows the timer.
- **Lock per profile:** never more than one backup of the same profile runs at the same time (schedule, weekly run and
  manual start). A second run waits up to 4 hours for the first one instead of aborting with a PBS error.

### Changed
- Snapshots in the new mode contain split archives (`x.mpxar.didx` + `x.ppxar.didx` instead of `x.pxar.didx`). pbsgui
  treats both as the same archive `x.pxar` (file browser, restore, rescue ISO); `restore` and `mount`
  of the client still accept the name `x.pxar`.

## [0.5.0] - 2026-10-23

### Added
- **TUI, add server:** drop-downs for **datastore** and **namespace** (filled after “Check connection”; namespace
  additionally “root” and with way A “Create a new namespace …”). The input fields stay as a fallback and stay in sync with
  the selection. (The GUI already had editable selection lists.)
- **Schedule at creation** (GUI, TUI and `pbsgui add --schedule`): choice from hourly to weekly or a custom
  OnCalendar expression with a preview of the next run. An invalid expression is checked before any access is
  created. For a full backup with an automatic key the schedule is only set up after the key export
  (TUI `k`, GUI “Export the key”, `pbsgui key export|confirm`).
- **Start the first backup right away** (GUI, TUI and `pbsgui add --backup-now`). If a full backup is blocked (key not yet
  exported) it explains what is missing instead of failing; with database dumps the access setup comes first.
- **Database dumps (optional)** in the GUI, TUI and command line: Postgres and MariaDB/MySQL containers are dumped before the
  backup and backed up as the separate archive `dbdumps.pxar`. Detection over all Docker-compatible sockets
  (system daemon and rootless daemons of all users) by the mounted data directories, not by names;
  stopped containers are not dumped. Postgres needs no access. For MariaDB/MySQL an access is
  stored explicitly (encrypted, never read from `.env` or the container environment) or a dump user with
  read-only permissions is created; passwords only go through stdin. A failed dump never prevents the backup, the
  last good dump is kept. Dumps are overwritten per container; pbsgui cleans up files of containers that have not been
  detected for more than 14 days (never detected containers).
  Operation: checkbox at creation, TUI `p`, GUI “Databases and access …”, `pbsgui add --db-dump`,
  `pbsgui dbdump NAME [--on|--off|--set|--create-user|--remove|--run]`.

## [0.4.0] - 2026-10-23

### Added
- **License:** AGPL-3.0-or-later (`LICENSE`, package metadata, Debian `copyright`).
- **Installation with one command:** `scripts/install.sh` sets up APT repositories and all packages (`--no-gui`, `--no-client`,
  `--version`, `--uninstall`); new guide `docs/INSTALLATION.md`.
- Signed APT repository on GitHub Pages (`https://nienhausdavid.github.io/pbsgui`).
- **Progress during the backup:** bar with percentage, amount, speed and remaining time in the GUI (Backup tab), TUI
  (Log tab) and command line (`pbsgui backup`). The client itself prints no progress during the backup; the app measures
  the read counter of the client and compares it with the size of the last backup (for the first full backup with the
  used space, for the first home backup indeterminate). Checked against the real server: 480 of 480 MB read.

### Fixed
- Release workflow: the ISO is built in a Debian 13 container (the `live-build` of the Ubuntu runners was too old);
  with `workflow_dispatch` and `tag=vX.Y.Z` an ISO can be attached to an existing release afterwards.
- The `.sha256` file of the ISO contains the file name without a path.
- `pbsgui-run` and `pbsgui backup` print output immediately (before, buffered when piped).

## [0.3.0] - 2026-10-18

First published version. (The intermediate states 0.1.0 and 0.2.0 were internal development states only.)

### Added
- **Interfaces:** Qt GUI (`pbsgui`), terminal interface (`pbstui` / `pbsgui tui`) and command line
  (`pbsgui list|show|add|probe|mounts|backup|snapshots|files|restore|schedule|status|key|recovery|rescue|remove`).
- **Setup:** way A (once as root: user, token, namespace and ACLs are created) or way B
  (existing API token); fingerprint pinning, datastore and namespace check.
- **Backup:** home or entire system (file level), selectable drives (internal/USB/bind duplicates detected),
  client-side encryption on by default with an automatically generated key.
- **Schedules:** systemd timers as user or system units; secrets through `systemd-creds`.
- **Restore on a new PC:** disk metadata and emergency sheet, mandatory key export,
  rescue ISO (Debian 13, UEFI/BIOS) with a guided wizard (`pbsgui rescue`); LUKS as in the original,
  re-encrypted or without encryption.
- **Restore single files:** file browser (GUI/TUI/CLI) with search; overwriting at the original location only in the
  home directory, with a backup of the old files.
- **Packaging:** `.deb` package, signed APT repository script, GitHub workflows (CI, release, ISO).
- `pbsgui --version` and version display in the GUI and TUI.

### Known limitations
- Not tested on real hardware, with BIOS boot of the ISO, Secure Boot or Wi-Fi (tests ran in QEMU/UEFI).
- System-scope schedules and root password login with 2FA are only tested to a limited extent in practice.
- The rescue ISO brings no FUSE; the file browser is not intended there.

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
