# PKG Viewer 1.20.6-pre3

Pre-release for testing. Stable remains 1.20.5.

## Look and feel
- Graphite theme polish, dark native window frames and newly polished dialogs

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
- Windows Setup (`PKGViewer-Setup-1.20.6-pre3.exe`) is the main download; the Windows portable zip, Linux `.deb` / `.tar.gz` and the macOS x86_64 (Intel) zip are included
- The macOS arm64 (Apple Silicon) build is not included in this pre-release
