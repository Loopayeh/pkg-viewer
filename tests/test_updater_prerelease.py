"""Tests for pre-release-aware update selection (stdlib unittest only).

Run from the repo root:
    python -m unittest discover -s tests -v
"""
import os
from pathlib import Path
import sys
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import updater  # noqa: E402


def _release(tag, prerelease=False, draft=False, assets=()):
    return {
        "tag_name": tag,
        "name": tag,
        "body": "notes for %s" % tag,
        "prerelease": prerelease,
        "draft": draft,
        "assets": list(assets),
    }


class _Resp:
    def __init__(self, payload):
        self._payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self):
        return self._payload


class VersionOrderTests(unittest.TestCase):
    def test_final_release_sorts_after_its_prereleases(self):
        self.assertTrue(updater.is_newer("1.19.4", "1.19.4-pre2"))
        self.assertTrue(updater.is_newer("v1.20.6", "1.20.6-pre1"))
        self.assertFalse(updater.is_newer("1.20.6-pre2", "1.20.6"))
        self.assertTrue(updater.is_newer("1.19.4-pre2", "1.19.4-pre1"))
        self.assertTrue(updater.is_newer("1.19.4-pre10", "1.19.4-pre2"))
        self.assertFalse(updater.is_newer("1.19.4-pre2", "1.19.4-pre2"))

    def test_numeric_parts_compare_numerically(self):
        self.assertTrue(updater.is_newer("v1.11.0", "v1.2.0"))
        self.assertFalse(updater.is_newer("v1.2.0", "v1.11.0"))
        self.assertFalse(updater.is_newer("v1.6.1", "1.6.1"))

    def test_is_prerelease_tag(self):
        self.assertTrue(updater.is_prerelease_tag("v1.20.6-pre2"))
        self.assertTrue(updater.is_prerelease_tag("1.0.0-rc1"))
        self.assertFalse(updater.is_prerelease_tag("v1.20.6"))
        self.assertFalse(updater.is_prerelease_tag(""))
        self.assertFalse(updater.is_prerelease_tag(None))


class SelectReleaseTests(unittest.TestCase):
    def setUp(self):
        self.releases = [
            _release("v1.20.6-pre2", prerelease=True),
            _release("v1.19.0"),
            _release("v1.20.6-pre1", prerelease=True),
            _release("v1.20.0-rc1"),  # tag suffix marks a pre-release too
            _release("v9.9.9", draft=True),
            {"name": "no tag"},
        ]

    def test_stable_only_by_default(self):
        rel = updater.select_release(self.releases)
        self.assertIsNotNone(rel)
        self.assertEqual(rel["tag"], "v1.19.0")
        self.assertNotIn("prerelease", rel)

    def test_include_prereleases_picks_newest_overall(self):
        rel = updater.select_release(self.releases, include_prereleases=True)
        self.assertIsNotNone(rel)
        self.assertEqual(rel["tag"], "v1.20.6-pre2")

    def test_empty_or_invalid_input(self):
        self.assertIsNone(updater.select_release([]))
        self.assertIsNone(updater.select_release(None))
        self.assertIsNone(updater.select_release([{"tag_name": ""}]))


class FetchLatestTests(unittest.TestCase):
    def test_fetch_latest_uses_releases_list_and_prerelease_flag(self):
        payload = (
            b'[{"tag_name":"v1.20.6-pre2","name":"pre2","body":"b",'
            b'"prerelease":true,"assets":[]},'
            b'{"tag_name":"v1.19.0","name":"stable","body":"s",'
            b'"prerelease":false,"assets":[{"name":"PKGViewer-Setup-1.19.0.exe",'
            b'"browser_download_url":"https://example.invalid/setup.exe",'
            b'"size":42}]}]'
        )
        urls = []

        def fake_urlopen(req, timeout=None):
            urls.append(req.full_url)
            return _Resp(payload)

        with mock.patch.dict(os.environ, {}, clear=True), \
                mock.patch.object(updater._ureq, "urlopen",
                                  side_effect=fake_urlopen):
            stable = updater.fetch_latest("owner/repo")
            pre = updater.fetch_latest("owner/repo", include_prereleases=True)

        self.assertEqual(urls, [
            "https://api.github.com/repos/owner/repo/releases?per_page=100",
            "https://api.github.com/repos/owner/repo/releases?per_page=100",
        ])
        self.assertEqual(stable["tag"], "v1.19.0")
        self.assertEqual(stable["assets"][0]["name"],
                         "PKGViewer-Setup-1.19.0.exe")
        self.assertEqual(pre["tag"], "v1.20.6-pre2")

    def test_fetch_latest_accepts_single_release_object(self):
        payload = (
            b'{"tag_name":"v9.9.9","name":"v9.9.9","body":"notes",'
            b'"assets":[{"name":"PKGViewer-Setup-9.9.9.exe",'
            b'"browser_download_url":"https://example.invalid/setup.exe",'
            b'"size":123}]}'
        )

        with mock.patch.dict(os.environ, {}, clear=True), \
                mock.patch.object(updater._ureq, "urlopen",
                                  side_effect=lambda req, timeout=None:
                                  _Resp(payload)):
            info = updater.fetch_latest("owner/repo")
        self.assertIsNotNone(info)
        self.assertEqual(info["tag"], "v9.9.9")
        self.assertEqual(info["assets"][0]["size"], 123)

    def test_check_in_background_forwards_prerelease_flag(self):
        calls = []
        got = []

        class _SyncThread:
            def __init__(self, target=None, daemon=None):
                self._target = target

            def start(self):
                self._target()

        def fake_fetch(repo, include_prereleases=False):
            calls.append((repo, include_prereleases))
            return {"tag": "v9.9.9", "name": "v9.9.9", "body": "",
                    "assets": []}

        with mock.patch.object(updater, "fetch_latest",
                               side_effect=fake_fetch), \
                mock.patch.object(updater._threading, "Thread", _SyncThread):
            updater.check_in_background("owner/repo", got.append,
                                        include_prereleases=True)
        self.assertEqual(calls, [("owner/repo", True)])
        self.assertEqual([r["tag"] for r in got], ["v9.9.9"])


if __name__ == "__main__":
    unittest.main()
