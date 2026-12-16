"""Crossref client for bibliographic detail.

OpenAlex and Semantic Scholar tell litdb what a work is about; Crossref is the
registry of record for how it is cited: entry type, volume, issue, pages,
publisher, the book a chapter sits in, and its editors. litdb asks Crossref for
those fields only, by DOI, and stores them in the paper's ``bib`` record so that
``export-bib`` can write a complete entry.

Free, no API key. A mailto (the same one configured for OpenAlex) joins the
polite pool. DOIs registered elsewhere (arXiv and other DataCite DOIs) are not
in Crossref; ``bib_by_doi`` returns None for them.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://api.crossref.org/works"
USER_AGENT = "litdb/0.1 (https://github.com/; research tool)"

# Crossref work type -> BibTeX entry type.
TYPE_MAP = {
    "journal-article": "article",
    "book": "book",
    "monograph": "book",
    "edited-book": "book",
    "reference-book": "book",
    "book-chapter": "incollection",
    "book-section": "incollection",
    "book-part": "incollection",
    "reference-entry": "incollection",
    "proceedings-article": "inproceedings",
    "posted-content": "unpublished",
    "report": "techreport",
    "dissertation": "phdthesis",
}

_PUBLISHER_TYPES = ("book", "incollection", "inproceedings", "techreport")


def _names(people) -> str | None:
    out = []
    for p in people or []:
        given, family = (p.get("given") or "").strip(), (p.get("family") or "").strip()
        name = " ".join(x for x in (given, family) if x) or (p.get("name") or "").strip()
        if name:
            out.append(name)
    return " and ".join(out) or None


def normalize(msg: dict) -> dict:
    """Map a Crossref work message to litdb's bib fields (missing ones omitted)."""
    etype = TYPE_MAP.get(msg.get("type") or "")
    bib: dict = {}
    if etype:
        bib["entry_type"] = etype
    if msg.get("volume"):
        bib["volume"] = str(msg["volume"]).strip()
    if msg.get("issue"):
        bib["number"] = str(msg["issue"]).strip()
    pages = (msg.get("page") or "").strip() or (msg.get("article-number") or "").strip()
    if pages:
        bib["pages"] = pages
    container = [c for c in (msg.get("container-title") or []) if c]
    if etype in ("incollection", "inproceedings"):
        # A chapter's container is the book; with two titles the first is the
        # series and the last is the book.
        if container:
            bib["booktitle"] = container[-1].strip()
            if len(container) > 1:
                bib["series"] = container[0].strip()
        editors = _names(msg.get("editor"))
        if editors:
            bib["editor"] = editors
    elif etype == "book":
        if container:
            bib["series"] = container[0].strip()
        editors = _names(msg.get("editor"))
        if editors:
            bib["editor"] = editors
    if etype in _PUBLISHER_TYPES and msg.get("publisher"):
        bib["publisher"] = str(msg["publisher"]).strip()
    if etype == "book" and msg.get("edition-number"):
        bib["edition"] = str(msg["edition-number"]).strip()
    return bib


def bib_by_doi(doi: str, *, mailto: str = "", timeout: float = 20) -> dict | None:
    """Bib fields for a DOI, or None when Crossref does not hold it."""
    doi = (doi or "").replace("https://doi.org/", "").replace("http://doi.org/", "").strip()
    if not doi:
        return None
    q = f"?{urllib.parse.urlencode({'mailto': mailto})}" if mailto else ""
    url = f"{BASE}/{urllib.parse.quote(doi, safe='/')}{q}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise RuntimeError(f"Crossref HTTP {exc.code}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:  # pragma: no cover - network
        raise ConnectionError(f"Could not reach Crossref ({exc}).") from exc
    return normalize(data.get("message") or {})
