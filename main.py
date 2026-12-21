# SPDX-License-Identifier: MIT
"""Witness Protection — a one-line entry for the make.fun bounty
"What the Fridge Grumbles at 2 AM".

The fridge keeps the evidence: cake hidden from the kids, beers kept
'for guests,' and a yogurt that expired in March. No wonder it feels
less like cold storage and more like witness protection.

This script writes the entry to ``entry.txt`` inside the directory
named by the ``MAKEFUN_OUTPUT_DIR`` environment variable (falling back
to ``/output``), then reads the file back and validates it against the
bounty gate: valid UTF-8, exactly one line, no BOM, no leading or
trailing whitespace, no control or zero-width characters, and a length
between 1 and 139 characters.
"""

import os
import sys
import unicodedata
from pathlib import Path

ENTRY = (
    "2 a.m. evidence log: cake hidden from the kids, beers 'for guests,' "
    "yogurt expired in March \u2014 I'm witness protection, not cold storage."
)

MIN_LENGTH = 1
MAX_LENGTH = 139

# Characters that must never appear in the entry: the byte-order mark,
# zero-width joiners/spaces, word joiner, and soft hyphen.
FORBIDDEN_CODEPOINTS = {
    0xFEFF,  # BOM / zero-width no-break space
    0x200B,  # zero-width space
    0x200C,  # zero-width non-joiner
    0x200D,  # zero-width joiner
    0x2060,  # word joiner
    0x00AD,  # soft hyphen
}


def validate(text: str) -> None:
    """Raise ValueError if *text* breaks any rule of the bounty gate."""
    if not MIN_LENGTH <= len(text) <= MAX_LENGTH:
        raise ValueError(
            f"entry length {len(text)} outside {MIN_LENGTH}-{MAX_LENGTH}"
        )
    if text != text.strip():
        raise ValueError("entry has leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if text != unicodedata.normalize("NFC", text):
        raise ValueError("entry must be in Unicode NFC form")
    if "  " in text or "\t" in text:
        raise ValueError("entry must use single spaces only")
    for char in text:
        if ord(char) in FORBIDDEN_CODEPOINTS:
            raise ValueError(f"forbidden character U+{ord(char):04X} in entry")
        if unicodedata.category(char) in ("Cc", "Cf"):
            raise ValueError(f"control/format character U+{ord(char):04X} in entry")


def main() -> int:
    validate(ENTRY)

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    entry_path = output_dir / "entry.txt"

    # Write exactly the entry bytes: UTF-8, no BOM, no trailing newline.
    entry_path.write_bytes(ENTRY.encode("utf-8"))

    # Read back and re-validate what actually landed on disk, so a bad
    # write can never slip through silently.
    raw = entry_path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raise ValueError("entry.txt starts with a UTF-8 BOM")
    text = raw.decode("utf-8")  # strict: raises on invalid UTF-8
    if text != ENTRY:
        raise ValueError("entry.txt content does not match the entry")
    validate(text)

    print(f"wrote {entry_path} ({len(text)} characters)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
