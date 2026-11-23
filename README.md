# Pure OLED Rainbow

Pure black and pure white Obsidian surfaces with colourful folders, menus and note headings.

Source version 3.2.1. Supports dark and light modes. The manifest requires Obsidian 1.15.1 or later.

The 20-colour sequence rotates by sibling order and shifts according to the parent folder. Colours remain stable as you browse. Sorting or moving folders can change their place in the sequence.

## Preview

These screenshots were captured in Obsidian 1.15.1 on Windows.

![Dark mode](screenshot.png)

![Light mode](screenshot-light.png)

## Install manually

1. Download `manifest.json` and `theme.css` from the [latest published release](https://github.com/tutivsoft-com/obsidian-theme-pure-oled-rainbow/releases/latest).
2. Put both files in `.obsidian/themes/Pure OLED Rainbow/` in your vault.
3. Open **Settings > Appearance** and select **Pure OLED Rainbow**. Choose a supported base colour scheme.

## Source checks

Install `tinycss2` and `cssselect2` in a Python environment, then run `python -B -m unittest discover -s tests -v` from the repository root. The checks cover the palette contrast, folder sibling selectors, core surface colours and source version. Rendering in Obsidian requires a separate app check.

See the [original design plan](PLAN.md). [MIT license](LICENSE).
