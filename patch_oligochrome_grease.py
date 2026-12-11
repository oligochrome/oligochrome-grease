#!/usr/bin/env python3
"""
Fix unquoted 'Oligochrome Grease' identifiers in JS files that cause
'Uncaught SyntaxError: Unexpected identifier Grease' and Service Worker Status Code 15.
"""

import re
from pathlib import Path

ROOT = Path.cwd()

JS_FILES = [
    "background.js",
    "extension.js",
    "content.js",
    "editor.js",
    "offscreen.js",
    "page.js",
]

# Patterns where a space inside an identifier is illegal JS syntax:
# 1. Property access: .Oligochrome Grease  -> .OligochromeGrease
# 2. Unquoted object key: {Oligochrome Grease: or ,Oligochrome Grease: -> OligochromeGrease:
# 3. Declaration / function name: function Oligochrome Grease / const Oligochrome Grease
BAD_IDENTIFIER_PATTERNS = [
    (re.compile(r"\.\s*Oligochrome\s+Grease\b"), ".OligochromeGrease"),
    (re.compile(r"([{,]\s*)Oligochrome\s+Grease(\s*:)"), r"\1OligochromeGrease\2"),
    (re.compile(r"\b(function|var|let|const|class)\s+Oligochrome\s+Grease\b"), r"\1 OligochromeGrease"),
    # Also fix any stray unquoted 'Oligochrome Grease' directly inside regex literals or identifiers
    (re.compile(r"([a-zA-Z0-9_$])Oligochrome\s+Grease\b"), r"\1OligochromeGrease"),
    (re.compile(r"\bOligochrome\s+Grease([a-zA-Z0-9_$])"), r"OligochromeGrease\1"),
]


def repair_js_files():
    for fname in JS_FILES:
        fpath = ROOT / fname
        if not fpath.exists():
            continue

        text = fpath.read_text(encoding="utf-8", errors="surrogateescape")
        original = text

        for pat, repl in BAD_IDENTIFIER_PATTERNS:
            text = pat.sub(repl, text)

        # Check for any remaining unquoted occurrences outside strings/comments
        # Strip single-quoted, double-quoted, and backtick strings to inspect bare code
        stripped = re.sub(r'"(?:\\.|[^"\\])*"', '""', text)
        stripped = re.sub(r"'(?:\\.|[^'\\])*'", "''", stripped)
        stripped = re.sub(r"`(?:\\.|[^`\\])*`", "``", stripped)
        stripped = re.sub(r"//[^\n]*", "", stripped)
        stripped = re.sub(r"/\*[\s\S]*?\*/", "", stripped)

        if "Oligochrome Grease" in stripped:
            print(f"[WARN] Remaining bare 'Oligochrome Grease' in {fname} — converting to OligochromeGrease")
            # Replace bare occurrences by replacing in segments outside quotes
            parts = re.split(r'("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|`(?:\\.|[^`\\])*`)', text)
            for idx in range(0, len(parts), 2):
                parts[idx] = re.sub(r"Oligochrome\s+Grease", "OligochromeGrease", parts[idx])
            text = "".join(parts)

        if text != original:
            fpath.write_text(text, encoding="utf-8", errors="surrogateescape")
            print(f"[OK] Fixed unquoted identifier syntax in {fname}")
        else:
            print(f"[OK] {fname} clean")


if __name__ == "__main__":
    if not (ROOT / "manifest.json").exists():
        print("Error: Run inside the unpacked extension root folder.")
    else:
        repair_js_files()
        print("\nDone! Click 'Clear all' and 'Reload' in chrome://extensions, then refresh open tabs.")