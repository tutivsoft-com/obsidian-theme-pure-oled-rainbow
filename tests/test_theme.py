import colorsys
import json
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree

import cssselect2
import tinycss2


ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = ROOT / "next-release"
STYLESHEET = (SOURCE_ROOT / "theme.css").read_text(encoding="utf-8")
RULES = tinycss2.parse_stylesheet(STYLESHEET, skip_comments=True, skip_whitespace=True)


def declarations(content):
    return {
        item.name: tinycss2.serialize(item.value).strip()
        for item in tinycss2.parse_declaration_list(content)
        if item.type == "declaration"
    }


def rule_selector(rule):
    return tinycss2.serialize(rule.prelude).strip()


def properties_for(selector):
    properties = {}
    for rule in RULES:
        if rule.type == "qualified-rule" and rule_selector(rule) == selector:
            properties.update(declarations(rule.content))
    return properties


def luminance(color):
    if color.startswith("#"):
        channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    else:
        hue, saturation, lightness = map(int, re.fullmatch(r"hsl\((\d+) (\d+)% (\d+)%\)", color).groups())
        channels = colorsys.hls_to_rgb(hue / 360, lightness / 100, saturation / 100)
    linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4 for value in channels]
    return sum(channel * weight for channel, weight in zip(linear, (0.2126, 0.7152, 0.0722)))


def contrast(first, second):
    low, high = sorted((luminance(first), luminance(second)))
    return (high + 0.05) / (low + 0.05)


class ThemeTests(unittest.TestCase):
    def test_both_packages_identify_the_same_theme_and_load_no_remote_assets(self):
        for package in (ROOT, SOURCE_ROOT):
            with self.subTest(package=package.name):
                manifest = json.loads((package / "manifest.json").read_text(encoding="utf-8"))
                self.assertEqual(manifest["name"], "Pure OLED Rainbow")
                self.assertEqual(manifest["author"], "TutivSoft")
                css = (package / "theme.css").read_text(encoding="utf-8")
                self.assertTrue(css.startswith(f'/* {manifest["name"]} {manifest["version"]}.'))
                self.assertNotRegex(css, r"(?i)@import\b|url\(\s*['\"]?(?:https?:)?//")

    def test_source_version_agrees_with_manifest(self):
        manifest = json.loads((SOURCE_ROOT / "manifest.json").read_text(encoding="utf-8"))
        self.assertRegex(manifest["version"], r"^\d+\.\d+\.\d+$")
        self.assertTrue(STYLESHEET.startswith(f'/* {manifest["name"]} {manifest["version"]}.'))
        self.assertIn(f'Source version {manifest["version"]}.', (ROOT / "README.md").read_text(encoding="utf-8"))

    def test_stylesheet_and_selectors_parse(self):
        for rule in RULES:
            self.assertNotEqual(rule.type, "error", rule)
            if rule.type == "qualified-rule":
                cssselect2.compile_selector_list(rule.prelude)
            elif rule.lower_at_keyword == "container":
                for nested_rule in tinycss2.parse_rule_list(rule.content, skip_whitespace=True):
                    self.assertEqual(nested_rule.type, "qualified-rule")
                    cssselect2.compile_selector_list(nested_rule.prelude)

    def test_core_surfaces_use_pure_black_or_white(self):
        for mode, color in (("dark", "#000000"), ("light", "#ffffff")):
            self.assertEqual(properties_for(f"body.theme-{mode}")["--oled-surface"], color)
        shared = properties_for("body.theme-dark,\nbody.theme-light")
        for name in ("background-primary", "background-secondary", "menu-background", "modal-background"):
            self.assertEqual(shared[f"--{name}"], "var(--oled-surface)")

    def test_text_and_selected_item_borders_have_contrast(self):
        for mode in ("dark", "light"):
            properties = properties_for(f"body.theme-{mode}")
            surface = properties["--oled-surface"]
            for name in ["--text-faint", *(f"--rainbow-{index}" for index in range(20))]:
                with self.subTest(mode=mode, property=name):
                    self.assertGreaterEqual(contrast(properties[name], surface), 4.5)
            with self.subTest(mode=mode, property="--oled-border-hover"):
                self.assertGreaterEqual(contrast(properties["--oled-border-hover"], surface), 3.0)

    def test_checked_checkbox_fill_and_marker_contrast_in_both_modes(self):
        shared = properties_for("body.theme-dark,\nbody.theme-light")
        self.assertEqual(shared["--checkbox-marker-color"], "var(--oled-surface)")
        for mode in ("dark", "light"):
            properties = properties_for(f"body.theme-{mode}")
            for name in ("--checkbox-color", "--checkbox-color-hover"):
                with self.subTest(mode=mode, property=name):
                    variable = shared[name].removeprefix("var(").removesuffix(")")
                    self.assertGreaterEqual(contrast(properties[variable], properties["--oled-surface"]), 3.0)

    def test_folder_colors_cycle_through_twenty_slots_without_counting_files(self):
        matcher = cssselect2.Matcher()
        for rule in RULES:
            if rule.type == "qualified-rule" and "--rainbow-slot" in (props := declarations(rule.content)):
                for selector in cssselect2.compile_selector_list(rule.prelude):
                    matcher.add_selector(selector, int(props["--rainbow-slot"]))

        folders = ElementTree.Element("div")
        for _ in range(45):
            ElementTree.SubElement(folders, "div", {"class": "nav-file"})
            ElementTree.SubElement(folders, "div", {"class": "nav-folder"})
        slots = []
        for child in cssselect2.ElementWrapper.from_html_root(folders).iter_children():
            matches = matcher.match(child)
            if matches:
                slots.append(matches[-1][3])
        self.assertEqual(slots, [index % 20 for index in range(45)])

    def test_palette_lightness_and_slot_weights_preserve_all_twenty_colors(self):
        self.assertNotIn("@container", STYLESHEET)
        title = properties_for(".nav-folder > .nav-folder-title")
        for mode in ("dark", "light"):
            palette = properties_for(f"body.theme-{mode}")
            for index in range(20):
                original = re.fullmatch(r"hsl\((\d+) 74% (\d+)%\)", palette[f"--rainbow-{index}"])
                self.assertEqual(palette[f"--rainbow-light-{index}"], original[2])
                self.assertIn(f"var(--rainbow-weight-{index}) * {original[1]}", title["--folder-accent"])
                self.assertIn(f"var(--rainbow-weight-{index}) * var(--rainbow-light-{index})", title["--folder-accent"])


if __name__ == "__main__":
    unittest.main()
