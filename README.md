# Pure OLED Rainbow

Pure black and pure white Obsidian surfaces with colourful folders, menus and note headings.

Published version 3.2.2. Supports dark and light modes. The manifest requires Obsidian 1.15.1 or later.

The 20-colour sequence rotates by the sibling order Obsidian renders and shifts according to the parent folder. Colours can change when scrolling a long folder list because Obsidian removes off-screen rows. Sorting or moving folders can also change their place in the sequence.

## Preview

These screenshots were captured in Obsidian 1.15.1 on Windows.

![Dark mode](screenshot.png)

![Light mode](screenshot-light.png)

## Install manually

1. Download `manifest.json` and `theme.css` from the [latest published release](https://github.com/tutivsoft-com/obsidian-theme-pure-oled-rainbow/releases/latest).
2. Put both files in `.obsidian/themes/Pure OLED Rainbow/` in your vault.
3. Open **Settings > Appearance** and select **Pure OLED Rainbow**. Choose a supported base colour scheme.

## Source checks

Install `tinycss2` and `cssselect2` in a Python environment, then run `python -B -m unittest discover -s tests -v` from the repository root. These tests read the unpublished package in `next-release/`. The checks cover the palette contrast, folder sibling selectors, core surface colours and source version. See the [24 November 2026 Obsidian UI verification](docs/ui-qa/2026-11-24/README.md) for the live cases and screenshots.

For browser checks of both packages, see the [December rendering tests and screenshots](docs/ui-qa/2026-12-17/README.md).

See the [original design plan](PLAN.md). [MIT license](LICENSE).

## Next source version

Source version 3.2.3. Warning fixes and smoke checks use the next source [manifest](next-release/manifest.json) and [stylesheet](next-release/theme.css). The root installation files remain at published version 3.2.2. This next version is not published.
