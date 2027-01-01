"""Bottom bar: Wi-Fi signal icon on the "Send to PKG Sender" button.

Run from the repo root:
    python -m unittest discover -s tests -v
"""
from pathlib import Path
import sys
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pkgviewer  # noqa: E402

WIFI_ASPECT = getattr(pkgviewer, "_WIFI_GLYPH_ASPECT", 1.294)


class BottomSendButtonSourceTests(unittest.TestCase):
    def setUp(self):
        self.src = (ROOT / "pkgviewer.py").read_text(encoding="utf-8")

    def test_send_button_uses_wifi_lead_icon_without_arrow(self):
        # Plain label text, lead_icon="wifi"; no unicode arrow prefix left.
        self.assertIn('sendbtn = mkbtn(bottombar, text="Send to PKG Sender",',
                      self.src)
        self.assertIn('lead_icon="wifi"', self.src)
        self.assertNotIn("\\u2192", self.src)
        idx = self.src.index("sendbtn = mkbtn(bottombar")
        block = self.src[idx:idx + 260]
        self.assertIn('text="Send to PKG Sender"', block)
        self.assertIn('lead_icon="wifi"', block)
        self.assertNotIn("\u2192", block)
        # Still starts disabled until a package is loaded.
        after = self.src[idx:idx + 600]
        self.assertIn('sendbtn.config(state="disabled")', after)

    def test_other_bottom_bar_buttons_untouched(self):
        self.assertIn('text="Check updates", style="Ghost.TButton"', self.src)
        self.assertIn('text="\\u2139  About"', self.src)
        self.assertIn('text="\\u2699  File icons..."', self.src)


class WifiGlyphTests(unittest.TestCase):
    @unittest.skipUnless(pkgviewer._PIL_OK, "Pillow not installed")
    def test_glyph_is_non_empty_and_anti_aliased(self):
        img = pkgviewer._wifi_glyph_image(16, 12, "#e4e4e7")
        self.assertIsNotNone(img)
        self.assertEqual(img.size, (16, 12))
        self.assertEqual(img.mode, "RGBA")
        bbox = img.getbbox()
        self.assertIsNotNone(bbox)
        # The glyph fills most of the 16x12 box without spilling over.
        self.assertGreaterEqual(bbox[2] - bbox[0], 10)
        self.assertGreaterEqual(bbox[3] - bbox[1], 10)
        alpha = list(img.getchannel("A").tobytes())
        partial = sum(1 for a in alpha if 0 < a < 255)
        solid = sum(1 for a in alpha if a == 255)
        self.assertGreater(solid, 0)
        # LANCZOS downsample leaves soft (anti-aliased) edge pixels.
        self.assertGreater(partial, 0)
        # Every visible pixel carries the requested colour.
        rgb = set()
        a_data = img.getchannel("A").tobytes()
        px = img.tobytes()
        for i, a in enumerate(a_data):
            if a:
                rgb.add(px[i * 4:i * 4 + 3])
        self.assertEqual(rgb, {bytes((0xe4, 0xe4, 0xe7))})

    @unittest.skipUnless(pkgviewer._PIL_OK, "Pillow not installed")
    def test_glyph_colour_differs_for_normal_and_disabled(self):
        normal = pkgviewer._wifi_glyph_image(16, 12, "#e4e4e7")
        disabled = pkgviewer._wifi_glyph_image(16, 12, "#5f5f68")
        self.assertNotEqual(normal.tobytes(), disabled.tobytes())
        # Same shape (alpha mask), different colour.
        self.assertEqual(normal.getchannel("A").tobytes(),
                         disabled.getchannel("A").tobytes())
        # Same glyph geometry as the button faces use.
        self.assertAlmostEqual(WIFI_ASPECT, 1.294, places=2)

    @unittest.skipUnless(pkgviewer._PIL_OK, "Pillow not installed")
    def test_face_embeds_icon_in_every_state_with_state_colour(self):
        box = (12, 7, 16, 12)
        plain = pkgviewer._rbtn_face_image(147, 27, 10, "#2b2b2f", "#414147")
        normal = pkgviewer._rbtn_face_image(
            147, 27, 10, "#2b2b2f", "#414147", lead_icon="wifi",
            icon_color="#e4e4e7", icon_box=box)
        disabled = pkgviewer._rbtn_face_image(
            147, 27, 10, "#212124", "#2a2a2e", lead_icon="wifi",
            icon_color="#5f5f68", icon_box=box)
        self.assertEqual(normal.size, plain.size)
        # Icon area changed in the lead-icon faces...
        region = (box[0], box[1], box[0] + box[2], box[1] + box[3])
        self.assertNotEqual(normal.crop(region).tobytes(),
                            plain.crop(region).tobytes())
        self.assertNotEqual(disabled.crop(region).tobytes(),
                            plain.crop(region).tobytes())
        # ...the rest of the face is unchanged...
        self.assertEqual(normal.crop((60, 0, 147, 27)).tobytes(),
                         plain.crop((60, 0, 147, 27)).tobytes())
        # ...and the icon is brighter when enabled than when disabled.
        def peak(im):
            return max(im.crop(region).convert("L").tobytes())
        self.assertGreater(peak(normal), peak(disabled))
        self.assertGreater(peak(normal), 180)
        self.assertLess(peak(disabled), 140)


