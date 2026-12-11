#!/usr/bin/env python3
"""
Fix:
  1. Broken /\\r?\\n/ regex literals in og-toolbar.js caused by unescaped \\r and \\n.
  2. EncodingError in extension.js when decoding image bitmaps inside createGobalHint.
  3. 'Invalid URL: "about:blank"' errors in background.js.
"""

import re
import subprocess
from pathlib import Path

ROOT = Path.cwd()


def fix_og_toolbar_regexes():
    tb_path = ROOT / "og-toolbar.js"
    if not tb_path.exists():
        print("[SKIP] og-toolbar.js not found")
        return

    raw = tb_path.read_text(encoding="utf-8", errors="surrogateescape")
    # Fix literal control chars \r and \n inside split(...) where /\r?\n/ was intended
    fixed = re.sub(r"split\(/\r\??\n/\)", r"split(/\\r?\\n/)", raw)
    # Also repair any raw carriage return / newline inside /.../ regex literals on the same line
    lines = fixed.splitlines(keepends=True)
    repaired_lines = []
    for line in lines:
        if "split(/" in line and line.rstrip("\r\n").endswith(")"):
            # Normalize split(/.../) patterns cleanly
            line = re.sub(r"split\(/[^\n)]*\)", r"split(/\\r?\\n/)", line)
        repaired_lines.append(line)
    out = "".join(repaired_lines)

    if out != raw:
        tb_path.write_text(out, encoding="utf-8", errors="surrogateescape")
        print("[OK] Repaired regex literals in og-toolbar.js")
    else:
        print("[OK] og-toolbar.js regexes already intact")


def fix_extension_image_decode():
    ext_path = ROOT / "extension.js"
    if not ext_path.exists():
        print("[SKIP] extension.js not found")
        return

    text = ext_path.read_text(encoding="utf-8", errors="surrogateescape")
    original = text

    # Guard createImageBitmap and Image.decode() inside createGobalHint against EncodingError
    text = text.replace(
        "n=await createImageBitmap(e,{resizeWidth:s,resizeHeight:s})",
        "try{n=await createImageBitmap(e,{resizeWidth:s,resizeHeight:s})}catch(_){n=null}",
    )
    text = text.replace(
        "n=await fetch(r).then((e=>e.blob())).then((e=>createImageBitmap(e)))",
        "try{const _b=await fetch(r).then((e=>e.blob()));n=await createImageBitmap(_b)}catch(_){n=null}",
    )
    text = text.replace(
        "await e.decode()",
        "try{await e.decode()}catch(_){}",
    )
    text = text.replace(
        "e.drawImage(n,t,t,s,s)",
        "if(n){try{e.drawImage(n,t,t,s,s)}catch(_){}}",
    )

    if text != original:
        ext_path.write_text(text, encoding="utf-8", errors="surrogateescape")
        print("[OK] Added safe fallback guards around image decoding in extension.js")
    else:
        print("[OK] extension.js already guarded or pattern not matched")


def fix_background_about_blank():
    bg_path = ROOT / "background.js"
    if not bg_path.exists():
        print("[SKIP] background.js not found")
        return

    text = bg_path.read_text(encoding="utf-8", errors="surrogateescape")
    original = text

    # Replace "about:blank" URLs with "https://localhost.invalid" so strict URL parsers do not throw
    text = re.sub(r'(["\'])about:blank\1', r'\1https://localhost.invalid\1', text)

    if text != original:
        bg_path.write_text(text, encoding="utf-8", errors="surrogateescape")
        print('[OK] Replaced "about:blank" URLs with "https://localhost.invalid" in background.js')
    else:
        print("[OK] No about:blank URL strings found in background.js")


def verify_js_syntax():
    for js_file in ("background.js", "extension.js", "content.js", "editor.js", "og-toolbar.js"):
        path = ROOT / js_file
        if not path.exists():
            continue
        try:
            proc = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
            if proc.returncode == 0:
                print(f"[SYNTAX OK] {js_file}")
            else:
                print(f"[SYNTAX ERR] {js_file}: {proc.stderr.strip()}")
        except FileNotFoundError:
            break


if __name__ == "__main__":
    if not (ROOT / "manifest.json").exists():
        print("Error: Run this script inside the unpacked extension root folder.")
    else:
        fix_og_toolbar_regexes()
        fix_extension_image_decode()
        fix_background_about_blank()
        verify_js_syntax()
        print("\nDone! Clear errors in chrome://extensions, reload the extension, and refresh open tabs.")