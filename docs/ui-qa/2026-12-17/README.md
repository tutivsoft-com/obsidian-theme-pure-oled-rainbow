# Pure OLED Rainbow rendering checks, 17 December 2026

Published [3.2.2](../../../manifest.json) and unpublished [3.2.3](../../../next-release/manifest.json) passed in dark and light modes in offline Chromium 151 on Windows. Each combination ran once with a minimal layout and again with the locally installed Obsidian 1.15.0 base CSS underneath. The seven Python source tests passed for 3.2.3.

## Repeat the checks

From the repository root, install tinycss2, cssselect2, Pillow and Playwright in a Python environment with Chromium available to Playwright. Run these commands without Python optimization so assertions are active.

```sh
python -B -m unittest discover -s tests -v
python -B tests/browser_theme.py
```

The [browser test](../../../tests/browser_theme.py) accepts an optional local stylesheet via `--base-css path/to/app.css`. Use `--screenshots path/to/new-directory` to capture the next source version. Keep third-party CSS local.

## Inspected 3.2.3 screenshots with base CSS

| Synthetic view | Dark | Light | What was checked |
| --- | --- | --- | --- |
| Folder sequence | [Dark](dark-cycle.webp) | [Light](light-cycle.webp) | First 20 visible. Computed label and arrow colours checked for 45 folders interleaved with file elements, plus hover outline. |
| Nested tree | [Dark](dark-nested.webp) | [Light](light-nested.webp) | Eight levels with a seven-slot shift at each level. |
| Reading | [Dark](dark-reading.webp) | [Light](light-reading.webp) | Six heading colours, callout surface and a checkbox checked and cleared. |
| Menu | [Dark](dark-menu.webp) | [Light](light-menu.webp) | Four icon colours across six entries and a hovered row. |
| Narrow editor | [Dark](dark-editor.webp) | [Light](light-editor.webp) | Text entry, inline padding, local link navigation and keyboard focus at 360 px. |

The fixture also checked selected suggestions, active settings, tabs and files, and the enabled toggle colour. It supplies layout and synthetic markup. Menu commands, persistence and application navigation belong to Obsidian.

The installed bundle was below the 1.15.1 minimum. This run did not launch Obsidian or test native mobile clients. See the [earlier Windows vault test](../2026-11-24/README.md) for dated host results.
