from .base import BibCore

_NBIB_PT_MAP = {
    "journal article":    "article",
    "review":             "article",
    "systematic review":  "article",
    "conference paper":   "inproceedings",
    "proceedings paper":  "inproceedings",
    "book chapter":       "inbook",
    "book":               "book",
    "thesis":             "phdthesis",
    "report":             "techreport",
}


class NBib(BibCore):
    """Parser for NBIB (PubMed/NLM) format references."""

    def parse(self, text: str) -> dict:
        """Parse an NBIB-format string into a tag→value dictionary."""
        item: dict = {"_authors": [], "_full_authors": [], "_abstract_lines": [], "_pt": []}
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line: continue
            if not (len(line) >= 6 and line[4:6] == "- "): continue
            tag   = line[:4].rstrip()
            value = line[6:].strip()
            if tag == "AU":
                item["_authors"].append(value)
            elif tag == "FAU":
                item["_full_authors"].append(value)
            elif tag == "AB":
                item["_abstract_lines"].append(value)
            elif tag == "PT":
                item["_pt"].append(value.lower())
            elif tag not in item:
                item[tag] = value
        return item

    @property
    def entry(self) -> str:
        for pt in self.item.get("_pt", []):
            mapped = _NBIB_PT_MAP.get(pt)
            if mapped:
                return mapped
        return "article"

    @property
    def title(self) -> str:
        return (self.item.get("TI") or self.item.get("TT") or "").rstrip(".")

    @property
    def authors(self) -> list[str]:
        return self.item.get("_full_authors") or self.item.get("_authors", [])

    @property
    def author(self) -> str:
        return " and ".join(self.authors)

    @property
    def year(self) -> str:
        dp = self.item.get("DP", "")
        return dp[:4] if dp else ""

    @property
    def bibkey(self) -> str:
        first_last = self.authors[0].split(",")[0].strip() if self.authors else "unknown"
        key = f"{first_last.lower().replace(' ', '')}{self.year}"
        if self.item.get("PMID"):
            key += f"_pmid{self.item['PMID']}"
        return key

    @property
    def journal(self) -> str:
        return self.item.get("JT") or self.item.get("TA") or ""

    @property
    def booktitle(self) -> str:
        return self.item.get("JT") or self.item.get("TA") or ""

    @property
    def volume(self) -> str:
        return self.item.get("VI") or ""

    @property
    def number(self) -> str:
        return self.item.get("IP") or ""

    @property
    def pages(self) -> str:
        return self.item.get("PG", "").replace("-", "--")

    @property
    def doi(self) -> str:
        for lid_tag in ("LID", "AID"):
            raw_lid = self.item.get(lid_tag, "")
            if "[doi]" in raw_lid:
                return raw_lid.replace("[doi]", "").strip()
        return ""

    @property
    def abstract(self) -> str:
        return " ".join(self.item.get("_abstract_lines", []))

    @property
    def note(self) -> str:
        pmid = self.item.get("PMID")
        return f"PMID: {pmid}" if pmid else ""

    def out_fields(self) -> tuple[str, ...]:
        """Return the reduced set of BibTeX fields relevant to PubMed records."""
        return ("title", "author", "year", "volume", "number", "pages", "doi", "abstract", "note")


def nbiblist(text: str) -> list[NBib]:
    """Split a multi-entry NBIB file on ``ER  -`` records and return a list of :class:`NBib` objects."""
    return [NBib(chunk) for chunk in text.split("ER  -") if chunk.strip()]
