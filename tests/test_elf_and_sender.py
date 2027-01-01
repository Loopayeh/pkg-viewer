"""Tests for the .elf fallback handler and PKG Sender handoff helpers.

Run from the repo root:
    python -m unittest discover -s tests -v
"""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pkgviewer  # noqa: E402


class ElfPathTests(unittest.TestCase):
    def test_is_elf_path(self):
        with tempfile.TemporaryDirectory() as td:
            f = os.path.join(td, "payload.elf")
            open(f, "wb").close()
            upper = os.path.join(td, "PAYLOAD.ELF")
            open(upper, "wb").close()
            pkg = os.path.join(td, "game.pkg")
            open(pkg, "wb").close()
            d = os.path.join(td, "folder.elf")
            os.mkdir(d)
            self.assertTrue(pkgviewer._is_elf_path(f))
            self.assertTrue(pkgviewer._is_elf_path(upper))
            self.assertFalse(pkgviewer._is_elf_path(pkg))
            self.assertFalse(pkgviewer._is_elf_path(d))
            self.assertFalse(pkgviewer._is_elf_path(""))
            self.assertFalse(pkgviewer._is_elf_path(None))

    def test_icon_values_are_told_apart(self):
        with mock.patch.object(pkgviewer, "_payloadsync_icon_path",
                               return_value="/opt/payloadsync/icons/elf.ico"):
            ps = '"/opt/payloadsync/icons/elf.ico",0'
            ours = '"/opt/pkgviewer/icons/elf.ico",0'
            old = '"/opt/PKG Viewer/icons/elf.ico",0'
            foreign = '"/opt/other/icon.ico",0'
            self.assertTrue(pkgviewer._is_payloadsync_icon_value(ps))
            self.assertFalse(pkgviewer._is_payloadsync_icon_value(ours))
            self.assertTrue(pkgviewer._is_pkgviewer_elf_icon_value(
                ours, "/opt/pkgviewer/icons/elf.ico"))
            self.assertTrue(pkgviewer._is_pkgviewer_elf_icon_value(old))
            self.assertFalse(pkgviewer._is_pkgviewer_elf_icon_value(ps))
            self.assertFalse(pkgviewer._is_pkgviewer_elf_icon_value(foreign))
            self.assertFalse(pkgviewer._is_pkgviewer_elf_icon_value(""))


class PkgSenderHandoffTests(unittest.TestCase):
    def test_reply_error_message(self):
        self.assertEqual(
            pkgviewer._pkg_sender_reply_error(
                {"ok": False, "items": [{"ok": False, "error": "already queued"}]}),
            "already queued")
        self.assertEqual(
            pkgviewer._pkg_sender_reply_error({"ok": False, "error": "busy"}),
            "busy")
        self.assertEqual(pkgviewer._pkg_sender_reply_error(None),
                         "request rejected")

    def test_send_rejects_missing_and_non_pkg(self):
        self.assertEqual(pkgviewer._send_to_pkg_sender("")[0], "invalid")
        with tempfile.TemporaryDirectory() as td:
            nope = os.path.join(td, "nope.pkg")
            self.assertEqual(pkgviewer._send_to_pkg_sender(nope)[0], "invalid")
            iso = os.path.join(td, "game.iso")
            open(iso, "wb").close()
            st, msg = pkgviewer._send_to_pkg_sender(iso)
            self.assertEqual(st, "invalid")
            self.assertIn(".pkg", msg)

    def test_write_pending_creates_atomic_inbox_job(self):
        with tempfile.TemporaryDirectory() as td:
            src = os.path.join(td, "game.pkg")
            open(src, "wb").close()
            hd = os.path.join(td, "handoff")
            job = pkgviewer._pkg_sender_write_pending(src, hd)
            self.assertIsNotNone(job)
            inbox = os.path.join(hd, "inbox")
            names = os.listdir(inbox)
            self.assertEqual(len(names), 1)
            self.assertTrue(names[0].endswith(".json"))
            self.assertFalse(names[0].endswith(".tmp"))
            import json
            with open(job, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.assertEqual(data["action"], "enqueue")
            self.assertEqual(data["source"], "pkg-viewer")
            self.assertEqual(data["path"], os.path.abspath(src))
            self.assertEqual(data["v"], 1)


class InstallerElfRegistrationTests(unittest.TestCase):
    def test_elf_icon_and_fallback_handler_are_shipped(self):
        icon = ROOT / "assets" / "icons" / "elf.ico"
        self.assertTrue(icon.is_file())
        self.assertGreater(icon.stat().st_size, 0)
        iss = (ROOT / "installer.iss").read_text(encoding="utf-8")
        self.assertIn(r"assets\icons\elf.ico", iss)
        self.assertIn('Name: "icon_elf"', iss)
        self.assertIn("Loopayeh.PKGViewer.elf", iss)
        self.assertIn("--elf-prompt", iss)
        self.assertIn("PayloadSyncOwnsElf", iss)
        self.assertIn("ApplyElfIntegration", iss)
        self.assertIn("RemoveElfIntegration", iss)
        # Capabilities must not claim .elf (PayloadSync owns it when present).
        self.assertNotIn('ValueName: ".elf"', iss)


if __name__ == "__main__":
    unittest.main()
