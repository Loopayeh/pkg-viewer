# PKG Viewer 1.20.4-pre1

Pre-release for testing. Stable remains 1.20.3.

## Fixes
- Linux installer no longer shadows the system icon theme (KDE/GTK icons stay visible)
- Icon preview no longer clips 20 px on every side
- Game title and format badge stay visible together on the cover card
- Clear message when Pillow's Tk module is missing on Linux
- Online cover lookup and a visible loading state

## UI
- Neutral dark theme with sharp edges
- Larger, full-height cover card
- Smoother title area and clearer loading / unavailable states

## Performance
- Windows Setup now installs an onedir build: warm file opens measured ~0.6-1.0 s (was ~1.7-2.0 s). The portable single-exe stays available, but self-extracts on each launch.
