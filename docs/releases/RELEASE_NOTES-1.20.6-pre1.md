# PKG Viewer 1.20.6-pre1

Pre-release for testing. Stable remains 1.20.5.

## Rename
- New **Replace spaces with _** checkbox in both Rename and Batch rename
- Live preview updates immediately and the choice is saved in settings (off by default)
- Existing underscores are preserved: Content ID (`_00_`) and split suffixes (`_7.pkg`, etc.)
- Clean separator handling: `Title - ID` becomes `Title-ID`, never `Title_-_ID`
- The checkbox also works with custom patterns; CLI gets `--batch-rename ... --replace-spaces`
