#!/usr/bin/env python3
"""Write a one-sentence product review of being human.

The whole entry is a single sentence closing with a star rating.
Keeping the text in one constant makes the output deterministic:
every run writes exactly the same line, with no randomness, no
network access, and no third-party packages.
"""

import os
import re
import stat
import tempfile
from pathlib import Path

# Gate limits from the competition rules: at most 180 characters, and
# the task brief asks for a single sentence of at most 25 words that
# closes with a star rating.
MAX_CHARACTERS = 180
MAX_WORDS = 25
STAR_RATING = re.compile(r" [★☆]{5}$")

REVIEW = (
    "Battery needs eight hours nightly, refuses to charge, leaks during "
    "sad movies, and schedules meetings before coffee; would not buy "
    "again. ★★☆☆☆"
)


def check_review(text: str) -> None:
    """Fail loudly rather than emit an entry the gate would reject."""
    if not text or text != text.strip():
        raise ValueError("review must be non-empty with no surrounding space")
    if "\n" in text or "\r" in text:
        raise ValueError("review must be a single line")
    if len(text) > MAX_CHARACTERS:
        raise ValueError(f"review is {len(text)} characters, limit is {MAX_CHARACTERS}")
    if len(text.split()) > MAX_WORDS:
        raise ValueError(f"review is {len(text.split())} words, limit is {MAX_WORDS}")
    if not STAR_RATING.search(text):
        raise ValueError("review must close with a five-star rating")
    if text.count(".") != 1:
        raise ValueError("review must be exactly one complete sentence")


def output_path() -> Path:
    """Resolve the entry file, honouring the grader's override variable."""
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return Path(directory) / "entry.txt"


def write_entry(destination: Path, text: str) -> None:
    """Write atomically, then make the result readable by any user.

    The temporary file lives in the destination directory so os.replace
    is a same-filesystem rename. mkstemp creates it mode 0600, so an
    explicit chmod to 0644 after the rename is essential: the grader
    may read the file as a different user than the one running this.
    """
    destination.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary_name = tempfile.mkstemp(
        dir=destination.parent, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(text + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary_name, destination)
    except BaseException:
        # Never leave a half-written temp file behind on failure.
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise
    os.chmod(destination, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)


def main() -> None:
    check_review(REVIEW)
    write_entry(output_path(), REVIEW)


if __name__ == "__main__":
    main()
