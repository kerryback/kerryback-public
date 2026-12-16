"""BibTeX output for ``export-bib``.

A paper row carries title, authors, year and venue; its ``bib`` record carries
what a bibliography needs beyond that: the entry type and the volume, number,
pages, publisher, book title, editor and series. ``entry`` turns the two into
one BibTeX entry of the right type, with field values made safe for LaTeX.

A paper with no ``bib`` record still exports, as it did before the record
existed: ``@article`` when it has a venue and a year, ``@misc`` otherwise.
"""

from __future__ import annotations

import re
import unicodedata

ENTRY_TYPES = ("article", "book", "incollection", "inproceedings", "unpublished",
               "techreport", "phdthesis", "misc")

# Stored bib fields, in the order `update` documents them.
BIB_FIELDS = ("entry_type", "volume", "number", "pages", "publisher", "booktitle",
              "editor", "series", "edition", "address", "institution", "note")

# Unicode combining mark -> LaTeX accent command (grave, acute, circumflex, tilde,
# macron, breve, dot, diaeresis, ring, double acute, caron, cedilla, ogonek).
_COMBINING = {
    "\u0300": "`", "\u0301": "'", "\u0302": "^", "\u0303": "~", "\u0304": "=",
    "\u0306": "u", "\u0307": ".", "\u0308": '"', "\u030a": "r", "\u030b": "H",
    "\u030c": "v", "\u0327": "c", "\u0328": "k",
}
# Letters with no base-plus-accent decomposition (o-slash, sharp s, ae, oe, l-stroke,
# dotless i, d-stroke).
_LETTERS = {
    "\u00f8": r"{\o}", "\u00d8": r"{\O}", "\u00df": r"{\ss}", "\u00e6": r"{\ae}",
    "\u00c6": r"{\AE}", "\u0153": r"{\oe}", "\u0152": r"{\OE}", "\u0142": r"{\l}",
    "\u0141": r"{\L}", "\u0131": r"{\i}", "\u0111": r"{\dj}", "\u0110": r"{\DJ}",
}
# Typographic punctuation that pdflatex does not accept as-is: hyphens and dashes,
# the minus sign, curly quotes, non-breaking and thin spaces, (R), (TM), ellipsis.
_PUNCT = {
    "\u2010": "-", "\u2011": "-", "\u2012": "--", "\u2013": "--",
    "\u2014": "---", "\u2212": "-", "\u2018": "`", "\u2019": "'",
    "\u201c": "``", "\u201d": "''", "\u00a0": " ", "\u2009": " ",
    "\u202f": " ", "\u00ae": "", "\u2122": "", "\u2026": "...",
}


def _latex_char(ch: str) -> str:
    """One character as LaTeX: an accent command where there is one, else itself."""
    if ord(ch) < 128:
        return ch
    if ch in _LETTERS:
        return _LETTERS[ch]
    if ch in _PUNCT:
        return _PUNCT[ch]
    decomposed = unicodedata.normalize("NFD", ch)
    if len(decomposed) == 2 and decomposed[1] in _COMBINING and ord(decomposed[0]) < 128:
        base, mark = decomposed[0], _COMBINING[decomposed[1]]
        if base in "ij":
            base = "\\" + base
        sep = " " if mark.isalpha() else ""
        return "{\\" + mark + sep + base + "}"
    return ch  # anything else is left for a UTF-8 aware LaTeX


def tex(value: str) -> str:
    """Make a field value safe for LaTeX without touching markup already in it.

    Escapes ``& % #`` and ``_`` where they are not already escaped, leaves ``$``
    alone when it comes in pairs (math), and writes accented letters and
    typographic punctuation as LaTeX.
    """
    s = "".join(_latex_char(ch) for ch in value)
    s = re.sub(r"(?<!\\)([&%#])", r"\\\1", s)
    if "$" in s and s.count("$") % 2 == 0:
        # Paired dollars are math: escape underscores only outside it.
        parts = s.split("$")
        return "$".join(p if i % 2 else re.sub(r"(?<!\\)_", r"\\_", p)
                        for i, p in enumerate(parts))
    s = re.sub(r"(?<!\\)\$", r"\\$", s)
    return re.sub(r"(?<!\\)_", r"\\_", s)


