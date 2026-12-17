"""Offline Chromium regression for both theme packages. Run from the repo root."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

LAYOUT = """
body { margin:0; background:var(--background-primary); color:var(--text-normal);
       font:16px/1.45 "Segoe UI",sans-serif }
main.workspace-leaf-content { display:block; padding:22px; height:auto }
header { color:var(--text-muted); border-bottom:1px solid var(--oled-border);
         padding-bottom:10px; margin-bottom:14px; font-size:14px }
.grid { display:grid; grid-template-columns:1fr 1fr; gap:4px; max-height:374px; overflow:hidden }
.nav-folder-title,.menu-item,.suggestion-item,.vertical-tab-nav-item { padding:5px 10px;
         border-radius:4px; font-size:16px; display:flex; gap:10px }
.nav-folder-children { margin-left:18px }
button,input[type=text] { background:var(--interactive-normal);color:var(--text-normal);
         border:1px solid var(--oled-border);padding:6px 12px;border-radius:5px;font:inherit }
button.mod-cta { color:var(--text-on-accent) }
.callout { padding:12px; border:1px solid var(--color-cyan); border-radius:6px }
a { color:var(--link-color) }
.menu-item-icon { width:20px }
.markdown-source-view.mod-cm6, .cm-contentContainer, .cm-content { display:block; width:100%; height:auto }
.markdown-source-view.mod-cm6 .cm-contentContainer > .cm-content { flex:1; box-sizing:border-box; border:1px solid var(--oled-border); min-height:80px; padding-block:10px }
""" + "".join(f"h{i} {{color:var(--h{i}-color);font-size:var(--h{i}-size);margin:8px 0}}" for i in range(1, 7))


def folder(label, children=""):
    return (f'<div class="nav-folder"><div class="nav-folder-title">'
            f'<span class="collapse-icon">&gt;</span><span class="nav-folder-title-content">{label}</span>'
            f'</div><div class="nav-folder-children">{children}</div></div>')


def check(page, source, mode, output=None, base=""):
    def show(title, html, width=460):
        page.set_viewport_size({"width": width, "height": 460})
        page.set_content(f'<body class="theme-{mode}"><main class="workspace-leaf-content">'
                         f'<header>Field notes &nbsp; / &nbsp; {title}</header>{html}</main></body>')
        for css in (base, LAYOUT, source.read_text(encoding="utf-8")):
            if css:
                page.add_style_tag(content=css)

    def capture(name):
        if output:
            output.mkdir(parents=True, exist_ok=True)
            Image.open(BytesIO(page.screenshot())).save(output / f"{mode}-{name}.webp", quality=88)

    def style(selector, prop):
        return page.locator(selector).first.evaluate("(el,p)=>getComputedStyle(el)[p]", prop)

    def palette(indices):
        page.evaluate("""indices => {
          const probe = document.body.appendChild(document.createElement('span'));
          const labels = document.querySelectorAll('.nav-folder-title-content');
          if (indices.length !== labels.length) throw Error('Unexpected row count');
          labels.forEach((label,i) => {
            probe.style.color = 'var(--rainbow-' + indices[i] + ')';
            if (getComputedStyle(label).color !== getComputedStyle(probe).color ||
                getComputedStyle(label.previousElementSibling).color !== getComputedStyle(probe).color)
              throw Error('Wrong palette at row ' + i);
          });
          probe.remove();
        }""", indices)

    page.goto("about:blank")
    rows = "".join('<div class="nav-file" hidden></div>' + folder(f"Survey {i+1:02}") for i in range(45))
    show("Folder cycle", f'<div class="nav-files-container grid">{rows}</div>')
    palette([i % 20 for i in range(45)])
    page.locator(".nav-folder-title").first.hover()
    assert style(".nav-folder-title", "boxShadow") != "none"
    capture("cycle")

    tree = ""
    for name in reversed("Atlas Coast Dunes Estuary Forest Grove Hills Inlet".split()):
        tree = folder(name, tree)
    show("Nested folders", f'<div class="nav-files-container">{tree}</div>', 360)
    palette([7*i % 20 for i in range(8)])
    capture("nested")

    headings = "".join(f"<h{i}>{title}</h{i}>" for i, title in enumerate(
        ["Coastal survey", "Morning route", "Sand dunes", "Observations", "Wind speed", "Station A"], 1))
    show("Reading", f'<article class="markdown-rendered">{headings}<div class="callout">Low tide at noon</div>'
         '<p><input type="checkbox"> Record water level</p></article>')
    assert len({style(f"h{i}", "color") for i in range(1, 7)}) == 6
    assert style(".callout", "backgroundColor") == style("body", "backgroundColor")
    task = page.locator("input")
    task.check()
    assert task.is_checked()
    page.mouse.move(1, 1)
    capture("reading")
    task.uncheck()
    assert not task.is_checked()

    show("Note actions", "".join(f'<div class="menu-item"><span class="menu-item-icon">&#9670;</span>{item}</div>'
         for item in ["Open in new tab", "Bookmark", "Move file", "Copy link", "Rename", "Show in folder"]))
    page.locator(".menu-item").first.hover()
    assert style(".menu-item", "boxShadow") != "none"
    assert len(set(page.locator(".menu-item-icon").evaluate_all("els=>els.map(e=>getComputedStyle(e).color)"))) == 4
    capture("menu")

    show("Editor", '<div class="markdown-source-view mod-cm6"><div class="cm-contentContainer">'
         '<div contenteditable class="cm-content"></div></div></div>'
         '<p><a href="#route">Morning route</a></p><button class="mod-cta">Done</button>', 360)
    page.locator(".cm-content").fill("Dune grass along the western trail.")
    assert style(".cm-content", "paddingLeft") == "8px"
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    assert page.url.endswith("#route")
    page.keyboard.press("Tab")
    assert style("button", "outlineWidth") == "2px"
    assert page.locator(".cm-content").bounding_box()["width"] > 250
    capture("editor")

    show("Suggestions", '<div class="suggestion-item is-selected">Morning route</div>'
         '<div class="vertical-tab-nav-item is-active">Appearance</div>'
         '<div class="workspace-tab-header is-active">Survey</div>'
         '<div class="nav-file-title is-active">Field notes</div>'
         '<div class="checkbox-container is-enabled"></div>')
    for selector in (".suggestion-item", ".vertical-tab-nav-item", ".workspace-tab-header", ".nav-file-title"):
        assert "inset" in style(selector, "boxShadow")
    assert page.locator(".checkbox-container").evaluate("""el => {
        const css = getComputedStyle(el);
        return css.getPropertyValue('--toggle-thumb-color') === css.getPropertyValue('--color-blue');
    }""")


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--base-css", type=Path, help="Optional local Obsidian app.css")
    parser.add_argument("--screenshots", type=Path, help="Output directory for next source WebP images")
    args = parser.parse_args()
    base = args.base_css.read_text(encoding="utf-8") if args.base_css else ""
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(offline=True)
        for path in map(Path, ["theme.css", "next-release/theme.css"]):
            for scheme in ("dark", "light"):
                output = args.screenshots if path.parent == Path("next-release") else None
                check(page, path, scheme, output, base)
                print(path, scheme, "passed")
        browser.close()
