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


class _FakeRegistry:
    """Tiny in-memory HKCU registry for self-heal tests."""

    def __init__(self, initial=None):
        self.store = dict(initial or {})

    def get(self, path, name=""):
        return self.store.get((path, name), "")

    def set(self, path, name, value):
        self.store[(path, name)] = str(value)

    def exists(self, path, name=""):
        return (path, name) in self.store

    def ensure(self, path, name, value):
        if self.exists(path, name) and self.get(path, name) == str(value):
            return False
        self.set(path, name, value)
        return True


class PayloadSyncDetectionTests(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.td = self._td.name
        self.addCleanup(self._td.cleanup)

    def _make_file(self, rel, data=b"MZ"):
        p = os.path.join(self.td, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(data)
        return p

    def _detect(self, entries=None, hints=None, which=None):
        with mock.patch.object(pkgviewer.sys, "platform", "win32"), \
                mock.patch.dict(os.environ, {"LOCALAPPDATA": self.td}), \
                mock.patch.object(pkgviewer, "_uninstall_entries",
                                  return_value=list(entries or [])), \
                mock.patch.object(pkgviewer, "_reg_hint_exe_candidates",
                                  return_value=list(hints or [])), \
                mock.patch("shutil.which", return_value=which):
            return pkgviewer._payloadsync_find_exe()

    def test_leftover_exe_only_is_not_detected(self):
        # An uninstalled PayloadSync left PayloadSync.exe + a partial _internal
        # in the default Programs folder with no uninstall registration.
        exe = self._make_file(os.path.join(
            "Programs", "PayloadSync", "PayloadSync.exe"))
        internal = os.path.join(os.path.dirname(exe), "_internal")
        os.makedirs(internal, exist_ok=True)
        with open(os.path.join(internal, "webbundle.bin"), "wb") as f:
            f.write(b"partial")
        self.assertIsNone(self._detect())
        # Even if the leftover ends up on PATH it is not a portable install.
        self.assertIsNone(self._detect(which=exe))

    def test_complete_folder_build_is_detected(self):
        exe = self._make_file(os.path.join(
            "Programs", "PayloadSync", "PayloadSync.exe"))
        internal = os.path.join(os.path.dirname(exe), "_internal")
        os.makedirs(internal, exist_ok=True)
        for name in ("webbundle.bin", "senderbundle.bin"):
            with open(os.path.join(internal, name), "wb") as f:
                f.write(b"PSWB1")
        self.assertEqual(
            os.path.normcase(self._detect()), os.path.normcase(exe))

    def test_registered_install_location_is_detected(self):
        exe = self._make_file(os.path.join(
            "Custom Install", "PayloadSync", "PayloadSync.exe"))
        entries = [{
            "key": "PayloadSync_is1",
            "display_name": "PayloadSync",
            "install_location": os.path.dirname(exe),
            "display_icon": "",
        }]
        self.assertEqual(
            os.path.normcase(self._detect(entries=entries)),
            os.path.normcase(exe))

    def test_registered_fixed_key_display_icon_is_detected(self):
        exe = self._make_file(os.path.join(
            "Another Place", "PayloadSync.exe"))
        entries = [{
            "key": pkgviewer._PAYLOADSYNC_UNINSTALL_KEY,
            "display_name": "Some Other Name",
            "install_location": "",
            "display_icon": exe + ",0",
        }]
        self.assertEqual(
            os.path.normcase(self._detect(entries=entries)),
            os.path.normcase(exe))

    def test_registered_default_dir_is_detected(self):
        exe = self._make_file(os.path.join(
            "Programs", "PayloadSync", "PayloadSync.exe"))
        entries = [{
            "key": pkgviewer._PAYLOADSYNC_UNINSTALL_KEY,
            "display_name": "PayloadSync",
            "install_location": "",
            "display_icon": "",
        }]
        self.assertEqual(
            os.path.normcase(self._detect(entries=entries)),
            os.path.normcase(exe))

    def test_portable_exe_on_path_is_detected(self):
        exe = self._make_file(os.path.join("Portable", "PayloadSync.exe"))
        self.assertEqual(
            os.path.normcase(self._detect(which=exe)),
            os.path.normcase(exe))


class ElfSelfHealTests(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.td = self._td.name
        self.addCleanup(self._td.cleanup)
        self.exe = os.path.join(self.td, "PKGViewer.exe")
        with open(self.exe, "wb") as f:
            f.write(b"MZ")
        self.icon_dir = os.path.join(self.td, "icons")
        os.makedirs(self.icon_dir, exist_ok=True)
        self.icon = os.path.join(self.icon_dir, "elf.ico")
        with open(self.icon, "wb") as f:
            f.write(b"ico")

    def _run_self_heal(self, reg, ps_exe=None):
        refresh = mock.Mock()
        with mock.patch.object(pkgviewer.sys, "platform", "win32"), \
                mock.patch.object(pkgviewer.sys, "frozen", True,
                                  create=True), \
                mock.patch.object(pkgviewer.sys, "executable", self.exe), \
                mock.patch.object(pkgviewer, "_file_icon_dir",
                                  return_value=self.icon_dir), \
                mock.patch.object(pkgviewer, "_payloadsync_find_exe",
                                  return_value=ps_exe), \
                mock.patch.object(pkgviewer, "_reg_get_value",
                                  side_effect=reg.get), \
                mock.patch.object(pkgviewer, "_reg_set_value",
                                  side_effect=reg.set), \
                mock.patch.object(pkgviewer, "_reg_value_exists",
                                  side_effect=reg.exists), \
                mock.patch.object(pkgviewer, "_reg_ensure_value",
                                  side_effect=reg.ensure), \
                mock.patch.object(pkgviewer, "_refresh_explorer_icons",
                                  refresh):
            changed = pkgviewer._elf_self_heal()
        return changed, refresh

    def test_claims_stale_payloadsync_progid_when_not_installed(self):
        ps_icon = os.path.join(self.td, "Loopayeh", "PayloadSync", "icons",
                               "elf.ico")
        reg = _FakeRegistry({
            (r"Software\Classes\.elf", ""): pkgviewer._PAYLOADSYNC_PROGID,
            (r"Software\Classes\.elf\DefaultIcon", ""): ps_icon + ",0",
        })
        changed, refresh = self._run_self_heal(reg, ps_exe=None)
        self.assertTrue(changed)
        self.assertEqual(reg.get(r"Software\Classes\.elf", ""),
                         pkgviewer._ELF_PROGID)
        self.assertEqual(reg.get(r"Software\Classes\.elf\DefaultIcon", ""),
                         self.icon + ",0")
        self.assertTrue(reg.exists(
            r"Software\Classes\.elf\OpenWithProgids", pkgviewer._ELF_PROGID))
        cmd = reg.get(
            r"Software\Classes\Loopayeh.PKGViewer.elf\shell\open\command", "")
        self.assertEqual(cmd, '"%s" --elf-prompt "%%1"' % self.exe)
        refresh.assert_called()

    def test_claims_stale_payloadsync_icon_without_handler(self):
        ps_icon = os.path.join(self.td, "Loopayeh", "PayloadSync", "icons",
                               "elf.ico")
        reg = _FakeRegistry({
            (r"Software\Classes\.elf\DefaultIcon", ""): ps_icon + ",0",
        })
        changed, _refresh = self._run_self_heal(reg, ps_exe=None)
        self.assertTrue(changed)
        self.assertEqual(reg.get(r"Software\Classes\.elf", ""),
                         pkgviewer._ELF_PROGID)
        self.assertEqual(reg.get(r"Software\Classes\.elf\DefaultIcon", ""),
                         self.icon + ",0")

    def test_foreign_handler_is_left_alone_when_not_installed(self):
        reg = _FakeRegistry({
            (r"Software\Classes\.elf", ""): "Other.App.elf",
            (r"Software\Classes\.elf\DefaultIcon", ""): r"C:\other\icon.ico,0",
        })
        _changed, _refresh = self._run_self_heal(reg, ps_exe=None)
        self.assertEqual(reg.get(r"Software\Classes\.elf", ""),
                         "Other.App.elf")
        self.assertEqual(reg.get(r"Software\Classes\.elf\DefaultIcon", ""),
                         r"C:\other\icon.ico,0")
        self.assertFalse(reg.exists(
            r"Software\Classes\.elf\OpenWithProgids", pkgviewer._ELF_PROGID))

    def test_healthy_payloadsync_gets_our_fallback_handed_back(self):
        ps_exe = os.path.join(self.td, "PayloadSync.exe")
        reg = _FakeRegistry({
            (r"Software\Classes\.elf", ""): pkgviewer._ELF_PROGID,
            (r"Software\Classes\.elf\DefaultIcon", ""): self.icon + ",0",
            (r"Software\Classes\Loopayeh.PayloadSync.elf\shell\open\command",
             ""): '"%s" "%%1"' % ps_exe,
        })
        changed, _refresh = self._run_self_heal(reg, ps_exe=ps_exe)
        self.assertTrue(changed)
        self.assertEqual(reg.get(r"Software\Classes\.elf", ""),
                         pkgviewer._PAYLOADSYNC_PROGID)

    def test_healthy_payloadsync_does_not_take_over_foreign_handler(self):
        ps_exe = os.path.join(self.td, "PayloadSync.exe")
        reg = _FakeRegistry({
            (r"Software\Classes\.elf", ""): "Other.App.elf",
            (r"Software\Classes\.elf\DefaultIcon", ""): r"C:\other\icon.ico,0",
            (r"Software\Classes\Loopayeh.PayloadSync.elf\shell\open\command",
             ""): '"%s" "%%1"' % ps_exe,
        })
        self._run_self_heal(reg, ps_exe=ps_exe)
        self.assertEqual(reg.get(r"Software\Classes\.elf", ""),
                         "Other.App.elf")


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
