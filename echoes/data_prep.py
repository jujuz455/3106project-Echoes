"""Step (a) of the dataset: download Gutenberg texts, strip boilerplate, split into passages.

Usage:
    python -m echoes.data_prep download     # fetch raw .txt files into data/raw/
    python -m echoes.data_prep build        # clean + chunk -> data/passages.jsonl
"""
import json
import re
import sys
import time

import requests

from .books import BOOKS, MIRROR
from .config import (CHUNK_OVERLAP, CHUNK_WORDS, MIN_CHUNK_WORDS, PASSAGES,
                     RAW_DIR)

START_RE = re.compile(r"\*\*\*\s*START OF (THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*", re.I)
END_RE = re.compile(r"\*\*\*\s*END OF (THE|THIS) PROJECT GUTENBERG EBOOK", re.I)

# A line that looks like a section heading: "CHAPTER IV", "BOOK II.", "ESSAY XII", "PART 3", "IV."
HEADING_RE = re.compile(
    r"^\s*((?i:CHAPTER|CHAP\.|BOOK|PART|ESSAY|SECTION|LECTURE|DISCOURSE|DIALOGUE|CANTO|LETTER|SONG)\b[^\n]{0,80}"
    r"|[IVXLC]{1,7}\.?|[IVXLC]{1,7}\.\s+[^a-z\n]{1,70})\s*$"
)
# Headings that start editorial (non-author) material; skipped until the next real heading.
SKIP_HEADING_RE = re.compile(r"^\s*(FOOTNOTES?|NOTES|ENDNOTES|INDEX|SUMMARY|CONTENTS)\b[.:]?\s*$", re.I)
# Paragraph-level editorial material: footnote bodies, translators' argument summaries.
SKIP_PARA_RE = re.compile(r"^\s*(\[(Footnote|\d+|[A-Z])\]?[: ]|Footnote \d+:|_?Argument_?:)", re.I)


def raw_path(pg_id):
    return RAW_DIR / f"pg{pg_id}.txt"


def download(force=False):
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    headers = {"User-Agent": "echoes-course-project/0.1 (educational; text retrieval)"}
    for b in BOOKS:
        p = raw_path(b["pg"])
        if p.exists() and not force:
            continue
        url = MIRROR.format(id=b["pg"])
        for attempt in range(3):
            try:
                r = requests.get(url, headers=headers, timeout=60)
                r.raise_for_status()
                p.write_bytes(r.content)
                print(f"ok   {b['pg']:>6}  {b['title']}  ({len(r.content)//1024} KB)")
                break
            except Exception as e:  # noqa: BLE001
                print(f"retry {b['pg']} ({e})")
                time.sleep(3 * (attempt + 1))
        else:
            print(f"FAIL {b['pg']} {b['title']}")
        time.sleep(1)  # be polite to the mirror


def strip_gutenberg(text):
    text = text.replace("\r\n", "\n")
    m = START_RE.search(text)
    if m:
        text = text[m.end():]
    m = END_RE.search(text)
    if m:
        text = text[:m.start()]
    return text


def apply_markers(text, book):
    """Keep only the span selected by the book's optional start/end regexes."""
    if book.get("start"):
        m = re.search(book["start"], text, re.M)
        if not m:
            raise ValueError(f"start marker not found in pg{book['pg']}: {book['start']!r}")
        text = text[m.start():]
    if book.get("end"):
        m = re.search(book["end"], text, re.M)
        if not m:
            raise ValueError(f"end marker not found in pg{book['pg']}: {book['end']!r}")
        text = text[:m.start()]
    return text


def clean_paragraph(p):
    p = re.sub(r"\[(Footnote|Illustration|Sidenote)[^\]]*\]", " ", p, flags=re.I)
    p = re.sub(r"\[\d+\]", " ", p)          # footnote anchors like [12]
    p = re.sub(r"_([^_]+)_", r"\1", p)       # _italics_
    p = re.sub(r"\s+", " ", p)
    return p.strip()


def is_line_list(lines):
    """Montaigne's Gutenberg edition appends lists of one-line phrase summaries to each volume."""
    return len(lines) >= 6 and sum(len(l.strip()) < 90 for l in lines) / len(lines) > 0.9 \
        and not any(l.rstrip().endswith((",", ";")) for l in lines[:-1])


def split_sections(text, drop_line_lists=False):
    """Yield (heading, [paragraphs]) using simple heading detection."""
    heading = ""
    paras = []
    skipping = False
    for block in re.split(r"\n\s*\n", text):
        lines = [l for l in block.split("\n") if l.strip()]
        if not lines:
            continue
        if len(lines) <= 2 and SKIP_HEADING_RE.match(lines[0]):
            skipping = True
            continue
        if SKIP_PARA_RE.match(lines[0]) or (drop_line_lists and is_line_list(lines)):
            continue
        if len(lines) <= 2 and HEADING_RE.match(lines[0]):
            skipping = False
            if paras:
                yield heading, paras
                paras = []
            heading = " ".join(l.strip() for l in lines)[:100]
            continue
        if skipping:
            continue
        p = clean_paragraph(" ".join(lines))
        if p:
            paras.append(p)
    if paras:
        yield heading, paras


def chunk_words(words, size=CHUNK_WORDS, overlap=CHUNK_OVERLAP):
    stride = size - overlap
    if len(words) <= size:
        yield words
        return
    for start in range(0, len(words), stride):
        piece = words[start:start + size]
        if len(piece) < MIN_CHUNK_WORDS and start > 0:
            break
        yield piece
        if start + size >= len(words):
            break


def build():
    n_total = 0
    per_thinker = {}
    with open(PASSAGES, "w", encoding="utf-8") as out:
        for b in BOOKS:
            p = raw_path(b["pg"])
            if not p.exists():
                print(f"missing raw file for pg{b['pg']} - run download first")
                continue
            text = strip_gutenberg(p.read_text(encoding="utf-8", errors="replace"))
            text = apply_markers(text, b)
            n_book = 0
            for heading, paras in split_sections(text, b.get("drop_line_lists", False)):
                words = " ".join(paras).split()
                for i, piece in enumerate(chunk_words(words)):
                    if len(piece) < MIN_CHUNK_WORDS:
                        continue
                    rec = {
                        "id": f"{b['thinker']}:{b['pg']}:{n_book}",
                        "thinker": b["thinker"],
                        "book": b["title"],
                        "pg": b["pg"],
                        "year": b["year"],
                        "chapter": heading,
                        "text": " ".join(piece),
                    }
                    out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    n_book += 1
            per_thinker[b["thinker"]] = per_thinker.get(b["thinker"], 0) + n_book
            n_total += n_book
            print(f"{b['thinker']:<16} pg{b['pg']:<6} {n_book:>5} passages  {b['title']}")
    print(f"\n{n_total} passages, {len(per_thinker)} thinkers -> {PASSAGES}")
    for t, n in sorted(per_thinker.items(), key=lambda x: -x[1]):
        print(f"  {t:<16} {n}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    {"download": download, "build": build}[cmd]()