def _tk_root_or_none():
    if not pkgviewer._TK_OK:
        return None
    try:
        root = pkgviewer._tk.Tk()
        root.withdraw()
        return root
    except Exception:
        return None


class RoundedButtonLeadIconTests(unittest.TestCase):
    def setUp(self):
        self.root = _tk_root_or_none()
        if self.root is None:
            self.skipTest("no display / tkinter available")
        self.addCleanup(self._destroy)

    def _destroy(self):
        try:
            self.root.destroy()
        except Exception:
            pass

    @unittest.skipUnless(pkgviewer._PIL_OK, "Pillow not installed")
    def test_button_accepts_lead_icon_and_keeps_clean_label(self):
        btn = pkgviewer.mkbtn(self.root, text="Send to PKG Sender",
                              lead_icon="wifi", style="Ghost.TButton",
                              font=("Segoe UI", 8),
                              command=lambda: None)
        self.root.update_idletasks()
        self.assertIsInstance(btn, pkgviewer.RoundedButton)
        self.assertEqual(btn.cget("text"), "Send to PKG Sender")
        self.assertEqual(btn["lead_icon"], "wifi")
        # The Tk-visible string is padded so the icon shares the centred
        # text block; the real label stays clean.
        shown = btn._disp_var.get()
        self.assertTrue(shown.endswith("Send to PKG Sender"))
        self.assertTrue(shown.startswith(" "))
        self.assertGreater(len(shown), len("Send to PKG Sender"))
        # All four state faces exist and differ (disabled uses a dim icon).
        self.assertEqual(set(btn._pil), {"normal", "hover", "pressed",
                                         "disabled"})
        self.assertNotEqual(btn._pil["normal"].tobytes(),
                            btn._pil["disabled"].tobytes())
        # Size follows the labelled content plus the icon.
        plain = pkgviewer.mkbtn(self.root, text="Send to PKG Sender",
                                style="Ghost.TButton", font=("Segoe UI", 8),
                                command=lambda: None)
        self.root.update_idletasks()
        self.assertGreater(btn.winfo_reqwidth(), plain.winfo_reqwidth())

    @unittest.skipUnless(pkgviewer._PIL_OK, "Pillow not installed")
    def test_state_toggle_refreshes_face_and_icon_colour(self):
        btn = pkgviewer.mkbtn(self.root, text="Send to PKG Sender",
                              lead_icon="wifi", style="Ghost.TButton",
                              font=("Segoe UI", 8), command=lambda: None)
        btn.config(state="disabled")
        self.assertEqual(btn._current_face(), "disabled")
        btn.config(state="normal")
        self.assertEqual(btn._current_face(), "normal")
        btn.config(text="Send to PKG Sender")
        self.assertEqual(btn.cget("text"), "Send to PKG Sender")
        self.assertIn("Send to PKG Sender", btn._disp_var.get())

    def test_ttk_fallback_still_reads_clean_label(self):
        with mock.patch.object(pkgviewer, "_PIL_OK", False):
            btn = pkgviewer.mkbtn(self.root, text="Send to PKG Sender",
                                  lead_icon="wifi", style="Ghost.TButton",
                                  command=lambda: None)
        self.assertNotIsInstance(btn, pkgviewer.RoundedButton)
        self.assertEqual(str(btn.cget("text")), "Send to PKG Sender")


if __name__ == "__main__":
    unittest.main()
