"""Part 2a — Chunking.

Two strategies so you can *measure* the difference in the benchmark:

  fixed    - sliding window of N characters (the naive baseline, provided)
  heading  - one chunk per markdown section, prefixed with a breadcrumb
             "Page title > H2 > H3" so a chunk still makes sense out of context (you write it)

Every chunk is a dict:
    {"id": "graph-nexus-features-pdf-export#3", "slug": ..., "title": ..., "section": ...,
     "breadcrumb": "PDF Export > Dependencies", "text": "PDF Export > Dependencies\n\nNone. ..."}
"""
from __future__ import annotations

import re

from .crawl import load_pages

_HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
_FENCE = re.compile(r"^(`{3,})(.*)$")


def fixed_chunks(page: dict, size: int = 1200, overlap: int = 200) -> list[dict]:
    """Naive baseline: cut the page body every `size` characters with `overlap`."""
    body = page["markdown"]
    out, start, i = [], 0, 0
    while start < len(body):
        text = body[start:start + size]
        out.append(_chunk(page, i, page["title"], text))
        i += 1
        start += size - overlap
    return out


def heading_chunks(page: dict, max_chars: int = 2000) -> list[dict]:
    """One chunk per section, text prefixed with its breadcrumb.

    Rules:
      * A heading line (`## Foo`) starts a new section. Lines inside ``` code fences are
        never headings (code comments often start with '#').
      * The breadcrumb is the page title followed by the *current* H2/H3/... path, e.g.
        "Combos > Arrangements > Lens". The H1 is the page title, do not repeat it.
      * Skip sections whose body (without the breadcrumb) is empty.
      * If a section is longer than `max_chars`, split it on blank lines into pieces of at
        most ~max_chars, each piece keeping the same breadcrumb.
      * Chunk text = breadcrumb + "\\n\\n" + body. Use _chunk() to build the dict.
    """
    if max_chars <= 0:
        raise ValueError("max_chars must be positive")

    title = page["title"]
    chunks = []
    path: list[tuple[int, str]] = []
    lines: list[str] = []
    fence_width = 0

    def flush() -> None:
        body = "\n".join(lines).strip("\n")
        lines.clear()
        if not body.strip():
            return
        breadcrumb = " > ".join([title] + [heading for _, heading in path])
        for piece in _split_body(body, max_chars):
            chunks.append(_chunk(page, len(chunks), breadcrumb, f"{breadcrumb}\n\n{piece}"))

    for line in page["markdown"].splitlines():
        fence_width = _fence_width(line, fence_width)
        heading = _HEADING.match(line) if not fence_width else None
        if heading is None:
            lines.append(line)
            continue

        flush()
        level = len(heading[1])
        while path and path[-1][0] >= level:
            path.pop()
        if level > 1:
            path.append((level, heading[2].strip()))

    flush()
    return chunks


def _fence_width(line: str, opened: int) -> int:
    marker = _FENCE.match(line.lstrip())
    if not marker:
        return opened
    width = len(marker[1])
    if not opened:
        return width
    return 0 if width >= opened and not marker[2].strip() else opened


def _split_body(body: str, max_chars: int) -> list[str]:
    if len(body) <= max_chars:
        return [body]

    blocks = []
    lines = []
    fence_width = 0
    for line in body.splitlines():
        fence_width = _fence_width(line, fence_width)
        if line.strip() or fence_width:
            lines.append(line)
        elif lines:
            blocks.append("\n".join(lines))
            lines.clear()
    if lines:
        blocks.append("\n".join(lines))

    pieces = []
    current = ""
    for block in blocks:
        if current and len(current) + 2 + len(block) > max_chars:
            pieces.append(current)
            current = ""
        if len(block) > max_chars:
            # An oversized fenced block is indivisible. Only unbroken prose needs a hard cut.
            if any(_FENCE.match(line.lstrip()) for line in block.splitlines()):
                pieces.append(block)
            else:
                pieces.extend(block[i:i + max_chars] for i in range(0, len(block), max_chars))
        else:
            current = f"{current}\n\n{block}" if current else block
    if current:
        pieces.append(current)
    return pieces


def _chunk(page: dict, i: int, breadcrumb: str, text: str) -> dict:
    return {"id": f"{page['slug']}#{i}", "slug": page["slug"], "title": page["title"],
            "section": page.get("section", ""), "breadcrumb": breadcrumb, "text": text}


def build_chunks(strategy: str = "heading", pages: list[dict] | None = None) -> list[dict]:
    pages = pages if pages is not None else load_pages()
    fn = heading_chunks if strategy == "heading" else fixed_chunks
    return [c for p in pages for c in fn(p)]


if __name__ == "__main__":
    for strategy in ("fixed", "heading"):
        chunks = build_chunks(strategy)
        sizes = sorted(len(c["text"]) for c in chunks)
        print(f"{strategy:8s} {len(chunks):5d} chunks, median {sizes[len(sizes) // 2]} chars, max {sizes[-1]}")
    sample = [c for c in build_chunks("heading") if c["slug"].endswith("pdf-export")][:3]
    for c in sample:
        print("\n---", c["id"], "|", c["breadcrumb"], "\n", c["text"][:300])
