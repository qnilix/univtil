from .base import BibCore

RIS_TYPE_MAP = {
    "JOUR": "article",
    "JFULL": "article",
    "MGZN": "article",
    "BOOK": "book",
    "CHAP": "inbook",
    "CONF": "inproceedings",
    "CPAPER": "inproceedings",
    "THES": "phdthesis",
    "RPRT": "techreport",
    "UNPB": "unpublished",
    "GEN":  "misc",
}


class RIS(BibCore):
    """Parser for RIS (Research Information Systems) format references."""

    def parse(self, text: str) -> dict:
        """Parse an RIS-format string into a tag→value dictionary."""
        item = {"_authors": [], "_keywords": []}
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line: continue
            if len(line) < 6 or line[2:6] != "  - ": continue
            tag, value = line[:2], line[6:]
            if tag == "AU":
                item["_authors"].append(value)
            elif tag == "KW":
                item["_keywords"].append(value)
            elif tag not in item:
                item[tag] = value
        return item

    @property
    def entry(self) -> str:
        return RIS_TYPE_MAP.get(self.item.get("TY", ""), "misc")

    @property
    def title(self) -> str:
        return self.item.get("T1") or self.item.get("TI") or self.item.get("BT") or ""

    @property
    def author(self) -> str:
        return " and ".join(self.authors)

    @property
    def authors(self) -> list[str]:
        return self.item.get("_authors", [])

    @property
    def year(self) -> str:
        return (self.item.get("PY") or self.item.get("Y1") or "")[:4]

    @property
    def bibkey(self) -> str:
        first_last = (self.authors[0].split(",")[0].strip() if self.authors else "unknown")
        return f"{first_last.lower().replace(' ', '')}{self.year}"

    @property
    def journal(self) -> str:
        return self.item.get("JF") or self.item.get("JO") or ""

    @property
    def booktitle(self) -> str:
        return self.item.get("T2") or self.item.get("BT") or ""

    @property
    def volume(self) -> str:
        return self.item.get("VL") or ""

    @property
    def number(self) -> str:
        return self.item.get("IS") or ""

    @property
    def pages(self) -> str:
        if "SP" not in self.item:
            return ""
        sp = self.item.get("SP", "")
        ep = self.item.get("EP", "")
        return f"{sp}--{ep}" if ep else sp

    @property
    def editor(self) -> str:
        return self.item.get("ED") or self.item.get("A2") or ""

    @property
    def doi(self) -> str:
        return self.item.get("DO") or ""

    @property
    def publisher(self) -> str:
        return self.item.get("PB") or ""

    @property
    def address(self) -> str:
        return self.item.get("CY") or self.item.get("AD") or ""

    @property
    def issn(self) -> str:
        return self.item.get("SN") or ""

    @property
    def url(self) -> str:
        return self.item.get("UR") or self.item.get("LK") or ""

    @property
    def urldate(self) -> str:
        raw = self.item.get("Y2") or ""
        return raw.replace("/", "-").rstrip("-")

    @property
    def language(self) -> str:
        return self.item.get("LA") or ""

    @property
    def chapter(self) -> str:
        return self.item.get("SE") or ""

    @property
    def note(self) -> str:
        raw = self.item.get("N1") or ""
        return "" if raw.lower().startswith("doi:") else raw

    @property
    def type(self) -> str:
        raw = self.item.get("M3") or ""
        return "" if raw.lower().startswith("doi:") else raw

    @property
    def keywords(self) -> str:
        return ", ".join(self.item.get("_keywords", []))

    @property
    def abstract(self) -> str:
        return self.item.get("AB") or self.item.get("N2") or ""


def rislist(text: str) -> list[RIS]:
    """Split a multi-entry RIS file on ``ER  -`` records and return a list of :class:`RIS` objects."""
    return [RIS(x) for x in text.split("ER  -") if x.strip()]
