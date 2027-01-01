"""Installer cleanup tests: hardened installs must contain no loose .py files.

Run from the repo root:
    python -m unittest discover -s tests -v
"""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent.parent


class InstallerCleanupTests(unittest.TestCase):
    def _iss(self):
        return (ROOT / "installer.iss").read_text(encoding="utf-8")

    def test_installer_removes_legacy_loose_python_sources(self):
        iss = self._iss()
        self.assertIn(
            r'Type: files; Name: "{app}\_internal\orbis_full.py"', iss)
        # Old PyInstaller collect_all runs copied tkinterdnd2's sources as
        # loose data files; upgrades must remove them.
        self.assertIn(
            r'Type: files; Name: "{app}\_internal\tkinterdnd2\*.py"', iss)
        self.assertIn(
            r'Type: files; Name: "{app}\_internal\tkinterdnd2\*.pyc"', iss)

    def test_installer_files_section_lists_no_python_sources(self):
        for line in self._iss().splitlines():
            s = line.strip()
            if s.startswith("Source:"):
                self.assertNotIn(".py", s.lower(), s)


if __name__ == "__main__":
    unittest.main()
