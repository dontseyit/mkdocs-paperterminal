import unittest

from mkdocs.exceptions import PluginError

from mkdocs_paperterminal.plugin import (
    DEFAULT_ACCENT,
    DEFAULT_PALETTE,
    PaperTerminalPlugin,
    _summary,
)


class SummaryTests(unittest.TestCase):
    def test_reads_first_prose_sentence_after_title(self):
        markdown = "# Page title\n\nSet up the **device** with a [USB cable](usb.md). More detail."
        self.assertEqual(
            _summary(markdown),
            "Set up the device with a USB cable.",
        )

    def test_skips_code_and_tables(self):
        markdown = "# Reference\n\n```sh\nrun this\n```\n\n| key | value |\n\nThe setting stores the device name."
        self.assertEqual(_summary(markdown), "The setting stores the device name.")

    def test_empty_page_has_no_summary(self):
        self.assertEqual(_summary("# Empty\n\n## Details\n"), "")


class ConfigTests(unittest.TestCase):
    def test_default_accent_is_shared_teal(self):
        self.assertEqual(DEFAULT_ACCENT, "#286D7F")

    def test_palette_uses_shared_defaults_and_allows_overrides(self):
        palette = PaperTerminalPlugin._normalize_palette({
            "accent": "#246E82",
            "dark": {"background": "#101820"},
        })
        self.assertEqual(palette["accent"], "#246E82")
        self.assertEqual(palette["dark"]["background"], "#101820")
        self.assertEqual(palette["light"], DEFAULT_PALETTE["light"])
        self.assertEqual(palette["dark"]["text"], DEFAULT_PALETTE["dark"]["text"])

    def test_rejects_malformed_palette_color(self):
        with self.assertRaises(PluginError):
            PaperTerminalPlugin._normalize_palette({"accent": "teal"})

    def test_rejects_unknown_palette_token(self):
        with self.assertRaises(PluginError):
            PaperTerminalPlugin._normalize_palette({"light": {"canvas": "#FFFFFF"}})

    def test_rejects_low_contrast_text(self):
        with self.assertRaises(PluginError):
            PaperTerminalPlugin._normalize_palette({"light": {"text": "#FFFFFF"}})

    def test_rejects_accent_that_fails_action_label_contrast(self):
        with self.assertRaises(PluginError):
            PaperTerminalPlugin._normalize_palette({"accent": "#687C80"})

    def test_rejects_path_traversal_in_homepage_link(self):
        audience = [{
            "name": "Device users",
            "links": [{"page": "../private.md"}],
        }]
        with self.assertRaises(PluginError):
            PaperTerminalPlugin._validate_audiences(audience)

    def test_accepts_two_audience_paths(self):
        audiences = [
            {"name": "Device users", "links": [{"page": "tutorials/start.md"}]},
            {"name": "Contributors", "links": [{"page": "how-to/build.md"}]},
        ]
        PaperTerminalPlugin._validate_audiences(audiences)


if __name__ == "__main__":
    unittest.main()
