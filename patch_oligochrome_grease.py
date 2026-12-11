#!/usr/bin/env python3
"""
Oligochrome Grease Complete Rebrander, Icon Generator & Feature Patcher
-----------------------------------------------------------------------
Run this script inside the unpacked extension root folder (where manifest.json lives):
  e.g. oligochrome-grease-79dd9aaaf079d3e45e6489640c109ec1011a07f5/
"""

import json
import os
import re
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path.cwd()

# ==============================================================================
# 1. PROGRAMMATIC ICON GENERATOR (Oligochrome Iridescent Dark Metal + "OG")
# ==============================================================================

def create_oligochrome_base(size=512, state="normal"):
    """
    Creates the Oligochrome Grease icon:
    - Rounded square badge with iridescent oil-slick chrome gradient over dark graphite
    - Crisp "OG" monogram in the upper half
    - Two signature circular "eyes" in the lower half
    - State badge overlays for paused, grey, blocker, and forbidden
    """
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()

    pad = int(size * 0.04)
    box_size = size - 2 * pad
    radius = int(box_size * 0.22)

    # Generate rounded square mask
    mask = Image.new("L", (size, size), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle([pad, pad, size - pad - 1, size - pad - 1], radius=radius, fill=255)
    mask_px = mask.load()

    # Fill iridescent dark chrome metallic gradient
    for y in range(size):
        ny = y / size
        for x in range(size):
            if mask_px[x, y] == 0:
                continue
            nx = x / size
            if state == "grey":
                base = int(85 + 35 * (1 - ny))
                px[x, y] = (base, base, base + 4, 255)
            else:
                # Dark graphite base with subtle cyan -> violet -> magenta iridescent sheen
                diag = (nx * 0.75 + ny * 0.55)
                sheen = max(0.0, 1.0 - abs(diag - 0.52) * 3.2)
                r = int(34 + 28 * (1 - ny) + 58 * sheen * nx)
                g = int(38 + 32 * (1 - ny) + 52 * sheen * (1 - nx))
                b = int(46 + 38 * (1 - ny) + 84 * sheen)
                px[x, y] = (min(255, r), min(255, g), min(255, b), 255)

    draw = ImageDraw.Draw(img)

    # Outer metallic rim
    border_w = max(1, int(size * 0.032))
    rim_color = (165, 178, 195, 235) if state != "grey" else (150, 150, 150, 220)
    draw.rounded_rectangle(
        [pad + border_w // 2, pad + border_w // 2, size - pad - border_w // 2 - 1, size - pad - border_w // 2 - 1],
        radius=max(2, radius - border_w // 2),
        outline=rim_color,
        width=border_w
    )

    # Two signature circles near bottom (Tampermonkey silhouette)
    eye_r = int(box_size * 0.175)
    eye_y = pad + int(box_size * 0.71)
    left_eye_x = pad + int(box_size * 0.29)
    right_eye_x = pad + int(box_size * 0.71)

    eye_fill = (238, 243, 248, 255) if state != "grey" else (200, 200, 200, 255)
    eye_ring = (110, 195, 225, 255) if state != "grey" else (130, 130, 130, 255)
    ring_w = max(1, int(size * 0.02))

    for ex in (left_eye_x, right_eye_x):
        draw.ellipse([ex - eye_r - ring_w, eye_y - eye_r - ring_w, ex + eye_r + ring_w, eye_y + eye_r + ring_w], fill=eye_ring)
        draw.ellipse([ex - eye_r, eye_y - eye_r, ex + eye_r, eye_y + eye_r], fill=eye_fill)

    # Draw crisp "OG" text near the top
    font_size = int(box_size * 0.34)
    font = None
    for candidate in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "arialbd.ttf",
        "Arial Bold.ttf",
    ):
        try:
            font = ImageFont.truetype(candidate, font_size)
            break
        except Exception:
            continue
    if font is None:
        font = ImageFont.load_default()

    text = "OG"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (size - tw) // 2 - bbox[0]
    ty = pad + int(box_size * 0.14) - bbox[1]

    # Subtle drop shadow + chrome white fill
    shadow_off = max(1, int(size * 0.015))
    draw.text((tx + shadow_off, ty + shadow_off), text, font=font, fill=(15, 18, 24, 210))
    draw.text((tx, ty), text, font=font, fill=(242, 246, 252, 255))

    # State overlays (paused, blocker, forbidden)
    if state == "paused":
        bx0, by0 = int(size * 0.52), int(size * 0.52)
        bx1, by1 = size - pad, size - pad
        draw.rounded_rectangle([bx0, by0, bx1, by1], radius=max(2, int(size * 0.08)), fill=(225, 155, 25, 245))
        bar_w = max(2, int((bx1 - bx0) * 0.18))
        bar_h = int((by1 - by0) * 0.56)
        cy = (by0 + by1 - bar_h) // 2
        draw.rectangle([bx0 + int((bx1 - bx0) * 0.25), cy, bx0 + int((bx1 - bx0) * 0.25) + bar_w, cy + bar_h], fill=(255, 255, 255, 255))
        draw.rectangle([bx0 + int((bx1 - bx0) * 0.57), cy, bx0 + int((bx1 - bx0) * 0.57) + bar_w, cy + bar_h], fill=(255, 255, 255, 255))
    elif state in ("blocker", "forbidden"):
        bx0, by0 = int(size * 0.50), int(size * 0.50)
        bx1, by1 = size - pad, size - pad
        badge_col = (215, 48, 48, 245) if state == "forbidden" else (230, 115, 20, 245)
        draw.ellipse([bx0, by0, bx1, by1], fill=badge_col, outline=(255, 255, 255, 230), width=max(1, int(size * 0.02)))
        line_w = max(2, int(size * 0.045))
        if state == "forbidden":
            draw.line([bx0 + int((bx1 - bx0) * 0.26), (by0 + by1) // 2, bx1 - int((bx1 - bx0) * 0.26), (by0 + by1) // 2], fill=(255, 255, 255, 255), width=line_w)
        else:
            cx = (bx0 + bx1) // 2
            draw.line([cx, by0 + int((by1 - by0) * 0.24), cx, by0 + int((by1 - by0) * 0.56)], fill=(255, 255, 255, 255), width=line_w)
            dot_r = max(1, line_w // 2)
            dot_y = by0 + int((by1 - by0) * 0.72)
            draw.ellipse([cx - dot_r, dot_y - dot_r, cx + dot_r, dot_y + dot_r], fill=(255, 255, 255, 255))

    return img


def generate_icons():
    images_dir = ROOT / "images"
    images_dir.mkdir(exist_ok=True)

    master_normal = create_oligochrome_base(512, "normal")
    master_normal.save(images_dir / "icon.png")
    for sz in (16, 19, 24, 32, 38, 48, 128):
        master_normal.resize((sz, sz), Image.Resampling.LANCZOS).save(images_dir / f"icon{sz}.png")

    for state in ("grey", "paused", "blocker", "forbidden"):
        master_state = create_oligochrome_base(512, state)
        for sz in (16, 19, 24, 32, 38):
            master_state.resize((sz, sz), Image.Resampling.LANCZOS).save(images_dir / f"icon_{state}{sz}.png")

    # Also generate favicon.ico at root
    master_normal.resize((32, 32), Image.Resampling.LANCZOS).save(ROOT / "favicon.ico", format="ICO", sizes=[(16, 16), (32, 32)])
    print("[OK] Generated Oligochrome Grease icons (images/icon*.png + favicon.ico)")


# ==============================================================================
# 2. OFFLINE PAGES & LOCAL API STUBS
# ==============================================================================

BASE_PAGE_CSS = """
body { font-family: system-ui, -apple-system, sans-serif; max-width: 860px; margin: 32px auto; padding: 0 20px; line-height: 1.6; color: #222; background: #f6f7f9; }
h1, h2, h3 { color: #161922; }
.card { background: #fff; border: 1px solid #d5d9e2; border-radius: 8px; padding: 16px 20px; margin-bottom: 16px; }
code { background: #eceff4; padding: 2px 5px; border-radius: 4px; }
a { color: #2563eb; text-decoration: none; }
a:hover { text-decoration: underline; }
@media (prefers-color-scheme: dark) {
  body { background: #181a20; color: #e2e6f0; }
  h1, h2, h3 { color: #fff; }
  .card { background: #22252e; border-color: #363b49; }
  code { background: #2d323e; }
}
"""

OFFLINE_FILES = {
    "og-installed.html": f"""<!doctype html>
<html><head><meta charset="utf-8"><link rel="icon" href="favicon.ico"><title>Welcome to Oligochrome Grease</title>
<style>{BASE_PAGE_CSS}</style></head>
<body>
  <h1>Welcome to Oligochrome Grease</h1>
  <div class="card">
    <p><strong>Oligochrome Grease</strong> by <strong>Oligochrome</strong> is installed and ready.</p>
    <ul>
      <li>Open the <a href="options.html">Dashboard &amp; Settings</a> to create, import, or manage your userscripts.</li>
      <li>Read the built-in <a href="og-faq.html">Documentation &amp; FAQ</a> for sandbox, local file URI, and local sync guides.</li>
    </ul>
  </div>
</body></html>
""",
    "og-changelog.html": f"""<!doctype html>
<html><head><meta charset="utf-8"><link rel="icon" href="favicon.ico"><title>Oligochrome Grease Changelog</title>
<style>{BASE_PAGE_CSS}</style></head>
<body>
  <h1>Oligochrome Grease Release Notes</h1>
  <div class="card">
    <h2>v5.5.0 — Oligochrome Grease Edition</h2>
    <ul>
      <li>Rebranded extension to <strong>Oligochrome Grease</strong> by <strong>Oligochrome</strong> with custom iridescent OG icons.</li>
      <li>Disabled external cloud API sync providers (Google Drive, Dropbox, OneDrive, Yandex) in favor of local/offline workflows.</li>
      <li>Added customizable Editor Quick-Action Toolbar with multi-row wrapping, overflow dropdown, and icon/label modes.</li>
      <li>Added local repository sync (<code>127.0.0.1:8765</code> &rarr; <code>127.0.0.1:8766</code>) with diff confirmation and missing-URL auto-publishing.</li>
    </ul>
  </div>
</body></html>
""",
    "og-faq.html": f"""<!doctype html>
<html><head><meta charset="utf-8"><link rel="icon" href="favicon.ico"><title>Oligochrome Grease FAQ &amp; Documentation</title>
<style>{BASE_PAGE_CSS}</style></head>
<body>
  <h1>Oligochrome Grease Documentation &amp; FAQ</h1>
  <div class="card" id="Q101"><h3>#Q101 — Working with Oligochrome Grease</h3><p>Click the Oligochrome Grease toolbar icon to toggle active scripts on the current site or open the Dashboard to edit scripts.</p></div>
  <div class="card" id="Q102"><h3>#Q102 — Installing New Userscripts</h3><p>Open any <code>.user.js</code> URL, drag-and-drop a script file onto the Dashboard, or import a backup archive in Utilities.</p></div>
  <div class="card" id="Q103"><h3>#Q103 — Overwriting @include / @exclude Rules</h3><p>Open a script in the editor, switch to its <strong>Settings</strong> tab, and add custom User Includes, Matches, or Excludes.</p></div>
  <div class="card" id="Q105"><h3>#Q105 — Syncing &amp; Backing Up Scripts</h3><p>External cloud API sync is disabled in this build. Use <strong>Utilities &rarr; Export</strong> or the built-in local server sync (<code>127.0.0.1:8765 / 8766</code>).</p></div>
  <div class="card" id="Q106"><h3>#Q106 — Exporting &amp; Importing Scripts</h3><p>Use the <strong>Utilities</strong> tab in the Dashboard to export or import <code>.zip</code>, <code>.json</code>, or <code>.user.js</code> archives.</p></div>
  <div class="card" id="Q204"><h3>#Q204 — Allowing Access to Local File URIs</h3><p>Open <code>chrome://extensions</code>, click <strong>Details</strong> on Oligochrome Grease, and enable <strong>Allow access to file URLs</strong>.</p></div>
  <div class="card" id="Q208"><h3>#Q208 — Sandbox / Content Script Injection Error</h3><p>Ensure User Scripts API / Developer Mode is enabled in <code>chrome://extensions</code> if a page CSP blocks inline script injection.</p></div>
  <div class="card" id="Q303"><h3>#Q303 — Blacklisted Scripts</h3><p>Scripts matching local blacklist rules are flagged for safety. Review rules in Settings.</p></div>
  <div class="card" id="Q400"><h3>#Q400 — Viewing &amp; Editing GM Storage Values</h3><p>Open the script editor and select the <strong>Storage</strong> tab (visible when Config Mode is set to Beginner or Advanced) to inspect <code>GM_setValue</code> JSON data.</p></div>
  <div class="card" id="Q402"><h3>#Q402 — External Editor Setup</h3><p>Use the built-in <code>127.0.0.1:8765 / 8766</code> local repo sync to edit scripts in your local IDE and push updates.</p></div>
  <div class="card" id="Q404"><h3>#Q404 — @sandbox Values</h3><p><code>raw</code> runs in page context, <code>JavaScript</code> uses an isolated JS context, and <code>DOM</code> isolates both DOM and JS.</p></div>
  <div class="card" id="Q600"><h3>#Q600 — Viewing Console Output</h3><p>Open Chrome DevTools (<code>Ctrl+Shift+I</code> / <code>F12</code>) on the target tab or inspect the extension Service Worker in <code>chrome://extensions</code>.</p></div>
</body></html>
""",
    "og-bug.html": f"""<!doctype html>
<html><head><meta charset="utf-8"><link rel="icon" href="favicon.ico"><title>Oligochrome Grease Diagnostics</title>
<style>{BASE_PAGE_CSS}</style></head>
<body>
  <h1>Oligochrome Grease Diagnostics</h1>
  <div class="card">
    <p>An internal extension error occurred. Check the Service Worker console under <code>chrome://extensions</code> for stack details.</p>
    <p><a href="options.html">Return to Dashboard</a></p>
  </div>
</body></html>
""",
    "og-contrib.html": f"""<!doctype html>
<html><head><meta charset="utf-8"><link rel="icon" href="favicon.ico"><title>Oligochrome Grease</title>
<style>{BASE_PAGE_CSS}</style></head>
<body>
  <div class="card">
    <h2>Oligochrome Grease by Oligochrome</h2>
    <p>Self-contained build — external contribution prompts are disabled.</p>
  </div>
</body></html>
""",
    "og-blacklist.json": json.dumps({
        "version": 1,
        "blacklist": [],
        "broadcast": None
    }, indent=2) + "\n"
}

# ==============================================================================
# 3. EDITOR QUICK TOOLBAR + ONBOARDING + EXTERNAL SYNC DISABLE UI
# ==============================================================================

OG_TOOLBAR_CSS = """/* Oligochrome Grease Editor Quick-Action Toolbar & Modals */
.og-quick-toolbar {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  width: 100%;
  box-sizing: border-box;
  padding: 4px 8px;
  gap: 6px;
  background: #f0f2f6;
  border-bottom: 1px solid #c8cdd8;
  font-family: inherit;
  font-size: 12px;
  user-select: none;
  position: relative;
  z-index: 25;
}

html.dark .og-quick-toolbar {
  background: #20232b;
  border-bottom-color: #363b49;
  color: #d6dce8;
}

.og-toolbar-track {
  display: flex;
  align-items: center;
  gap: 3px;
  flex: 1;
  min-width: 0;
}

.og-quick-toolbar.overflow-wrap .og-toolbar-track {
  flex-wrap: wrap;
}

.og-quick-toolbar.overflow-dropdown .og-toolbar-track,
.og-quick-toolbar.overflow-collapse-text .og-toolbar-track {
  flex-wrap: nowrap;
  overflow: hidden;
}

.og-toolbar-controls {
  display: flex;
  align-items: center;
  gap: 3px;
  flex-shrink: 0;
}

.og-tb-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  padding: 4px 7px;
  border: 1px solid transparent;
  border-radius: 4px;
  background: transparent;
  color: inherit;
  font-family: inherit;
  font-size: 12px;
  line-height: 1.2;
  cursor: pointer;
  white-space: nowrap;
  transition: background-color 0.12s ease, border-color 0.12s ease;
}

.og-tb-btn:hover {
  background: rgba(56, 139, 253, 0.12);
  border-color: rgba(56, 139, 253, 0.28);
}

.og-tb-btn.og-dirty {
  color: #d9534f;
  border-color: rgba(217, 83, 79, 0.45);
}

html.dark .og-tb-btn.og-dirty {
  color: #f08080;
  border-color: rgba(240, 128, 128, 0.45);
}

.og-tb-btn svg {
  width: 1.25em;
  height: 1.25em;
  flex-shrink: 0;
  stroke: currentColor;
  fill: none;
  stroke-width: 1.85;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.og-quick-toolbar.label-icon-only .og-tb-label,
.og-quick-toolbar.force-icon-only .og-tb-label {
  display: none;
}

.og-quick-toolbar.label-side .og-tb-btn {
  flex-direction: row;
}

.og-quick-toolbar.label-below .og-tb-btn {
  flex-direction: column;
  gap: 3px;
  padding: 4px 8px;
  font-size: 11px;
}

.og-tb-separator {
  width: 1px;
  height: 18px;
  background: rgba(128, 128, 128, 0.35);
  margin: 0 3px;
  flex-shrink: 0;
}

.og-popover {
  position: absolute;
  top: 100%;
  right: 8px;
  margin-top: 2px;
  min-width: 270px;
  max-width: 350px;
  max-height: 75vh;
  overflow-y: auto;
  background: #ffffff;
  color: #222222;
  border: 1px solid #bbbbbb;
  border-radius: 6px;
  box-shadow: 0 6px 18px rgba(0, 0, 0, 0.18);
  padding: 10px;
  z-index: 1000;
}

html.dark .og-popover {
  background: #262933;
  color: #e2e6f0;
  border-color: #414758;
}

.og-popover[hidden] {
  display: none !important;
}

.og-overflow-list {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.og-overflow-list .ag-tb-btn,
.og-overflow-list .og-tb-btn {
  justify-content: flex-start;
  width: 100%;
}

.og-overflow-list .og-tb-label {
  display: inline !important;
}

.og-settings-group {
  margin-bottom: 10px;
  padding-bottom: 8px;
  border-bottom: 1px solid rgba(128, 128, 128, 0.25);
}

.og-settings-group:last-child {
  margin-bottom: 0;
  padding-bottom: 0;
  border-bottom: none;
}

.og-settings-title {
  font-weight: 600;
  margin-bottom: 6px;
  display: block;
}

.og-settings-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 5px 0;
  gap: 8px;
}

.og-items-checklist {
  max-height: 190px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 4px;
  border: 1px solid rgba(128, 128, 128, 0.25);
  border-radius: 4px;
}

.og-check-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  padding: 2px 4px;
  border-radius: 3px;
}

.og-check-left {
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  overflow: hidden;
  text-overflow: ellipsis;
}

.og-order-btns {
  display: inline-flex;
  gap: 2px;
}

.og-order-btns button {
  padding: 1px 5px;
  font-size: 10px;
  cursor: pointer;
}

.og-restore-toolbar-pill {
  position: fixed;
  bottom: 10px;
  right: 14px;
  z-index: 9999;
  padding: 4px 10px;
  font-size: 11px;
  border-radius: 12px;
  border: 1px solid #8892a4;
  background: #f0f2f6;
  color: #222;
  cursor: pointer;
  opacity: 0.85;
}

html.dark .og-restore-toolbar-pill {
  background: #262933;
  color: #eee;
  border-color: #4b5264;
}

/* Modal / Onboarding & Diff Confirmation Dialog */
.og-modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.55);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10050;
}

.og-modal-card {
  background: #ffffff;
  color: #222222;
  border: 1px solid #bbbbbb;
  border-radius: 8px;
  width: min(780px, 92vw);
  max-height: 86vh;
  display: flex;
  flex-direction: column;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35);
  overflow: hidden;
}

html.dark .og-modal-card {
  background: #20232b;
  color: #e4e4e4;
  border-color: #3d4352;
}

.og-modal-header {
  padding: 12px 16px;
  font-size: 15px;
  font-weight: 600;
  border-bottom: 1px solid rgba(128, 128, 128, 0.25);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.og-modal-body {
  padding: 14px 16px;
  overflow-y: auto;
  font-size: 13px;
  line-height: 1.45;
}

.og-modal-footer {
  padding: 10px 16px;
  border-top: 1px solid rgba(128, 128, 128, 0.25);
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}

.og-action-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 10px;
  margin-top: 12px;
}

.og-action-card {
  border: 1px solid rgba(128, 128, 128, 0.35);
  border-radius: 6px;
  padding: 12px;
  cursor: pointer;
  background: rgba(128, 128, 128, 0.05);
  text-align: left;
  color: inherit;
}

.og-action-card:hover {
  border-color: #2b7de9;
  background: rgba(43, 125, 233, 0.08);
}

.og-diff-box {
  font-family: monospace;
  font-size: 12px;
  background: #181a20;
  color: #d4d4d4;
  border-radius: 4px;
  padding: 10px;
  overflow: auto;
  max-height: 45vh;
  white-space: pre;
  margin-top: 8px;
}

.og-diff-add {
  color: #89d185;
  background: rgba(137, 209, 133, 0.12);
  display: block;
}

.og-diff-del {
  color: #f48771;
  background: rgba(244, 135, 113, 0.12);
  display: block;
}

.og-diff-ctx {
  color: #9e9e9e;
  display: block;
}

.og-btn-primary {
  background: #2b7de9;
  color: #fff;
  border: none;
  border-radius: 4px;
  padding: 6px 14px;
  cursor: pointer;
  font-weight: 500;
}

.og-btn-secondary {
  background: transparent;
  color: inherit;
  border: 1px solid rgba(128, 128, 128, 0.45);
  border-radius: 4px;
  padding: 6px 12px;
  cursor: pointer;
}

.og-local-sync-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 8px 12px;
  margin: 8px 10px;
  border: 1px solid rgba(128, 128, 128, 0.35);
  border-radius: 6px;
  background: rgba(128, 128, 128, 0.06);
  font-size: 12px;
}

.og-local-sync-group {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}
"""

OG_TOOLBAR_JS = """(() => {
  'use strict';

  const TOOLBAR_STORAGE_KEY = 'og_editor_toolbar_config_v1';

  const DEFAULT_TOOLBAR_CONFIG = {
    enabled: true,
    labelMode: 'icon-only',
    overflowMode: 'wrap',
    showSeparators: true,
    iconScale: 1.0,
    hiddenItems: {},
    customOrder: []
  };

  const ICONS = {
    save: '<svg viewBox="0 0 24 24"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/></svg>',
    saveClose: '<svg viewBox="0 0 24 24"><path d="M15 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10"/><polyline points="10 17 15 12 10 7"/><line x1="15" y1="12" x2="3" y2="12"/></svg>',
    reset: '<svg viewBox="0 0 24 24"><polyline points="1 4 1 10 7 10"/><path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"/></svg>',
    undo: '<svg viewBox="0 0 24 24"><polyline points="9 14 4 9 9 4"/><path d="M20 20v-7a4 4 0 0 0-4-4H4"/></svg>',
    redo: '<svg viewBox="0 0 24 24"><polyline points="15 14 20 9 15 4"/><path d="M4 20v-7a4 4 0 0 1 4-4h12"/></svg>',
    find: '<svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>',
    replace: '<svg viewBox="0 0 24 24"><polyline points="17 1 21 5 17 9"/><path d="M3 11V9a4 4 0 0 1 4-4h14"/><polyline points="7 23 3 19 7 15"/><path d="M21 13v2a4 4 0 0 1-4 4H3"/></svg>',
    jump: '<svg viewBox="0 0 24 24"><polyline points="15 10 20 15 15 20"/><path d="M4 4v7a4 4 0 0 0 4 4h12"/></svg>',
    format: '<svg viewBox="0 0 24 24"><line x1="21" y1="6" x2="3" y2="6"/><line x1="15" y1="12" x2="3" y2="12"/><line x1="17" y1="18" x2="3" y2="18"/></svg>',
    lint: '<svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/></svg>',
    comment: '<svg viewBox="0 0 24 24"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>',
    export: '<svg viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>',
    delete: '<svg viewBox="0 0 24 24"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>',
    theme: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/></svg>',
    fold: '<svg viewBox="0 0 24 24"><polyline points="4 14 10 14 10 20"/><polyline points="20 10 14 10 14 4"/><line x1="14" y1="10" x2="21" y2="3"/><line x1="3" y1="21" x2="10" y2="14"/></svg>',
    chevronDown: '<svg viewBox="0 0 24 24"><polyline points="6 9 12 15 18 9"/></svg>',
    settings: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>',
    defaultAction: '<svg viewBox="0 0 24 24"><polygon points="5 3 19 12 5 21 5 3"/></svg>'
  };

  function matchIcon(label, keyHint = '') {
    const text = `${label} ${keyHint}`.toLowerCase();
    if (text.includes('save') && text.includes('close')) return ICONS.saveClose;
    if (text.includes('save')) return ICONS.save;
    if (text.includes('reset') || text.includes('revert') || text.includes('cancel')) return ICONS.reset;
    if (text.includes('undo')) return ICONS.undo;
    if (text.includes('redo')) return ICONS.redo;
    if (text.includes('replace')) return ICONS.replace;
    if (text.includes('find') || text.includes('search')) return ICONS.find;
    if (text.includes('jump') || text.includes('line')) return ICONS.jump;
    if (text.includes('beautify') || text.includes('format') || text.includes('indent')) return ICONS.format;
    if (text.includes('lint') || text.includes('check') || text.includes('syntax')) return ICONS.lint;
    if (text.includes('comment')) return ICONS.comment;
    if (text.includes('fold')) return ICONS.fold;
    if (text.includes('export') || text.includes('download')) return ICONS.export;
    if (text.includes('delete') || text.includes('remove') || text.includes('trash')) return ICONS.delete;
    if (text.includes('theme')) return ICONS.theme;
    return ICONS.defaultAction;
  }

  function loadToolbarConfig() {
    try {
      const saved = JSON.parse(localStorage.getItem(TOOLBAR_STORAGE_KEY) || '{}');
      return {
        ...DEFAULT_TOOLBAR_CONFIG,
        ...saved,
        hiddenItems: { ...(saved.hiddenItems || {}) },
        customOrder: Array.isArray(saved.customOrder) ? saved.customOrder : []
      };
    } catch {
      return { ...DEFAULT_TOOLBAR_CONFIG };
    }
  }

  function saveToolbarConfig(cfg) {
    try {
      localStorage.setItem(TOOLBAR_STORAGE_KEY, JSON.stringify(cfg));
    } catch (e) {
      console.warn('Oligochrome Grease toolbar: failed to save config', e);
    }
  }

  function mountToolbar(editorContainer) {
    if (!editorContainer || editorContainer.dataset.ogToolbarMounted) return;
    editorContainer.dataset.ogToolbarMounted = '1';

    let config = loadToolbarConfig();
    const tabContent = editorContainer.closest('[name^="tabview_content"]') || editorContainer.parentElement;
    const menuContainer =
      tabContent.querySelector('.editor_menu, .menu, .head_menu, .toolbar') ||
      editorContainer.previousElementSibling;

    const toolbar = document.createElement('div');
    toolbar.className = 'og-quick-toolbar';
    toolbar.setAttribute('role', 'toolbar');
    toolbar.setAttribute('aria-label', 'Oligochrome Grease Quick Toolbar');

    const track = document.createElement('div');
    track.className = 'og-toolbar-track';

    const controls = document.createElement('div');
    controls.className = 'og-toolbar-controls';

    const overflowBtn = document.createElement('button');
    overflowBtn.type = 'button';
    overflowBtn.className = 'og-tb-btn';
    overflowBtn.title = 'More actions';
    overflowBtn.innerHTML = ICONS.chevronDown;
    overflowBtn.hidden = true;

    const overflowPopover = document.createElement('div');
    overflowPopover.className = 'og-popover og-overflow-list';
    overflowPopover.hidden = true;

    const settingsBtn = document.createElement('button');
    settingsBtn.type = 'button';
    settingsBtn.className = 'og-tb-btn';
    settingsBtn.title = 'Customize Quick Toolbar';
    settingsBtn.innerHTML = ICONS.settings;

    const settingsPopover = document.createElement('div');
    settingsPopover.className = 'og-popover';
    settingsPopover.hidden = true;

    const restorePill = document.createElement('button');
    restorePill.type = 'button';
    restorePill.className = 'og-restore-toolbar-pill';
    restorePill.textContent = 'Show Quick Toolbar';
    restorePill.hidden = true;
    document.body.appendChild(restorePill);

    controls.append(overflowBtn, settingsBtn);
    toolbar.append(track, controls, overflowPopover, settingsPopover);
    editorContainer.parentNode.insertBefore(toolbar, editorContainer);

    let discoveredItems = [];

    function discoverMenuItems() {
      const items = [];
      const seen = new Set();

      if (menuContainer) {
        const candidates = menuContainer.querySelectorAll(
          'button, input[type="button"], a, .clickable, [role="menuitem"]'
        );
        candidates.forEach((el, idx) => {
          const label = (el.value || el.textContent || el.title || '').trim();
          if (!label || seen.has(label)) return;
          seen.add(label);
          const id = `menu_${idx}_${label.toLowerCase().replace(/[^a-z0-9]+/g, '_')}`;
          items.push({
            id,
            label,
            title: el.title || label,
            icon: matchIcon(label, el.id || el.className),
            isSave: /save/i.test(label) && !/close/i.test(label),
            action: () => el.click()
          });
        });
      }

      const cmWrapper = editorContainer.querySelector('.CodeMirror');
      const cm = cmWrapper && cmWrapper.CodeMirror;
      if (cm) {
        const extraCommands = [
          { id: 'cmd_undo', label: 'Undo (Ctrl+Z)', cmd: 'undo' },
          { id: 'cmd_redo', label: 'Redo (Ctrl+Y)', cmd: 'redo' },
          { id: 'cmd_find', label: 'Find (Ctrl+F)', cmd: 'find' },
          { id: 'cmd_replace', label: 'Replace (Ctrl+R)', cmd: 'replace' },
          { id: 'cmd_jump', label: 'Jump to Line (Ctrl+J)', cmd: 'jump' },
          { id: 'cmd_format', label: 'Format / Reindent', cmd: 'reindentall' },
          { id: 'cmd_comment', label: 'Toggle Comment', cmd: 'toggleCommentIndented' },
          { id: 'cmd_fold', label: 'Fold All', cmd: 'foldAll' },
          { id: 'cmd_unfold', label: 'Unfold All', cmd: 'unfoldAll' },
          { id: 'cmd_lint', label: 'Syntax Check', cmd: 'performLint' },
          { id: 'cmd_theme', label: 'Next Editor Theme', cmd: 'nextTheme' }
        ];
        extraCommands.forEach((entry) => {
          const shortLabel = entry.label.replace(/\s*\([^)]*\)/, '');
          if (!seen.has(shortLabel)) {
            seen.add(shortLabel);
            items.push({
              id: entry.id,
              label: shortLabel,
              title: entry.label,
              icon: matchIcon(shortLabel, entry.cmd),
              action: () => {
                if (entry.cmd === 'performLint' && cm.performLint) cm.performLint(true);
                else cm.execCommand(entry.cmd);
                cm.focus();
              }
            });
          }
        });

        cm.on('change', () => {
          const dirty = !cm.isClean();
          toolbar.querySelectorAll('[data-is-save="1"]').forEach((btn) => {
            btn.classList.toggle('og-dirty', dirty);
          });
        });
      }

      if (config.customOrder.length) {
        const orderMap = new Map(config.customOrder.map((id, i) => [id, i]));
        items.sort((a, b) => {
          const ia = orderMap.has(a.id) ? orderMap.get(a.id) : 9999;
          const ib = orderMap.has(b.id) ? orderMap.get(b.id) : 9999;
          return ia - ib;
        });
      }

      discoveredItems = items;
    }

    function createButtonElement(item) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'og-tb-btn';
      btn.dataset.itemId = item.id;
      if (item.isSave) btn.dataset.isSave = '1';
      btn.title = item.title;
      btn.innerHTML = `${item.icon}<span class="og-tb-label"></span>`;
      btn.querySelector('.og-tb-label').textContent = item.label;
      btn.style.fontSize = `${(12 * config.iconScale).toFixed(1)}px`;
      btn.addEventListener('click', (e) => {
        e.preventDefault();
        overflowPopover.hidden = true;
        item.action();
      });
      return btn;
    }

    function applyLayoutAndOverflow() {
      toolbar.hidden = !config.enabled;
      restorePill.hidden = config.enabled;
      if (!config.enabled) return;

      toolbar.classList.remove(
        'label-icon-only', 'label-side', 'label-below',
        'overflow-wrap', 'overflow-dropdown', 'overflow-collapse-text',
        'force-icon-only'
      );
      toolbar.classList.add(`label-${config.labelMode}`, `overflow-${config.overflowMode}`);

      overflowPopover.innerHTML = '';
      overflowBtn.hidden = true;
      Array.from(track.children).forEach((el) => {
        el.style.display = '';
      });

      if (config.overflowMode === 'wrap') return;

      if (config.overflowMode === 'collapse-text') {
        if (track.scrollWidth > track.clientWidth + 1) {
          toolbar.classList.add('force-icon-only');
        }
      }

      if (config.overflowMode === 'dropdown' || track.scrollWidth > track.clientWidth + 1) {
        const buttons = Array.from(track.querySelectorAll('.og-tb-btn'));
        let hasOverflow = false;
        buttons.forEach((btn) => {
          if (btn.offsetLeft + btn.offsetWidth > track.clientWidth) {
            btn.style.display = 'none';
            const item = discoveredItems.find((i) => i.id === btn.dataset.itemId);
            if (item) {
              overflowPopover.appendChild(createButtonElement(item));
              hasOverflow = true;
            }
          }
        });
        overflowBtn.hidden = !hasOverflow;
      }
    }

    function renderButtons() {
      track.innerHTML = '';
      let visibleCount = 0;
      discoveredItems.forEach((item) => {
        if (config.hiddenItems[item.id]) return;
        if (config.showSeparators && visibleCount > 0 && visibleCount % 4 === 0) {
          const sep = document.createElement('span');
          sep.className = 'og-tb-separator';
          track.appendChild(sep);
        }
        track.appendChild(createButtonElement(item));
        visibleCount++;
      });
      applyLayoutAndOverflow();
    }

    function renderSettings() {
      settingsPopover.innerHTML = `
        <div class="og-settings-group">
          <span class="og-settings-title">Oligochrome Grease Toolbar Settings</span>
          <label class="og-settings-row">
            <span>Enable Quick Toolbar</span>
            <input type="checkbox" id="og-cfg-enabled" ${config.enabled ? 'checked' : ''}>
          </label>
          <div class="og-settings-row">
            <span>Button Labels</span>
            <select id="og-cfg-label">
              <option value="icon-only" ${config.labelMode === 'icon-only' ? 'selected' : ''}>Icon Only (Hover Name)</option>
              <option value="side" ${config.labelMode === 'side' ? 'selected' : ''}>Text Beside Icon</option>
              <option value="below" ${config.labelMode === 'below' ? 'selected' : ''}>Text Below Icon</option>
            </select>
          </div>
          <div class="og-settings-row">
            <span>When Toolbar Full</span>
            <select id="og-cfg-overflow">
              <option value="wrap" ${config.overflowMode === 'wrap' ? 'selected' : ''}>Additional Toolbar Lines</option>
              <option value="dropdown" ${config.overflowMode === 'dropdown' ? 'selected' : ''}>Dropdown Arrow Menu</option>
              <option value="collapse-text" ${config.overflowMode === 'collapse-text' ? 'selected' : ''}>Collapse to Icons Only</option>
            </select>
          </div>
          <div class="og-settings-row">
            <span>Icon Scale (${Math.round(config.iconScale * 100)}%)</span>
            <input type="range" id="og-cfg-scale" min="0.8" max="1.5" step="0.1" value="${config.iconScale}">
          </div>
          <label class="og-settings-row">
            <span>Group Separators</span>
            <input type="checkbox" id="og-cfg-sep" ${config.showSeparators ? 'checked' : ''}>
          </label>
        </div>
        <div class="og-settings-group">
          <span class="og-settings-title">Visible Buttons &amp; Order</span>
          <div class="og-items-checklist" id="og-cfg-items"></div>
        </div>
      `;

      const list = settingsPopover.querySelector('#og-cfg-items');
      discoveredItems.forEach((item, idx) => {
        const row = document.createElement('div');
        row.className = 'og-check-item';
        const checked = !config.hiddenItems[item.id];
        row.innerHTML = `
          <label class="og-check-left" title="${item.title}">
            <input type="checkbox" data-id="${item.id}" ${checked ? 'checked' : ''}>
            <span>${item.label}</span>
          </label>
          <span class="og-order-btns">
            <button type="button" data-dir="-1" title="Move Up">&#9650;</button>
            <button type="button" data-dir="1" title="Move Down">&#9660;</button>
          </span>
        `;
        row.querySelector('input').addEventListener('change', (e) => {
          if (e.target.checked) delete config.hiddenItems[item.id];
          else config.hiddenItems[item.id] = true;
          saveToolbarConfig(config);
          renderButtons();
        });
        row.querySelectorAll('.og-order-btns button').forEach((btn) => {
          btn.addEventListener('click', (e) => {
            e.stopPropagation();
            const dir = Number(btn.dataset.dir);
            const targetIdx = idx + dir;
            if (targetIdx < 0 || targetIdx >= discoveredItems.length) return;
            const [moved] = discoveredItems.splice(idx, 1);
            discoveredItems.splice(targetIdx, 0, moved);
            config.customOrder = discoveredItems.map((i) => i.id);
            saveToolbarConfig(config);
            renderButtons();
            renderSettings();
          });
        });
        list.appendChild(row);
      });

      settingsPopover.querySelector('#og-cfg-enabled').addEventListener('change', (e) => {
        config.enabled = e.target.checked;
        saveToolbarConfig(config);
        applyLayoutAndOverflow();
      });
      settingsPopover.querySelector('#og-cfg-label').addEventListener('change', (e) => {
        config.labelMode = e.target.value;
        saveToolbarConfig(config);
        applyLayoutAndOverflow();
      });
      settingsPopover.querySelector('#og-cfg-overflow').addEventListener('change', (e) => {
        config.overflowMode = e.target.value;
        saveToolbarConfig(config);
        applyLayoutAndOverflow();
      });
      settingsPopover.querySelector('#og-cfg-scale').addEventListener('input', (e) => {
        config.iconScale = parseFloat(e.target.value) || 1.0;
        saveToolbarConfig(config);
        renderButtons();
      });
      settingsPopover.querySelector('#og-cfg-sep').addEventListener('change', (e) => {
        config.showSeparators = e.target.checked;
        saveToolbarConfig(config);
        renderButtons();
      });
    }

    overflowBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      settingsPopover.hidden = true;
      overflowPopover.hidden = !overflowPopover.hidden;
    });

    settingsBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      overflowPopover.hidden = true;
      if (settingsPopover.hidden) renderSettings();
      settingsPopover.hidden = !settingsPopover.hidden;
    });

    restorePill.addEventListener('click', () => {
      config.enabled = true;
      saveToolbarConfig(config);
      applyLayoutAndOverflow();
    });

    document.addEventListener('click', (e) => {
      if (!toolbar.contains(e.target)) {
        overflowPopover.hidden = true;
        settingsPopover.hidden = true;
      }
    });

    const resizeObserver = new ResizeObserver(() => applyLayoutAndOverflow());
    resizeObserver.observe(toolbar);

    discoverMenuItems();
    renderButtons();
  }

  // =========================================================================
  // Disable External Cloud Sync APIs in Settings UI (Keep Local Repo Sync)
  // =========================================================================

  function hideExternalCloudSyncOptions() {
    if (!location.pathname.endsWith('options.html')) return;
    // Hide external OAuth sync providers (Google Drive, Dropbox, OneDrive, Yandex)
    document.querySelectorAll('select option').forEach((opt) => {
      const val = (opt.value || '').toLowerCase();
      const txt = (opt.textContent || '').toLowerCase();
      if (
        ['drive', 'gdrive', 'dropbox', 'onedrive', 'yandex', 'pastebin', 'chromesync'].some(
          (k) => val.includes(k) || txt.includes(k)
        )
      ) {
        opt.disabled = true;
        opt.hidden = true;
      }
    });
    // Hide external cloud sync containers by key/id
    document.querySelectorAll('[id*="sync_enabled"], [id*="sync_type"], [id*="gd_config"], [id*="db_config"], [id*="od_config"], [id*="ya_config"]').forEach((el) => {
      const row = el.closest('tr, .setting_row, div');
      if (row && !row.dataset.ogCloudHidden) {
        row.dataset.ogCloudHidden = '1';
        row.style.display = 'none';
      }
    });
  }

  // =========================================================================
  // Empty-State Onboarding & Local Server Sync UI (127.0.0.1:8765 -> 8766)
  // =========================================================================

  function computeLineDiff(oldText, newText) {
    const oldLines = (oldText || '').split(/\r?\n/);
    const newLines = (newText || '').split(/\r?\n/);
    const result = [];
    let i = 0;
    let j = 0;
    while (i < oldLines.length || j < newLines.length) {
      if (i < oldLines.length && j < newLines.length && oldLines[i] === newLines[j]) {
        result.push({ type: 'ctx', text: '  ' + oldLines[i] });
        i++;
        j++;
      } else {
        let foundInNew = -1;
        let foundInOld = -1;
        for (let k = 1; k <= 12; k++) {
          if (foundInNew === -1 && j + k < newLines.length && oldLines[i] === newLines[j + k]) foundInNew = j + k;
          if (foundInOld === -1 && i + k < oldLines.length && oldLines[i + k] === newLines[j]) foundInOld = i + k;
        }
        if (foundInNew !== -1 && (foundInOld === -1 || foundInNew - j <= foundInOld - i)) {
          while (j < foundInNew) result.push({ type: 'add', text: '+ ' + newLines[j++] });
        } else if (foundInOld !== -1) {
          while (i < foundInOld) result.push({ type: 'del', text: '- ' + oldLines[i++] });
        } else {
          if (i < oldLines.length) result.push({ type: 'del', text: '- ' + oldLines[i++] });
          if (j < newLines.length) result.push({ type: 'add', text: '+ ' + newLines[j++] });
        }
      }
    }
    return result;
  }

  function showOnboardingModal() {
    if (document.getElementById('og-onboarding-modal')) return;
    if (sessionStorage.getItem('og_onboarding_dismissed') === '1') return;

    const backdrop = document.createElement('div');
    backdrop.id = 'og-onboarding-modal';
    backdrop.className = 'og-modal-backdrop';
    backdrop.innerHTML = `
      <div class="og-modal-card">
        <div class="og-modal-header">
          <span>Welcome to Oligochrome Grease — Get Started</span>
          <button type="button" class="og-btn-secondary" id="og-ob-close">Skip</button>
        </div>
        <div class="og-modal-body">
          <p>No userscripts are currently installed. Import your existing scripts from Tampermonkey, Greasemonkey, or Violentmonkey, or load from your local repository:</p>
          <div class="og-action-grid">
            <button type="button" class="og-action-card" id="og-ob-import-file">
              <strong>Import Backup (.zip / .json / .user.js)</strong>
              <p style="margin:6px 0 0;opacity:0.8;font-size:12px;">Import an exported archive or script files from Tampermonkey, Greasemonkey, or Violentmonkey.</p>
            </button>
            <button type="button" class="og-action-card" id="og-ob-import-url">
              <strong>Import from Local Server / URL</strong>
              <p style="margin:6px 0 0;opacity:0.8;font-size:12px;">Fetch scripts directly from a URL or local repository (127.0.0.1:8765 / 8766).</p>
            </button>
            <button type="button" class="og-action-card" id="og-ob-new-script">
              <strong>Create New Userscript</strong>
              <p style="margin:6px 0 0;opacity:0.8;font-size:12px;">Open the Oligochrome Grease editor with the Quick-Action Toolbar.</p>
            </button>
          </div>
          <input type="file" id="og-ob-file-input" multiple accept=".zip,.json,.js" hidden>
        </div>
      </div>
    `;
    document.body.appendChild(backdrop);

    const closeModal = () => {
      sessionStorage.setItem('og_onboarding_dismissed', '1');
      backdrop.remove();
    };

    backdrop.querySelector('#og-ob-close').addEventListener('click', closeModal);
    backdrop.querySelector('#og-ob-import-file').addEventListener('click', () => {
      backdrop.querySelector('#og-ob-file-input').click();
    });

    backdrop.querySelector('#og-ob-file-input').addEventListener('change', async (e) => {
      const files = Array.from(e.target.files || []);
      if (!files.length) return;
      for (const file of files) {
        const text = await file.text();
        if (file.name.endsWith('.user.js') || file.name.endsWith('.js')) {
          chrome.runtime.sendMessage({ method: 'saveScript', code: text, new_script: true, reload: true });
        } else {
          chrome.runtime.sendMessage({ method: 'importEx', data: text, json: file.name.endsWith('.json'), reload: true });
        }
      }
      closeModal();
      setTimeout(() => location.reload(), 600);
    });

    backdrop.querySelector('#og-ob-import-url').addEventListener('click', () => {
      const url = prompt('Enter userscript or backup URL:', 'http://127.0.0.1:8765/');
      if (url) {
        chrome.runtime.sendMessage({ method: 'importEx', url, reload: true });
        closeModal();
        setTimeout(() => location.reload(), 800);
      }
    });

    backdrop.querySelector('#og-ob-new-script').addEventListener('click', () => {
      closeModal();
      const newTab = document.querySelector('[tvid="new-user-script"]');
      if (newTab) newTab.click();
    });
  }

  function showDiffConfirmModal(proposal) {
    return new Promise((resolve) => {
      const backdrop = document.createElement('div');
      backdrop.className = 'og-modal-backdrop';
      const diffLines = computeLineDiff(proposal.remoteCode, proposal.localCode);
      const diffHtml = diffLines
        .map((line) => {
          const esc = line.text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
          const cls = line.type === 'add' ? 'og-diff-add' : line.type === 'del' ? 'og-diff-del' : 'og-diff-ctx';
          return `<span class="${cls}">${esc || ' '}</span>`;
        })
        .join('');

      backdrop.innerHTML = `
        <div class="og-modal-card">
          <div class="og-modal-header">
            <span>Push Local Update to Server: ${proposal.name}</span>
            <span>Installed v${proposal.localVersion} &gt; Server v${proposal.remoteVersion}</span>
          </div>
          <div class="og-modal-body">
            <div><strong>Target Upload URL:</strong> <code>${proposal.uploadUrl}</code></div>
            <div><strong>Update / Download URL:</strong> <code>${proposal.updateUrl}</code></div>
            <p style="margin:8px 0 4px;">Review differences (<code>-</code> server file, <code>+</code> installed version):</p>
            <div class="og-diff-box">${diffHtml}</div>
          </div>
          <div class="og-modal-footer">
            <button type="button" class="og-btn-secondary" id="og-diff-skip">Skip</button>
            <button type="button" class="og-btn-primary" id="og-diff-confirm">Overwrite Server File &amp; Update URLs</button>
          </div>
        </div>
      `;
      document.body.appendChild(backdrop);

      backdrop.querySelector('#og-diff-skip').addEventListener('click', () => {
        backdrop.remove();
        resolve(false);
      });
      backdrop.querySelector('#og-diff-confirm').addEventListener('click', () => {
        backdrop.remove();
        resolve(true);
      });
    });
  }

  async function processLocalSyncProposals(proposals) {
    if (!Array.isArray(proposals) || !proposals.length) return;
    for (const proposal of proposals) {
      const confirmed = await showDiffConfirmModal(proposal);
      if (confirmed) {
        await new Promise((res) => {
          chrome.runtime.sendMessage({ method: 'ogConfirmPushScript', proposal }, () => res());
        });
      }
    }
  }

  function injectLocalSyncControls() {
    if (!location.pathname.endsWith('options.html')) return;
    if (document.getElementById('og-local-sync-controls')) return;

    const host = document.querySelector('#main_options, .tv_contents, body');
    if (!host) return;

    const bar = document.createElement('div');
    bar.id = 'og-local-sync-controls';
    bar.className = 'og-local-sync-bar';
    bar.innerHTML = `
      <div class="og-local-sync-group">
        <strong>Oligochrome Grease Local Repo Sync (127.0.0.1:8765 &rarr; 8766):</strong>
        <label><input type="checkbox" id="og-opt-auto-push"> Auto-check newer local versions</label>
        <label><input type="checkbox" id="og-opt-auto-publish"> Auto-publish scripts missing URLs</label>
      </div>
      <div class="og-local-sync-group">
        <button type="button" class="og-btn-secondary" id="og-btn-check-push">Check &amp; Push Newer Versions</button>
        <button type="button" class="og-btn-secondary" id="og-btn-publish-missing">Publish Scripts Missing URLs</button>
      </div>
    `;
    host.insertBefore(bar, host.firstChild);

    chrome.storage.local.get(['og_auto_push_enabled', 'og_auto_publish_enabled'], (res) => {
      bar.querySelector('#og-opt-auto-push').checked = res.og_auto_push_enabled !== false;
      bar.querySelector('#og-opt-auto-publish').checked = res.og_auto_publish_enabled !== false;
    });

    bar.querySelector('#og-opt-auto-push').addEventListener('change', (e) => {
      chrome.storage.local.set({ og_auto_push_enabled: e.target.checked });
    });
    bar.querySelector('#og-opt-auto-publish').addEventListener('change', (e) => {
      chrome.storage.local.set({ og_auto_publish_enabled: e.target.checked });
    });

    bar.querySelector('#og-btn-check-push').addEventListener('click', () => {
      chrome.runtime.sendMessage({ method: 'ogRunLocalVersionAudit', manual: true }, (resp) => {
        if (resp && resp.proposals && resp.proposals.length) {
          processLocalSyncProposals(resp.proposals);
        } else {
          alert('Oligochrome Grease: All scripts with 127.0.0.1:8765 updateURLs are up to date.');
        }
      });
    });

    bar.querySelector('#og-btn-publish-missing').addEventListener('click', () => {
      chrome.runtime.sendMessage({ method: 'ogRunMissingUrlPublish', manual: true }, (resp) => {
        const count = (resp && resp.publishedCount) || 0;
        alert(`Oligochrome Grease: Published ${count} script(s) missing downloadURL/updateURL to http://127.0.0.1:8766/.`);
      });
    });
  }

  function checkEmptyStateAndSync() {
    if (!location.pathname.endsWith('options.html')) return;
    chrome.runtime.sendMessage({ method: 'ogGetStartupState' }, (resp) => {
      if (!resp) return;
      if (resp.scriptCount === 0) showOnboardingModal();
      if (resp.proposals && resp.proposals.length) processLocalSyncProposals(resp.proposals);
    });
  }

  const domObserver = new MutationObserver(() => {
    document.querySelectorAll('.CodeMirror-editor').forEach(mountToolbar);
    injectLocalSyncControls();
    hideExternalCloudSyncOptions();
  });

  function init() {
    document.querySelectorAll('.CodeMirror-editor').forEach(mountToolbar);
    injectLocalSyncControls();
    hideExternalCloudSyncOptions();
    checkEmptyStateAndSync();
    if (document.body) {
      domObserver.observe(document.body, { childList: true, subtree: true });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
"""

BG_LOCAL_SYNC_MODULE = """
/* === Oligochrome Grease Local Repo Sync & Version Push Engine === */
(() => {
  'use strict';
  const READ_BASE = 'http://127.0.0.1:8765/';
  const WRITE_BASE = 'http://127.0.0.1:8766/';
  const ALARM_NAME = 'og_local_repo_sync_alarm';

  function compareSemver(vA, vB) {
    const a = String(vA || '0').split(/[^0-9A-Za-z]+/).filter(Boolean);
    const b = String(vB || '0').split(/[^0-9A-Za-z]+/).filter(Boolean);
    const len = Math.max(a.length, b.length);
    for (let i = 0; i < len; i++) {
      const p1 = a[i] || '0';
      const p2 = b[i] || '0';
      const n1 = Number(p1);
      const n2 = Number(p2);
      if (!Number.isNaN(n1) && !Number.isNaN(n2)) {
        if (n1 > n2) return 1;
        if (n1 < n2) return -1;
      } else {
        if (p1 > p2) return 1;
        if (p1 < p2) return -1;
      }
    }
    return 0;
  }

  function extractHeaderTag(code, tag) {
    const m = code.match(new RegExp(`^\\s*//\\s*@${tag}\\s+(.+)$`, 'm'));
    return m ? m[1].trim() : '';
  }

  function ensureHeaderUrls(code, updateUrl, downloadUrl) {
    let out = code;
    const hasUpdate = /^\\s*\\/\\/\\s*@updateURL\\b/m.test(out);
    const hasDownload = /^\\s*\\/\\/\\s*@downloadURL\\b/m.test(out);
    const linesToInsert = [];
    if (!hasUpdate && updateUrl) linesToInsert.push(`// @updateURL    ${updateUrl}`);
    if (!hasDownload && downloadUrl) linesToInsert.push(`// @downloadURL  ${downloadUrl}`);
    if (linesToInsert.length) {
      out = out.replace(/^(\\s*\\/\\/\\s*==\\/UserScript==)/m, `${linesToInsert.join('\\n')}\\n$1`);
    }
    return out;
  }

  function slugifyFileName(name) {
    return (name || 'unnamed_script')
      .replace(/[^a-zA-Z0-9._-]+/g, '_')
      .replace(/^_+|_+$/g, '') + '.user.js';
  }

  async function getAllInstalledScripts() {
    const all = await chrome.storage.local.get(null);
    const scripts = [];
    for (const [k, v] of Object.entries(all)) {
      if (k.startsWith('!extdb.@meta#')) {
        const uuid = k.slice('!extdb.@meta#'.length);
        const meta = v && v.value ? v.value : v;
        const srcEntry = all[`!extdb.@source#${uuid}`];
        const code = srcEntry && srcEntry.value ? srcEntry.value : (srcEntry || meta.textContent || '');
        if (meta && !meta.deleted && typeof code === 'string') {
          scripts.push({ uuid, meta, code });
        }
      }
    }
    return scripts;
  }

  async function detectExistingRepoFolder(scripts) {
    for (const s of scripts) {
      const u = s.meta.updateURL || s.meta.downloadURL || extractHeaderTag(s.code, 'updateURL');
      if (u && u.startsWith(READ_BASE)) {
        const rel = u.slice(READ_BASE.length);
        const parts = rel.split('/');
        if (parts.length > 1) {
          parts.pop();
          return parts.join('/') + '/';
        }
      }
    }
    return 'scripts/';
  }

  async function runLocalVersionAudit() {
    const scripts = await getAllInstalledScripts();
    const proposals = [];
    for (const s of scripts) {
      const rawUpdate = s.meta.updateURL || extractHeaderTag(s.code, 'updateURL');
      if (!rawUpdate || !rawUpdate.startsWith(READ_BASE)) continue;
      const uploadUrl = WRITE_BASE + rawUpdate.slice(READ_BASE.length);
      try {
        const resp = await fetch(rawUpdate, { cache: 'no-store' });
        if (!resp.ok) continue;
        const remoteCode = await resp.text();
        const remoteVer = extractHeaderTag(remoteCode, 'version') || '0';
        const localVer = s.meta.version || extractHeaderTag(s.code, 'version') || '0';
        if (compareSemver(localVer, remoteVer) > 0) {
          const updatedLocalCode = ensureHeaderUrls(s.code, rawUpdate, s.meta.downloadURL || rawUpdate);
          proposals.push({
            uuid: s.uuid,
            name: s.meta.name || 'Userscript',
            localVersion: localVer,
            remoteVersion: remoteVer,
            updateUrl: rawUpdate,
            uploadUrl,
            localCode: updatedLocalCode,
            remoteCode
          });
        }
      } catch (e) {
        console.warn('Oligochrome Grease local audit fetch error:', rawUpdate, e);
      }
    }
    await chrome.storage.local.set({ og_pending_proposals: proposals });
    return proposals;
  }

  async function confirmPushScript(proposal) {
    const putResp = await fetch(proposal.uploadUrl, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/javascript; charset=utf-8' },
      body: proposal.localCode
    });
    if (!putResp.ok) {
      throw new Error(`Server returned HTTP ${putResp.status} for ${proposal.uploadUrl}`);
    }
    const metaKey = `!extdb.@meta#${proposal.uuid}`;
    const srcKey = `!extdb.@source#${proposal.uuid}`;
    const stored = await chrome.storage.local.get([metaKey, srcKey, 'og_pending_proposals']);
    if (stored[metaKey]) {
      const entry = stored[metaKey];
      const meta = entry.value || entry;
      meta.updateURL = proposal.updateUrl;
      meta.downloadURL = proposal.updateUrl;
      await chrome.storage.local.set({ [metaKey]: entry });
    }
    if (stored[srcKey]) {
      const sEntry = stored[srcKey];
      if (typeof sEntry === 'object' && 'value' in sEntry) sEntry.value = proposal.localCode;
      await chrome.storage.local.set({ [srcKey]: typeof sEntry === 'object' ? sEntry : proposal.localCode });
    }
    const remaining = (stored.og_pending_proposals || []).filter((p) => p.uuid !== proposal.uuid);
    await chrome.storage.local.set({ og_pending_proposals: remaining });
  }

  async function runMissingUrlPublish() {
    const scripts = await getAllInstalledScripts();
    const folder = await detectExistingRepoFolder(scripts);
    let publishedCount = 0;

    for (const s of scripts) {
      const hasUpdate = !!(s.meta.updateURL || extractHeaderTag(s.code, 'updateURL'));
      const hasDownload = !!(s.meta.downloadURL || extractHeaderTag(s.code, 'downloadURL'));
      if (hasUpdate || hasDownload) continue;

      const fileName = slugifyFileName(s.meta.name);
      const readUrl = `${READ_BASE}${folder}${fileName}`;
      const writeUrl = `${WRITE_BASE}${folder}${fileName}`;
      const patchedCode = ensureHeaderUrls(s.code, readUrl, readUrl);

      try {
        const res = await fetch(writeUrl, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/javascript; charset=utf-8' },
          body: patchedCode
        });
        if (res.ok) {
          const metaKey = `!extdb.@meta#${s.uuid}`;
          const srcKey = `!extdb.@source#${s.uuid}`;
          const stored = await chrome.storage.local.get([metaKey, srcKey]);
          if (stored[metaKey]) {
            const entry = stored[metaKey];
            const meta = entry.value || entry;
            meta.updateURL = readUrl;
            meta.downloadURL = readUrl;
            await chrome.storage.local.set({ [metaKey]: entry });
          }
          if (stored[srcKey]) {
            const sEntry = stored[srcKey];
            if (typeof sEntry === 'object' && 'value' in sEntry) sEntry.value = patchedCode;
            await chrome.storage.local.set({ [srcKey]: typeof sEntry === 'object' ? sEntry : patchedCode });
          }
          publishedCount++;
        }
      } catch (e) {
        console.warn('Oligochrome Grease publish missing URL error:', writeUrl, e);
      }
    }
    return publishedCount;
  }

  async function runScheduledMaintenance() {
    const cfg = await chrome.storage.local.get(['og_auto_push_enabled', 'og_auto_publish_enabled']);
    if (cfg.og_auto_push_enabled !== false) await runLocalVersionAudit();
    if (cfg.og_auto_publish_enabled !== false) await runMissingUrlPublish();
  }

  chrome.alarms.create(ALARM_NAME, { periodInMinutes: 60 });
  chrome.alarms.onAlarm.addListener((alarm) => {
    if (alarm.name === ALARM_NAME) runScheduledMaintenance();
  });

  chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
    if (!msg || !msg.method) return;
    if (msg.method === 'ogGetStartupState') {
      (async () => {
        const scripts = await getAllInstalledScripts();
        const stored = await chrome.storage.local.get(['og_pending_proposals']);
        sendResponse({
          scriptCount: scripts.length,
          proposals: stored.og_pending_proposals || []
        });
      })();
      return true;
    }
    if (msg.method === 'ogRunLocalVersionAudit') {
      runLocalVersionAudit().then((proposals) => sendResponse({ proposals }));
      return true;
    }
    if (msg.method === 'ogConfirmPushScript') {
      confirmPushScript(msg.proposal)
        .then(() => sendResponse({ ok: true }))
        .catch((err) => sendResponse({ ok: false, error: err.message }));
      return true;
    }
    if (msg.method === 'ogRunMissingUrlPublish') {
      runMissingUrlPublish().then((publishedCount) => sendResponse({ publishedCount }));
      return true;
    }
  });
})();
"""


def cleanup_legacy_files():
    meta_dir = ROOT / "_metadata"
    if meta_dir.exists() and meta_dir.is_dir():
        shutil.rmtree(meta_dir)
    for old_file in (
        "ag-blacklist.json", "ag-bug.html", "ag-changelog.html",
        "ag-contrib.html", "ag-faq.html", "ag-installed.html",
        "ag-toolbar.css", "ag-toolbar.js",
    ):
        p = ROOT / old_file
        if p.exists():
            p.unlink()
    print("[OK] Cleaned up _metadata/ and previous ag-* files")


def patch_manifest():
    manifest_path = ROOT / "manifest.json"
    if not manifest_path.exists():
        print("[WARN] manifest.json not found in current directory!")
        return

    data = json.loads(manifest_path.read_text(encoding="utf-8"))

    for field in ("name", "short_name", "description"):
        if field in data and isinstance(data[field], str):
            data[field] = re.sub(
                r"(?:Tamper\s*Monkey|Alcool\s*Grease)",
                "Oligochrome Grease",
                data[field],
                flags=re.IGNORECASE,
            )

    data["author"] = "Oligochrome"

    for store_key in ("update_url", "key", "oauth2"):
        data.pop(store_key, None)

    # Remove MV2-only permissions and identity permission (since external cloud sync is disabled)
    disallowed_perms = {
        "webRequestBlocking",
        "chrome://favicon/",
        "chrome://favicon/*",
        "identity",
    }
    for perm_key in ("permissions", "optional_permissions", "host_permissions"):
        if perm_key in data and isinstance(data[perm_key], list):
            data[perm_key] = [p for p in data[perm_key] if p not in disallowed_perms]

    perms = data.setdefault("permissions", [])
    for needed_perm in ("alarms", "storage"):
        if needed_perm not in perms:
            perms.append(needed_perm)

    hosts = data.setdefault("host_permissions", [])
    for local_host in ("http://127.0.0.1:8765/*", "http://127.0.0.1:8766/*"):
        if local_host not in hosts:
            hosts.append(local_host)

    # Expose offline pages in web_accessible_resources
    war = data.setdefault("web_accessible_resources", [])
    offline_pages = list(OFFLINE_FILES.keys())
    if war and isinstance(war[0], dict):
        res_list = [r for r in war[0].get("resources", []) if not r.startswith("ag-")]
        for page in offline_pages:
            if page not in res_list:
                res_list.append(page)
        war[0]["resources"] = res_list
    else:
        war.append({"resources": offline_pages, "matches": ["<all_urls>"]})

    manifest_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("[OK] Patched manifest.json (Oligochrome Grease, author: Oligochrome, external OAuth disabled)")


def patch_license():
    lic_path = ROOT / "LICENSE"
    if lic_path.exists():
        lic_path.write_text("Copyright 2026 Oligochrome. All rights reserved.\n", encoding="utf-8")
        print("[OK] Updated LICENSE")


def patch_locales():
    locales_dir = ROOT / "_locales"
    if not locales_dir.exists():
        return

    count = 0
    for msg_file in locales_dir.glob("*/messages.json"):
        raw = msg_file.read_text(encoding="utf-8")
        updated = re.sub(r"(?:Tamper\s*Monkey|Alcool\s*Grease)", "Oligochrome Grease", raw, flags=re.IGNORECASE)
        updated = re.sub(r"(?:Jan Biniok|Alcoolemia)", "Oligochrome", updated, flags=re.IGNORECASE)
        updated = re.sub(r"\b(?:TM|AG)\b", "OG", updated)
        if updated != raw:
            msg_file.write_text(updated, encoding="utf-8")
            count += 1
    print(f"[OK] Updated {count} locale files under _locales/")


def patch_code_and_html():
    replacements = [
        # Brand & creator names
        (re.compile(r"(?:Tamper\s*Monkey|Alcool\s*Grease)", re.IGNORECASE), "Oligochrome Grease"),
        (re.compile(r"(?:Jan Biniok|DerJan|Alcoolemia)", re.IGNORECASE), "Oligochrome"),
        # Telemetry & blacklist endpoints -> local offline JSON / disabled
        (re.compile(r"https?://a\.tampermonkey\.net/matomo\.php", re.IGNORECASE), "https://localhost.invalid/matomo.php"),
        (re.compile(r"https?://a\.userscript\.grobilan:8081/matomo\.php", re.IGNORECASE), "https://localhost.invalid/matomo.php"),
        (re.compile(r'(["\'])https?://blacklist\.(?:tampermonkey|alcoolgrease)\.(?:net|com)/get\.php\1', re.IGNORECASE),
         r'chrome.runtime.getURL("og-blacklist.json")'),
        (re.compile(r'chrome\.runtime\.getURL\("ag-blacklist\.json"\)'), 'chrome.runtime.getURL("og-blacklist.json")'),
        # Web pages -> local offline HTML files
        (re.compile(r'(["\'])https?://(?:www\.)?(?:tampermonkey|alcoolgrease)\.(?:net|com)/installed\.php\??\1', re.IGNORECASE),
         r'chrome.runtime.getURL("og-installed.html") + "?"'),
        (re.compile(r'chrome\.runtime\.getURL\("ag-installed\.html"\)'), 'chrome.runtime.getURL("og-installed.html")'),
        (re.compile(r'(["\'])https?://(?:www\.)?(?:tampermonkey|alcoolgrease)\.(?:net|com)/changelog\.php\??\1', re.IGNORECASE),
         r'chrome.runtime.getURL("og-changelog.html") + "?"'),
        (re.compile(r'chrome\.runtime\.getURL\("ag-changelog\.html"\)'), 'chrome.runtime.getURL("og-changelog.html")'),
        (re.compile(r'(["\'])https?://(?:www\.)?(?:tampermonkey|alcoolgrease)\.(?:net|com)/faq\.php(#[^"\']*)?\1', re.IGNORECASE),
         lambda m: f'chrome.runtime.getURL("og-faq.html{m.group(2) or ""}")'),
        (re.compile(r'chrome\.runtime\.getURL\("ag-faq\.html'), 'chrome.runtime.getURL("og-faq.html'),
        (re.compile(r'https?://(?:tmnk|alcoolgrease)\.net/faq(#[^\s"\']*)?', re.IGNORECASE),
         lambda m: f'og-faq.html{m.group(1) or ""}'),
        (re.compile(r'ag-faq\.html'), 'og-faq.html'),
        (re.compile(r'(["\'])https?://(?:www\.)?(?:tampermonkey|alcoolgrease)\.(?:net|com)/bug\1', re.IGNORECASE),
         r'chrome.runtime.getURL("og-bug.html")'),
        (re.compile(r'chrome\.runtime\.getURL\("ag-bug\.html"\)'), 'chrome.runtime.getURL("og-bug.html")'),
        (re.compile(r'(["\'])https?://(?:www\.)?(?:tampermonkey|alcoolgrease)\.(?:net|com)/contrib\.php\?[^"\']*\1', re.IGNORECASE),
         r'chrome.runtime.getURL("og-contrib.html")'),
        (re.compile(r'chrome\.runtime\.getURL\("ag-contrib\.html"\)'), 'chrome.runtime.getURL("og-contrib.html")'),
        # External OAuth & Cloud API endpoints disabled
        (re.compile(r"https?://accounts\.(?:tampermonkey|alcoolgrease)\.net(?:/e/oauth2/v1(?:/auth)?)?", re.IGNORECASE), "https://localhost.invalid"),
        (re.compile(r"https?://(?:www\.)?googleapis\.com/drive/v3[^\s\"'`]*", re.IGNORECASE), "https://localhost.invalid/disabled-sync"),
        (re.compile(r"https?://accounts\.google\.com/o/oauth2/v2/auth", re.IGNORECASE), "https://localhost.invalid/disabled-oauth"),
        (re.compile(r"https?://(?:api|content|notify)\.dropboxapi\.com[^\s\"'`]*", re.IGNORECASE), "https://localhost.invalid/disabled-sync"),
        (re.compile(r"https?://(?:www\.)?dropbox\.com/oauth2/authorize", re.IGNORECASE), "https://localhost.invalid/disabled-oauth"),
        (re.compile(r"https?://api\.onedrive\.com[^\s\"'`]*", re.IGNORECASE), "https://localhost.invalid/disabled-sync"),
        (re.compile(r"https?://login\.live\.com/oauth20_authorize\.srf", re.IGNORECASE), "https://localhost.invalid/disabled-oauth"),
        (re.compile(r"https?://(?:webdav\.yandex\.ru|cloud-api\.yandex\.net|oauth\.yandex\.com)[^\s\"'`]*", re.IGNORECASE), "https://localhost.invalid/disabled-sync"),
        # Remaining external social/creator URLs
        (re.compile(r"https?://(?:www\.)?(?:tampermonkey|alcoolgrease)\.(?:net|com)(?:/[^\s\"'`]*)?", re.IGNORECASE), "about:blank"),
        (re.compile(r"https?://github\.com/derjanb", re.IGNORECASE), "about:blank"),
        (re.compile(r"https?://(?:www\.)?facebook\.com/tampermonkey", re.IGNORECASE), "about:blank"),
        (re.compile(r"https?://(?:www\.)?instagram\.com/der_jan_b/?", re.IGNORECASE), "about:blank"),
        # Internal protocol, headers, folders & sandbox keys
        (re.compile(r"(?:tampermonkey|alcoolgrease)://", re.IGNORECASE), "oligochromegrease://"),
        (re.compile(r'"(?:tampermonkey|alcoolgrease):"', re.IGNORECASE), '"oligochromegrease:"'),
        (re.compile(r"/Programs/(?:Tampermonkey|AlcoolGrease)"), "/Programs/OligochromeGrease"),
        (re.compile(r'root:"(?:Tampermonkey|AlcoolGrease)"'), 'root:"OligochromeGrease"'),
        (re.compile(r"(?:tm|ag)-finalurl", re.IGNORECASE), "og-finalurl"),
        (re.compile(r"(?:tm|ag)-setcookie", re.IGNORECASE), "og-setcookie"),
        (re.compile(r'"(?:tm|ag)_wwywqw"'), '"og_wwywqw"'),
    ]

    target_files = [
        "background.js",
        "extension.js",
        "editor.js",
        "content.js",
        "offscreen.js",
        "page.js",
        "options.html",
        "ask.html",
        "action.html",
        "userscript.html",
    ]

    for fname in target_files:
        fpath = ROOT / fname
        if not fpath.exists():
            continue
        text = fpath.read_text(encoding="utf-8", errors="surrogateescape")
        original = text
        for pattern, repl in replacements:
            text = pattern.sub(repl, text)

        if fname == "background.js":
            # Disable telemetry & external cloud sync by default
            text = text.replace("statistics_enabled:!0", "statistics_enabled:!1")
            text = text.replace("sync_enabled:!0", "sync_enabled:!1")
            # Strip previously appended AlcoolGrease sync module if re-running
            marker = "/* === AlcoolGrease Local Repo Sync & Version Push Engine === */"
            if marker in text:
                text = text.split(marker)[0].rstrip()
            if "Oligochrome Grease Local Repo Sync" not in text:
                text = text + "\n" + BG_LOCAL_SYNC_MODULE

        if text != original:
            fpath.write_text(text, encoding="utf-8", errors="surrogateescape")
            print(f"[OK] Rebranded & patched {fname}")


def install_ui_and_offline_files():
    for name, content in OFFLINE_FILES.items():
        (ROOT / name).write_text(content, encoding="utf-8")

    (ROOT / "og-toolbar.css").write_text(OG_TOOLBAR_CSS, encoding="utf-8")
    (ROOT / "og-toolbar.js").write_text(OG_TOOLBAR_JS, encoding="utf-8")
    print("[OK] Created offline pages (og-*.html, og-blacklist.json) and og-toolbar.{css,js}")

    for html_name in ("options.html", "ask.html", "action.html"):
        html_path = ROOT / html_name
        if not html_path.exists():
            continue
        html = html_path.read_text(encoding="utf-8")
        # Remove old ag-toolbar tags if present
        html = re.sub(r'\s*<link href="ag-toolbar\.css"[^>]*>\s*', "\n", html)
        html = re.sub(r'\s*<script src="ag-toolbar\.js"></script>\s*', "\n", html)
        if "favicon.ico" not in html:
            html = html.replace("<head>", '<head>\n    <link rel="icon" href="favicon.ico" />')
        if html_name in ("options.html", "ask.html") and "og-toolbar.css" not in html:
            html = html.replace(
                "</head>",
                '    <link href="og-toolbar.css" rel="stylesheet" type="text/css" />\n'
                '    <script src="og-toolbar.js"></script>\n'
                "</head>",
            )
        html_path.write_text(html, encoding="utf-8")
        print(f"[OK] Updated HTML head & favicon in {html_name}")


def main():
    if not (ROOT / "manifest.json").exists():
        print("Error: Run this script inside the unpacked extension root folder (containing manifest.json).")
        return

    cleanup_legacy_files()
    generate_icons()
    patch_manifest()
    patch_license()
    patch_locales()
    patch_code_and_html()
    install_ui_and_offline_files()
    print("\nDone! Oligochrome Grease is ready. Reload the extension in chrome://extensions.")


if __name__ == "__main__":
    main()
