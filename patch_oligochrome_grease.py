#!/usr/bin/env python3
"""
Fix i18n key corruption, undefined .replace() in extension.js,
and Extension context invalidated in content.js.
"""

import json
import re
from pathlib import Path

ROOT = Path.cwd()


def fix_locales_preserve_keys():
    """
    Ensure JSON keys in _locales/*/messages.json keep their original English lookup names
    (e.g. Tampermonkey / TM) while the visible 'message' text uses Oligochrome Grease / OG.
    """
    locales_dir = ROOT / "_locales"
    if not locales_dir.exists():
        return

    fixed = 0
    for msg_file in locales_dir.glob("*/messages.json"):
        data = json.loads(msg_file.read_text(encoding="utf-8"))
        new_data = {}
        changed = False
        for key, val in data.items():
            # Restore original lookup keys that were accidentally renamed
            orig_key = key.replace("Oligochrome_Grease", "Tampermonkey").replace("Oligochrome Grease", "Tampermonkey")
            orig_key = re.sub(r"\bOG\b", "TM", orig_key)
            if orig_key != key:
                changed = True
            if isinstance(val, dict) and "message" in val:
                msg = val["message"]
                msg = re.sub(r"(?:Tamper\s*Monkey|Alcool\s*Grease)", "Oligochrome Grease", msg, flags=re.I)
                msg = re.sub(r"(?:Jan Biniok|Alcoolemia)", "Oligochrome", msg, flags=re.I)
                val["message"] = msg
            new_data[orig_key] = val
        if changed:
            msg_file.write_text(json.dumps(new_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            fixed += 1
    print(f"[OK] Restored original lookup keys in {fixed} locale files (kept Oligochrome Grease messages)")


def fix_js_bundles():
    # 1. Fix extension.js: guard undefined string in createGobalHint & restore i18n key lookups
    ext_path = ROOT / "extension.js"
    if ext_path.exists():
        text = ext_path.read_text(encoding="utf-8", errors="surrogateescape")
        # Restore i18n lookup keys inside xt("...") calls
        text = re.sub(
            r'xt\("([^"]*)"\)',
            lambda m: f'xt("{m.group(1).replace("Oligochrome_Grease", "Tampermonkey").replace("Oligochrome Grease", "Tampermonkey")}")',
            text,
        )
        # Guard safeTagsReplace / global hint text against undefined: (e => { const t = ...; return (e || "").replace(...) })
        text = text.replace(
            'w.innerHTML=(e=>{const t=new RegExp(`[${Object.keys(P).map((e=>z(e))).join("")}]`,"g");return e.replace(t,(e=>P[e]||e))})(r)',
            'w.innerHTML=(e=>{const t=new RegExp(`[${Object.keys(P).map((e=>z(e))).join("")}]`,"g");return String(e||"").replace(t,(e=>P[e]||e))})(r)',
        )
        ext_path.write_text(text, encoding="utf-8", errors="surrogateescape")
        print("[OK] Patched extension.js (null-safe global hints & i18n key lookups)")

    # 2. Fix background.js: restore i18n key lookups & fix any broken og-faq.html regex/strings
    bg_path = ROOT / "background.js"
    if bg_path.exists():
        text = bg_path.read_text(encoding="utf-8", errors="surrogateescape")
        text = re.sub(
            r'Qr\.getMessage\("([^"]*)"',
            lambda m: f'Qr.getMessage("{m.group(1).replace("Oligochrome_Grease", "Tampermonkey").replace("Oligochrome Grease", "Tampermonkey")}"',
            text,
        )
        # Fix any malformed replacement around og-faq.html
        text = text.replace('chrome.runtime.getURL("og-faq.html#Q204")', 'chrome.runtime.getURL("og-faq.html") + "#Q204"')
        bg_path.write_text(text, encoding="utf-8", errors="surrogateescape")
        print("[OK] Patched background.js (i18n keys & faq URL)")

    # 3. Fix content.js: silence 'Extension context invalidated' after extension reload
    content_path = ROOT / "content.js"
    if content_path.exists():
        text = content_path.read_text(encoding="utf-8", errors="surrogateescape")
        old_snippet = 'const t=cs[e];t&&t.postMessage(At({refreshId:Nn()}))'
        new_snippet = 'const t=cs[e];try{t&&t.postMessage(At({refreshId:Nn()}))}catch(_){}'
        if old_snippet in text:
            text = text.replace(old_snippet, new_snippet)
            content_path.write_text(text, encoding="utf-8", errors="surrogateescape")
            print("[OK] Patched content.js to catch Extension context invalidated on reload")


if __name__ == "__main__":
    if not (ROOT / "manifest.json").exists():
        print("Error: Run inside the unpacked extension root folder.")
    else:
        fix_locales_preserve_keys()
        fix_js_bundles()
        print("\nDone! Click 'Clear all' on chrome://extensions -> Errors, then Reload the extension.")