# PKG Viewer — PS2 / PS3 / PS4 / PS5 / Switch / Wii U / Xbox 360

![screenshot](screenshot.png)
![trophies](screenshot-trophies.png)

**PKG Viewer** shows what's inside a PlayStation or Switch game file without extracting it: cover art, title, Title ID, region, version, and required firmware. Retail (original) PKGs fully supported — including split multi-part sets.

Works with `.pkg` packages, PS2/PS3 `.iso` disc images, `.exfat` / `.ffpfsc` / `.ffpkg` images, Switch `.nsp` / `.xci` files, Xbox 360 (GOD/STFS/ISO/XEX), Wii U NUS folders, and game folders.

## Download

Get `PKGViewer-Setup-X.Y.Z.exe` (Windows) or `PKGViewer-macOS-arm64-X.Y.Z.zip` (Apple Silicon) / `PKGViewer-macOS-x86_64-X.Y.Z.zip` (Intel) from [Releases](../../releases) — no Python needed, no admin needed.

## Windows security warning

The builds are unsigned, so Windows may warn you before running them. This is about the missing publisher signature, not about the file being unsafe.

- **Windows protected your PC** (SmartScreen, "Unknown publisher") — click **More info → Run anyway**.
- **Smart App Control blocked an app** (Windows 11 with Smart App Control **On**) — this one has no "Run anyway" button and cannot be bypassed by unblocking the file or adding a Defender exclusion. Run [from source](docs/troubleshooting.md#option-1--run-from-source-fastest-keeps-sac-on) instead, or turn Smart App Control off.

Full walkthrough and what does *not* work: [docs/troubleshooting.md](docs/troubleshooting.md).

## Why the installer

![file icons](screenshot-icons.png)

Grab `PKGViewer-Setup-X.Y.Z.exe` from [Releases](../../releases) — no admin needed:
- every format gets its own icon (`.pkg` / `.exfat` / `.ffpfsc` / `.ffpkg` / `.nsp` / `.xci`) and opens on double-click — no Open With setup
- `.iso` icon for PS2/PS3 disc images (on by default; untick it in Setup or in the app's File icons dialog) — ISO files still mount on double-click
- `.elf` fallback: PKG Viewer registers a `.elf` handler and icon only while PayloadSync is not installed (double-clicking shows a small PayloadSync download prompt); when PayloadSync is installed or takes over, it stays in charge of `.elf` files
- shows up in `Settings → Default apps`, so all six package formats go Always in one place
- updates itself in place, no reinstall hassle
- uninstall wipes everything clean (files, icons, registry)

## Features

- Cover art preview (icon0.png, pic0.png, …) with Save / Copy to clipboard — online covers (PlayStation Store, ps2-covers, GameTDB, XboxUnity, Nintendo IDBE), cached offline
- Copy card: the open file as one PNG — cover, title, Content ID, badges and key specs — straight to the clipboard, ready to paste in a chat or post
- Two card formats: a wide spec card and a square **1080x1080** share card; **Glass / Solid** style is remembered, and the `▾` menu saves either one as PNG
- Latest patch version per game (PS5/PS4) with PKG-vs-latest compare
- Files tab: folder tree built from entry paths (PS3 discs/folders, ISOs), sized per folder — single-file Extract with rename, trophy00.trp contents
- Trophies tab: decrypted trophy list (name, grade, hidden) with icons, banner art, Save icons export — no PSN API and no login, the NPWR ID is recovered from the file itself ([how it works](docs/trophies.md))
- OFC (Official) / FPKG (Fake) detection + badges for PS4 and PS5 (incl. split parts)
- Details tab: curated param.sfo / param.json, Show all for the full dump
- Drag & drop: PKG files, exFAT / ffpfsc / ffpkg images, Switch NSP / XCI files, and game folders onto the window
- Rename: clean uniform names from PKG info (`Title - TID - vVersion - Region`, e.g. `Elden Ring - PPSA04863 - v1.06 - EU`) — single file via the Rename button (preview + header Undo), or many at once via the Batch button / dropping them all (batch dialog with preview + All/None + revert log); folders are scanned for game files; split multi-part sets stay together; Revert restores original names from any revert log
- AMPR / LZ4 asset containers (LIZARD dumps): listed with size in the spec card + Files tab
- Copy/paste works in every text field, on any keyboard layout
- Self-updating: check on startup (can be turned off in About), header button lights up on new release and a dialog offers the new version; **Show pre-release updates** in About opts into pre-releases — stable releases only by default
- Send to PKG Sender: hand the open `.pkg` to PKG Sender — delivered to a running instance over its local IPC, or queued in its inbox and PKG Sender is started for you
- PS5 `.elf` payloads: dropping or double-clicking one opens PayloadSync when installed; otherwise a small dialog offers the PayloadSync download
- Rename patterns in both dialogs: `{title} {tid} {cid} {version} {region} {type} {orig}` presets (Title ID only, Content ID, append `[Title ID]` to the original name) or a custom pattern with live preview — the last preset, pattern and Title/Title ID/Version/Region ticks are remembered
- CLI mode: `pkgviewer.py --info file.pkg` (also `.nsp` / `.xci`) — batch: `pkgviewer.py --batch-rename folder [--recursive] [--apply] [--name-pattern "{orig} [{tid}]"]` (dry run without `--apply`) — revert: `pkgviewer.py --revert batch_rename_*.log [--apply]`

## Usage

Drag & drop a `.pkg` / `.exfat` / `.ffpfsc` / `.ffpkg` / `.nsp` / `.xci` file or a game folder onto the exe or the open window, or use Open. To run from source (needs Python 3 + Pillow + tkinterdnd2 + mkpfs + pytsk3 + cryptography):

```bat
PKGViewer.bat
```

## Supported formats

- **PS2 disc images** (`.iso`) — SYSTEM.CNF serial/version/VMODE, file listing
- **PS3 packages** (`.pkg`) — retail + debug NPDRM, decrypted listing
- **PS3 game folders** — NPDRM and PS3_GAME layouts
- **PS4 / PS5 packages** (`.pkg`) — game, DLC, update, retail + split parts
- **PS5 disk images** (`.exfat`) — game dumps
- **PS5 compressed images** (`.ffpfsc`) — game dumps
- **PS5 UFS2 images** (`.ffpkg`) — game dumps (needs pytsk3 from source)
- **PS5 app folders** — extracted game folder (incl. LIZARD AMPR/LZ4 dumps)
- **Switch packages** (`.nsp`) — game, update, DLC; official title + icon from Control NCA with `prod.keys` (put it next to the exe or in `%APPDATA%\PKGViewer\`), raw file listing without keys; per-NCA type/key info, readable firmware requirement
- **Switch gamecard images** (`.xci`) — partition + file listing, cartridge info, title/icon from the secure partition
- **Wii U NUS folders** — TMD title/version/contents, official Nintendo icons
- **Xbox 360 GOD folders + STFS packages** — title/Media/Title ID, data parts, embedded thumbnail, online XboxUnity covers
- **Xbox 360 ISO / extracted folders / XEX** — XDVDFS listing, version/disc from XEX, TU check

## Build from source

```bat
pip install pyinstaller pillow cryptography mkpfs tkinterdnd2 pytsk3
python -m PyInstaller --noconfirm --clean --onefile --windowed --optimize 2 --name PKGViewer --icon assets\logo.ico --add-data "assets;assets" --add-data "assets_about.png;." --hidden-import orbis_worker_blob --collect-submodules PIL --collect-data tkinterdnd2 --collect-submodules tkinterdnd2 --collect-all pytsk3 pkgviewer.py
```

Installer (onedir) layout: `python -m PyInstaller --noconfirm --clean PKGViewer.spec`.

## Semi-closed source / closed-source release

The source repository can stay private while users still get builds and self-updates: keep the source in the development repository and publish binaries from a separate **public release-only repository** (Releases page with the Setup exe, portable exe, macOS zips, checksums and notes — no source).

The self-update check reads GitHub releases from `Loopayeh/pkg-viewer` by default. To point shipped builds at a public release-only repository, use either override (environment wins over the setting; invalid values are ignored and fall back to the default):

- Environment variable `PKGVIEWER_UPDATE_REPO` — e.g. `owner/pkg-viewer-releases`
- Setting `update_repo` in `settings.json` — `%APPDATA%\PKGViewer\settings.json` on Windows, `~/.config/pkgviewer/settings.json` on Linux/macOS

Both accept `owner/repo`, `owner/repo.git` or a full `https://github.com/owner/repo` URL. The release check also honors an optional `PKGVIEWER_GH_TOKEN` / `GITHUB_TOKEN` for reading a private repo's releases, and retries anonymously if that token is rejected so a public release repo works without tokens. The update check reads the repository's release list so it can pick the newest stable release; setting `update_prerelease` to `true` in `settings.json` (the **Show pre-release updates** tick in About) includes pre-releases too.

What hardened builds do (Windows/macOS PyInstaller builds):

- Python is compiled with `optimize=2` into the bundled PYZ bytecode archive: no `.py` source files are shipped as data, and docstrings plus `assert` statements are stripped.
- The optional PS4 extract/build worker (`orbis_full.py`) is not shipped as a loose readable data file; its source is stored compressed in the bundled `orbis_worker_blob` module (inside the PYZ) and written to a temporary folder only while a PS4 job runs, then deleted.
- Symbol tables are stripped where PyInstaller supports it (macOS/Linux; not Windows), UPX stays enabled when available, and no debug info is included.
- The Windows installer removes old loose `orbis_full.py` leftovers on upgrade (`[InstallDelete]` in `installer.iss`).

Honest limits — this is source-hiding, not DRM:

- Python bytecode in the PYZ can still be extracted and decompiled or disassembled by a determined user; names, constants, URLs and logic remain recoverable. Do not put secrets or keys in the client (the app has none).
- Bundled assets, screenshots, release notes and the compressed worker blob are recoverable by anyone who inspects the executable; the worker is briefly materialized as readable source in a temp folder during a PS4 job (that optional feature needs an external Python with pythonnet and `LibOrbisPkg.dll`).
- The Linux `.deb` / tarball helper scripts ([linux/](linux/)) intentionally install plain `pkgviewer.py` / `updater.py` for system Python and are not obfuscated; use the PyInstaller builds when source hiding matters.

## Support

<a href="https://coffeebede.com/loopayeh" target="_blank" rel="noopener"><img src="https://coffeebede.com/banner.svg?u=loopayeh" width="468" height="100" alt="برام یه قهوه بخر" /></a>

[☕ برام یه قهوه بخر — coffeebede.com/loopayeh](https://coffeebede.com/loopayeh)
*(🇮🇷 برای ایران — حمایت تومانی)*

If this tool was useful, you can also support me internationally with USDT (BEP-20 / BNB Smart Chain):

`0x839a30D52Ef7D2b53e818b9931efd7FE6F472e50`

[Pay via Trust Wallet](https://link.trustwallet.com/send?coin=20000714&address=0x839a30D52Ef7D2b53e818b9931efd7FE6F472e50&token_id=0x55d398326f99059fF775485246999027B3197955)

## Credits

- PS4 extract/build engine: `LibOrbisPkg` by maxton (via PkgEditor). Optional `orbis-pub-gen`/`orbis-pub-chk` (Sony/OpenOrbis SDK tools, user-supplied).
- PS5 files are view-only (no extract/build, no outside tools).
- `.ffpfsc` / inner-exFAT reading via `mkpfs` library by PSBrew (RenanGBarreto + contributors incl. rdmrocha, drakmor) — GPLv3, bundled.
- `.ffpkg` (UFS) reading via `pytsk3` (Sleuth Kit bindings).
- Switch NCA/NACP parsing follows `hactool` (SciresM) layout; decrypt needs user-supplied `prod.keys` (dump it yourself with Lockpick_RCM) — no keys bundled.
- Patch-version lookup: prosperopatches.com / orbispatches.com.
- PKG Viewer itself (parsing, UI, rename, trophies, Switch support) is original code — no vendored third-party code bundled.

## License

MIT — see [LICENSE](LICENSE).

## Contact

Telegram: [@loopayeh](https://t.me/loopayeh)
