class CitationFormatter:

    def format(self, paper: dict, style: str) -> str:
        """Format a paper dict into a citation string."""
        style = style.lower().strip()
        if style == "ieee":
            return self.ieee(paper)
        elif style == "apa":
            return self.apa(paper)
        elif style == "mla":
            return self.mla(paper)
        elif style == "chicago":
            return self.chicago(paper)
        else:
            return self.ieee(paper)  # default to IEEE

    def _format_authors_ieee(self, authors: list) -> str:
        """J. Smith and A. Jones"""
        if not authors:
            return "Unknown Author"
        formatted = []
        for author in authors[:6]:  # IEEE caps at 6 authors
            parts = author.strip().split()
            if len(parts) >= 2:
                initials = ". ".join(p[0] for p in parts[:-1])
                formatted.append(f"{initials}. {parts[-1]}")
            else:
                formatted.append(author)
        result = ", ".join(formatted[:-1])
        if len(formatted) > 1:
            result += f", and {formatted[-1]}"
        else:
            result = formatted[0]
        if len(authors) > 6:
            result += " et al."
        return result

    def _format_authors_apa(self, authors: list) -> str:
        """Smith, J., & Jones, A."""
        if not authors:
            return "Unknown Author"
        formatted = []
        for author in authors[:6]:
            parts = author.strip().split()
            if len(parts) >= 2:
                initials = ". ".join(p[0] for p in parts[:-1]) + "."
                formatted.append(f"{parts[-1]}, {initials}")
            else:
                formatted.append(author)
        if len(formatted) == 1:
            return formatted[0]
        result = ", ".join(formatted[:-1])
        result += f", & {formatted[-1]}"
        if len(authors) > 6:
            result += " et al."
        return result

    def _format_authors_mla(self, authors: list) -> str:
        """Smith, John, and Alice Jones."""
        if not authors:
            return "Unknown Author"
        if len(authors) == 1:
            return authors[0]
        return f"{authors[0]}, and {authors[1]}"

    def ieee(self, paper: dict) -> str:
        authors = self._format_authors_ieee(paper.get("authors", []))
        title = paper.get("title", "Untitled")
        year = paper.get("year", "n.d.")
        venue = paper.get("venue", "")
        doi = paper.get("doi", "")

        citation = f"{authors}, \"{title},\""
        if venue:
            citation += f" in {venue},"
        citation += f" {year}."
        if doi:
            citation += f" doi: {doi}."
        return citation

    def apa(self, paper: dict) -> str:
        authors = self._format_authors_apa(paper.get("authors", []))
        title = paper.get("title", "Untitled")
        year = paper.get("year", "n.d.")
        venue = paper.get("venue", "")
        doi = paper.get("doi", "")

        citation = f"{authors} ({year}). {title}."
        if venue:
            citation += f" {venue}."
        if doi:
            citation += f" https://doi.org/{doi}"
        return citation

    def mla(self, paper: dict) -> str:
        authors = self._format_authors_mla(paper.get("authors", []))
        title = paper.get("title", "Untitled")
        year = paper.get("year", "n.d.")
        venue = paper.get("venue", "")

        citation = f"{authors}. \"{title}.\""
        if venue:
            citation += f" {venue},"
        citation += f" {year}."
        return citation

    def chicago(self, paper: dict) -> str:
        authors = self._format_authors_mla(paper.get("authors", []))
        title = paper.get("title", "Untitled")
        year = paper.get("year", "n.d.")
        venue = paper.get("venue", "")
        doi = paper.get("doi", "")

        citation = f"{authors}. \"{title}.\""
        if venue:
            citation += f" {venue}"
        citation += f" ({year})."
        if doi:
            citation += f" https://doi.org/{doi}."
        return citation


if __name__ == "__main__":
    formatter = CitationFormatter()

    test_paper = {
        "title": "Deep Knowledge Tracing",
        "authors": ["Chris Piech", "Jonathan Spencer", "Jonathan Huang", "Surya Ganguli"],
        "year": 2015,
        "venue": "Advances in Neural Information Processing Systems",
        "doi": "10.5555/2969239.2969296"
    }

    print("=== Citation Formats ===\n")
    for style in ["ieee", "apa", "mla", "chicago"]:
        print(f"[{style.upper()}]")
        print(formatter.format(test_paper, style))
        print()