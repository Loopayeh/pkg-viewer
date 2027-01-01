"""Hardening regression tests (stdlib unittest only).

Run from the repo root:
    python -m unittest discover -s tests -v
"""
import ast
import os
from pathlib import Path
import re
import sys
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import orbis_worker_blob  # noqa: E402
import updater  # noqa: E402


def _spec_assignment(name):
    """Literal value of a top-level assignment in PKGViewer.spec."""
    tree = ast.parse((ROOT / "PKGViewer.spec").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == name:
                    return ast.literal_eval(node.value)
    raise AssertionError("assignment %r not found in PKGViewer.spec" % name)


class BuildHardeningTests(unittest.TestCase):
    def test_spec_compiles_with_optimize_2(self):
        text = (ROOT / "PKGViewer.spec").read_text(encoding="utf-8")
        self.assertRegex(text, r"\boptimize\s*=\s*2\b")
        self.assertRegex(text, r"\bstrip\s*=")
        self.assertIn("upx=True", text)
        self.assertNotIn("debug=True", text)

    def test_spec_datas_contain_no_python_source(self):
        datas = _spec_assignment("datas")
        self.assertTrue(datas)
        for entry in datas:
            self.assertEqual(len(entry), 2)
            for part in entry:
                self.assertIsInstance(part, str)
                self.assertFalse(
                    part.lower().endswith(".py"),
                    "loose Python source in spec datas: %r" % (entry,),
                )
        text = (ROOT / "PKGViewer.spec").read_text(encoding="utf-8")
        self.assertNotIn("orbis_full.py", text)
        self.assertIn("orbis_worker_blob", text)
        # collect_all must not copy package .py sources into datas.
        self.assertIn("include_py_files=False", text)

    def test_build_release_bat_flags(self):
        text = (ROOT / "Build-Release.bat").read_text(encoding="utf-8")
        self.assertIn("--optimize 2", text)
        self.assertIn("--hidden-import orbis_worker_blob", text)
        self.assertNotIn("orbis_full.py", text)
        self.assertNotIn("--add-data \"orbis_full.py", text)
        # No .py file is passed to --add-data as a data payload.
        self.assertIsNone(re.search(r"--add-data\s+\"[^\"]*\.py([;\"]|$)", text))
        self.assertNotIn("--debug", text)
        # --collect-all would copy tkinterdnd2's .py files as loose data;
        # --collect-data excludes .py/.pyc by default.
        self.assertNotIn("--collect-all tkinterdnd2", text)
        self.assertIn("--collect-data tkinterdnd2", text)

    def test_macos_workflow_flags(self):
        text = (ROOT / ".github" / "workflows" / "build-macos.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn("--optimize 2", text)
        self.assertIn("--strip", text)
        self.assertIn("--hidden-import orbis_worker_blob", text)
        self.assertNotIn("orbis_full.py", text)
        self.assertNotIn("--add-data \"orbis_full.py", text)
        self.assertIsNone(re.search(r"--add-data\s+\"[^\"]*\.py:", text))
        self.assertNotIn("--collect-all tkinterdnd2", text)

    def test_orbis_worker_blob_matches_source(self):
        source = (ROOT / "orbis_full.py").read_text(encoding="utf-8")
        self.assertEqual(orbis_worker_blob.worker_source(), source)
        # The bundled module must not carry the worker as plain readable source.
        bundled = (ROOT / "orbis_worker_blob.py").read_text(encoding="utf-8")
        self.assertNotIn("def extract_full", bundled)

    def test_installer_removes_old_loose_worker(self):
        text = (ROOT / "installer.iss").read_text(encoding="utf-8")
        self.assertIn("[InstallDelete]", text)
        self.assertIn(r'{app}\orbis_full.py', text)
        self.assertIn(r'{app}\_internal\orbis_full.py', text)

    def test_pkgviewer_uses_bundled_worker_and_repo_override(self):
        text = (ROOT / "pkgviewer.py").read_text(encoding="utf-8")
        self.assertIn("orbis_worker_blob", text)
        self.assertNotIn('os.path.join(_base, "orbis_full.py")', text)
        self.assertIn("resolve_update_repo(UPDATE_REPO", text)
        self.assertIn('"update_repo"', text)


class UpdateRepoTests(unittest.TestCase):
    def test_env_name(self):
        self.assertEqual(updater.UPDATE_REPO_ENV, "PKGVIEWER_UPDATE_REPO")

    def test_normalize_update_repo(self):
        cases = [
            ("owner/repo", "owner/repo"),
            ("  Owner/Repo.git  ", "Owner/Repo"),
            ("https://github.com/owner/repo", "owner/repo"),
            ("https://www.github.com/owner/repo.git", "owner/repo"),
            ("http://github.com/owner/repo/", "owner/repo"),
            ("https://github.com/owner/repo.git/", "owner/repo"),
            ("", ""),
            (None, ""),
            ("owner", ""),
            ("owner/", ""),
            ("/repo", ""),
            ("owner/repo/extra", ""),
            ("https://gitlab.com/owner/repo", ""),
            ("owner/..", ""),
            ("../repo", ""),
            ("own er/repo", ""),
            ("owner/re po", ""),
            ("-owner/repo", ""),
            ("owner/repo\n", "owner/repo"),
        ]
        for raw, want in cases:
            with self.subTest(raw=raw):
                self.assertEqual(updater.normalize_update_repo(raw), want)

    def test_resolve_update_repo_priority_and_fallback(self):
        default = "Loopayeh/pkg-viewer"
        self.assertEqual(
            updater.resolve_update_repo(default, "", environ={}), default
        )
        self.assertEqual(
            updater.resolve_update_repo(default, "setting/repo", environ={}),
            "setting/repo",
        )
        self.assertEqual(
            updater.resolve_update_repo(
                default, "setting/repo",
                environ={"PKGVIEWER_UPDATE_REPO": "env/repo"},
            ),
            "env/repo",
        )
        # Invalid overrides are ignored, falling back to the next valid source.
        self.assertEqual(
            updater.resolve_update_repo(
                default, "setting/repo",
                environ={"PKGVIEWER_UPDATE_REPO": "not a repo"},
            ),
            "setting/repo",
        )
        self.assertEqual(
            updater.resolve_update_repo(
                default, "bad",
                environ={"PKGVIEWER_UPDATE_REPO": "https://gitlab.com/a/b"},
            ),
            default,
        )
        # Default gets normalized too when it is a URL or .git form.
        self.assertEqual(
            updater.resolve_update_repo(
                "https://github.com/Loopayeh/pkg-viewer.git", "", environ={}
            ),
            default,
        )
        urls = {
            "PKGVIEWER_UPDATE_REPO": "https://github.com/Org/public-releases.git"
        }
        self.assertEqual(
            updater.resolve_update_repo(default, "setting/repo", environ=urls),
            "Org/public-releases",
        )

    def test_resolve_reads_process_environment(self):
        default = "Loopayeh/pkg-viewer"
        with mock.patch.dict(
            os.environ, {"PKGVIEWER_UPDATE_REPO": "Org/Release-Only"}, clear=False
        ):
            self.assertEqual(
                updater.resolve_update_repo(default, "setting/repo"),
                "Org/Release-Only",
            )

    def test_fetch_latest_retries_anonymously_after_rejected_token(self):
        seen = []

        class _Resp:
            def __init__(self, payload):
                self._payload = payload

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def read(self):
                return self._payload

        payload = (
            b'{"tag_name":"v9.9.9","name":"v9.9.9","body":"notes",'
            b'"assets":[{"name":"PKGViewer-Setup-9.9.9.exe",'
            b'"browser_download_url":"https://example.invalid/setup.exe",'
            b'"size":123}]}'
        )

        def fake_urlopen(req, timeout=None):
            seen.append(req.get_header("Authorization"))
            if len(seen) == 1:
                raise RuntimeError("HTTP 401: bad credentials")
            return _Resp(payload)

        with mock.patch.dict(os.environ, {}, clear=True), \
                mock.patch.object(updater._ureq, "urlopen",
                                  side_effect=fake_urlopen):
            info = updater.fetch_latest("owner/repo", token="stale-token")

        self.assertEqual(seen, ["Bearer stale-token", None])
        self.assertIsNotNone(info)
        self.assertEqual(info["tag"], "v9.9.9")
        self.assertEqual(info["assets"][0]["name"],
                         "PKGViewer-Setup-9.9.9.exe")
        self.assertEqual(info["assets"][0]["size"], 123)

    def test_fetch_latest_no_token_single_attempt(self):
        calls = []

        def fake_urlopen(req, timeout=None):
            calls.append(req.get_header("Authorization"))
            raise RuntimeError("offline")

        with mock.patch.dict(os.environ, {}, clear=True), \
                mock.patch.object(updater._ureq, "urlopen",
                                  side_effect=fake_urlopen):
            self.assertIsNone(updater.fetch_latest("owner/repo"))
        self.assertEqual(calls, [None])


if __name__ == "__main__":
    unittest.main()
