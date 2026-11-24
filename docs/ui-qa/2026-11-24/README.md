# Pure OLED Rainbow UI verification

Tested on 24 November 2026 in Obsidian 1.15.1 on Windows. The baseline was source 3.2.1 at `ab429b8a21af30641c33ba4882fee4ce37ea74ff`. The retest used the locally installed 3.2.2 manifest and stylesheet in a separate Obsidian profile and synthetic vault. The fixture included 45 sibling folders, eight nested levels, mixed notes and folders, Markdown tasks, a Canvas and a Base.

## Checked task markers

In 3.2.1, Obsidian used the theme's black or white accent surface for the checked box fill and border. The tick also used that surface colour. The marked control disappeared into the editor in both modes.

The updated theme gives checked boxes a blue fill, a cyan hover fill and a tick that matches the editor surface. Reading view confirmed these computed colours in 3.2.2.

| Mode | 3.2.1 fill, border and tick | 3.2.2 fill and border | 3.2.2 tick | Fill and tick contrast |
| --- | --- | --- | --- | --- |
| Dark | `#000000` | `#9bbfff` | `#000000` | 11.29:1 |
| Light | `#ffffff` | `#285fbd` | `#ffffff` | 6.07:1 |

In Light Reading view, clicking an unchecked task updated its Markdown file. Clicking the task again restored the original state. The source test also checks the tick against the regular and hover fills in both modes.

## Live cases

| Case | Result |
| --- | --- |
| Dark and Light Reading view | Six distinct H1 to H6 colours in each mode. The ribbon, tab strip, note and status bar rendered on pure black or white. Light heading contrast was at least 5.36:1. |
| Folder colours | Twenty distinct colours and subsequent repeats in mounted sibling rows. Light folder label contrast was at least 4.55:1. Eight nested levels had distinct adjacent parent and child colours. Expand and collapse controls worked. |
| File Explorer controls | Chose descending and ascending name sort. Created, renamed, moved and deleted a disposable folder in the isolated vault. |
| Checked tasks | Verified the restored check marker in both modes and completed the Light Reading view click and save round trip. |
| Markdown content | Checked internal and external links, properties, semantic callout, table borders, highlighted text and syntax colours. Following the internal link opened the intended note. |
| Live Preview and Source | Verified 2 px keyboard focus and 8 px editor inset. Typed and undid a change, selected source text and opened inline find. |
| File menu and command palette | Opened the file menu, moved the keyboard highlight and checked the pure black menu surface and coloured icons. A command query showed the native selected result and its visible outline. |
| Navigation and search | Searched for `rainbow`, opened a result, and checked Backlinks, Outgoing links, Tags, All properties and Outline with synthetic data. |
| Appearance and Editor settings | Selected Dark, Light and Adapt to system in Appearance. Changed an Editor switch and restored it in both modes. Checked General, Interface, Files and links, Hotkeys, Core plugins, Community plugins, Backlinks, Canvas, Command palette, Page preview and Quick switcher. |
| Canvas, Bases and Graph | Viewed a three-node Canvas and used Zoom to fit. Opened the Base with 21 synthetic records and its Sort panel. Opened the Graph and expanded its Filters controls. |
| Narrow viewport | Live Preview reflowed at 430 × 740 in the Windows renderer. The editor retained the 8 px inset. |

`python -B -m unittest discover -s tests -v` passed all seven source tests.

## Remaining limits

Obsidian removes off-screen File Explorer rows from the DOM. At 1024 × 800, scrolling the 45-folder group changed the mounted range from 01–32 to 19–45. Colours changed for all 14 overlapping folders. For example, Station 20 changed from `rgb(233, 109, 229)` to `rgb(233, 165, 109)`. The mounted rows expose a path and their current DOM order. They do not expose the absolute sibling index to the stylesheet. The README now describes this behaviour. The rotating palette still distinguishes consecutive mounted folders.

The narrow viewport test ran in Obsidian for Windows. Native iOS and Android layouts remain unverified.

## Screenshots

These ten WebP captures show the local 3.2.2 theme in Obsidian. They total 354,600 bytes and contain synthetic note and folder content.

1. [Dark Reading view and folder palette](screenshots/01-dark-reading-and-palette.webp)
2. [Dark explorer with eight nested levels](screenshots/02-dark-eight-levels.webp)
3. [Dark Live Preview with keyboard focus](screenshots/03-dark-live-preview-focus.webp)
4. [Dark file context menu](screenshots/05-dark-file-menu.webp)
5. [Dark global search with results and Outline](screenshots/06-dark-global-search.webp)
6. [Light Appearance settings](screenshots/07-light-appearance-settings.webp)
7. [Light callout, checked task, table and syntax colours](screenshots/09-light-callouts-tasks-and-code.webp)
8. [Light Canvas](screenshots/10-light-canvas.webp)
9. [Light Bases table](screenshots/11-light-bases.webp)
10. [Light Live Preview at 430 px](screenshots/12-light-narrow-live-preview.webp)
