# PKG Viewer 1.20.6

Stable release — replaces 1.20.5 as the latest version. Users on older versions get the update prompt and can update in place from the app. Includes all changes from 1.20.6-pre1, pre2 and pre3.

## Look and feel
- Graphite theme polish, dark native window frames and newly polished dialogs

## Rename
- New **Replace spaces with _** checkbox in both Rename and Batch rename, with a live preview and a saved preference (off by default); existing underscores are preserved such as Content ID (`_00_`) and split suffixes (`_7.pkg`), and `Title - ID` becomes `Title-ID`
- **Current name is now selectable and copyable** in the Rename dialog: drag-select any part, double-click a word, then press Ctrl+C
- New **Copy current** and **Copy new name** buttons, plus right-click menus (Copy, Select All) on the name fields
- The checkbox also works with custom patterns; CLI gets `--batch-rename ... --replace-spaces`

## PKG Sender handoff
- New **Send to PKG Sender** button: hands the open `.pkg` to PKG Sender — delivered to a running instance over its local IPC, or queued in its inbox and PKG Sender is started for you (`.pkg` only)
- The bottom-bar **Send to PKG Sender** button now shows a Wi-Fi signal icon (matching PKG Sender) instead of the arrow

## `.elf` payloads
- `.elf` fallback: PKG Viewer registers a `.elf` handler and icon while PayloadSync is not installed, and double-clicking an `.elf` file shows a small prompt offering the PayloadSync download
- Healthier PayloadSync detection: a leftover or broken PayloadSync install is ignored, and a stale `.elf` handler left behind by an uninstall is reclaimed
- When PayloadSync is properly installed it stays the owner and handles `.elf` files itself

## Updates and icons
- **Check for updates on startup** setting in About (on by default; untick to turn off)
- **Show pre-release updates** tick in About opts into pre-releases — stable releases only by default
- Update-repo override for release-only repositories: `PKGVIEWER_UPDATE_REPO` environment variable or the `update_repo` setting
- `.iso` file icon is now on by default (can still be unticked in Setup or the app's File icons dialog)

## Hardened builds
- PyInstaller builds use `optimize=2` (docstrings and asserts stripped) and ship no loose `.py` sources
- The optional PS4 worker is stored compressed in the bundled `orbis_worker_blob` module and only written to a temporary folder while a PS4 job runs
- The Windows installer removes legacy loose `orbis_full.py` and old loose `tkinterdnd2` `.py`/`.pyc` files on upgrade

## Downloads
- **Windows Setup** — `PKGViewer-Setup-1.20.6.exe` (recommended; fast onedir build, per-user, no admin needed)
- **Windows portable** — `PKGViewer-Portable-1.20.6.zip` (single `PKGViewer.exe`)
- **Linux** — `PKGViewer-1.20.6.deb` (Debian/Ubuntu) and `PKGViewer-linux-1.20.6.tar.gz` (any distro, per-user install)
- **macOS Apple Silicon** — `PKGViewer-macOS-arm64-v1.20.6.zip`
- **macOS Intel** — `PKGViewer-macOS-x86_64-v1.20.6.zip`
- **Checksums** — `SHA256SUMS-1.20.6.txt` (SHA-256 of every file above)
