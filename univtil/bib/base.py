class BibCore:
    """Base class for bibliographic format parsers that output BibTeX."""

    def __init__(self, text: str = ""):
        """Parse *text* on construction and store the result in ``self.item``."""
        self.item = self.parse(text)

    def parse(self, text: str) -> dict:
        """Parse raw reference text and return a field dictionary. Override in subclasses."""
        return {}

    def out_fields(self) -> tuple[str, ...]:
        """Return the ordered sequence of BibTeX field names to include in output."""
        return (
            "title", "author", "editor", "year", "volume", "number", "chapter",
            "pages", "doi", "publisher", "address", "issn", "url", "urldate",
            "language", "type", "note", "keywords", "abstract",
        )

    def tobib(self) -> str:
        """Render the parsed entry as a BibTeX string. Raises ``ValueError`` if empty."""
        if not self.item:
            raise ValueError()
        result = [(s, getattr(self, s)) for s in self.out_fields()]
        if self.entry == "article":
            result.append(("journal", self.journal))
        else:
            result.append(("booktitle", self.booktitle))
        body = ",\n".join(f"  {f:<12}= {{{v}}}" for f, v in result if v)
        return f"@{self.entry}{{{self.bibkey},\n{body}\n}}"