def _has_inner_capital(part: str) -> bool:
    letters = re.sub(r"[^A-Za-z]", "", part)
    return len(letters) > 1 and bool(re.search(r"[A-Z]", letters[1:]))


def protect_case(title: str) -> str:
    """Brace the words a style must not lowercase.

    BibTeX styles put titles in sentence case, which turns "GARCH" into "garch"
    and "S&P 500" into "s&p 500". A word, or one part of a hyphenated word, is
    braced when it has a capital after its first letter ("GARCH", "S&P", "U.S.",
    "McCann"); a single capital joined to a word is braced too ("U-shaped",
    "E-mini"). Proper names that look like ordinary words cannot be detected;
    brace them in the stored title ("{Kyle}'s model"). Words that already carry
    LaTeX markup are left alone.
    """
    out = []
    for tok in title.split(" "):
        if not tok or any(c in tok for c in "{}$\\"):
            out.append(tok)
            continue
        tok = tok.replace("\u2010", "-").replace("\u2011", "-")
        lead = re.match(r"^[(\[\"'`]*", tok).group(0)
        rest = tok[len(lead):]
        abbrev = re.match(r"^(?:[A-Za-z]\.){2,}", rest)  # U.S., U.K., e.g.
        if abbrev:
            out.append(lead + "{" + abbrev.group(0) + "}" + rest[abbrev.end():])
            continue
        trail = re.search(r"[)\],.;:!?\"'`]*$", rest).group(0)
        core = rest[:len(rest) - len(trail)] if trail else rest
        parts = core.split("-")
        if len(parts) > 1 and re.fullmatch(r"[A-Z]", parts[0]):
            parts[0] = "{" + parts[0] + "}"
        parts = [("{" + p + "}") if _has_inner_capital(p) else p for p in parts]
        out.append(lead + "-".join(parts) + trail)
    return " ".join(out)


def _pages(pages: str) -> str:
    return re.sub(r"\s*[-\u2010-\u2014]+\s*", "--", pages.strip())


def _authors(authors: str | None) -> str:
    return " and ".join(a.strip() for a in (authors or "").split(";") if a.strip())


def entry(rec: dict, key: str) -> str:
    """One BibTeX entry for a paper row (with its decoded ``bib`` dict)."""
    bib = rec.get("bib") or {}
    venue = rec.get("venue")
    etype = bib.get("entry_type")
    if etype not in ENTRY_TYPES:
        etype = "article" if (venue and rec.get("year")) else "misc"

    fields: list[tuple[str, str]] = []

    def add(name: str, value, *, raw: bool = False) -> None:
        if value in (None, ""):
            return
        value = str(value)
        fields.append((name, value if raw else tex(value)))

    authors = _authors(rec.get("authors"))
    add("author", authors)
    if not authors and etype == "book":
        add("editor", bib.get("editor"))
    if rec.get("title"):
        fields.append(("title", tex(protect_case(rec["title"]))))

    note = bib.get("note")
    if etype == "article":
        add("journal", venue)
        add("volume", bib.get("volume"))
        add("number", bib.get("number"))
    elif etype == "book":
        add("publisher", bib.get("publisher") or venue)
        add("series", bib.get("series"))
        add("volume", bib.get("volume"))
        add("edition", bib.get("edition"))
        add("address", bib.get("address"))
    elif etype in ("incollection", "inproceedings"):
        add("booktitle", bib.get("booktitle") or venue)
        add("editor", bib.get("editor"))
        add("publisher", bib.get("publisher"))
        add("series", bib.get("series"))
        add("volume", bib.get("volume"))
        add("address", bib.get("address"))
    elif etype == "unpublished":
        note = note or venue or "Working paper"
    elif etype == "techreport":
        add("institution", bib.get("institution") or bib.get("publisher") or venue)
        add("number", bib.get("number"))
    elif etype == "phdthesis":
        add("school", bib.get("institution") or bib.get("publisher") or venue)
    else:  # misc
        add("howpublished", venue)

    if bib.get("pages") and etype in ("article", "incollection", "inproceedings"):
        add("pages", _pages(bib["pages"]), raw=True)
    add("year", rec.get("year"))
    add("note", note)
    add("doi", rec.get("doi"), raw=True)

    body = ",\n".join(f"  {k} = {{{v}}}" for k, v in fields)
    return f"@{etype}{{{key},\n{body}\n}}"
