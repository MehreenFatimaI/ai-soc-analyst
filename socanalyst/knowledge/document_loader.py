import os

from socanalyst.knowledge.passage import Passage


class DocumentLoader:
    """Reads reference documents written as Markdown.

    Each file starts with "# <source name>" and "URL: <link>"; every "## <reference> | <title>" section is one passage.
    """

    def load_folder(self, folder: str) -> list[Passage]:
        passages = []
        for name in sorted(os.listdir(folder)):
            if name.endswith(".md"):
                with open(os.path.join(folder, name), encoding="utf-8") as file:
                    passages += self.parse(file.read())
        return passages

    def parse(self, markdown: str) -> list[Passage]:
        source, url = "", ""
        passages: list[Passage] = []
        heading, lines = None, []
        for line in markdown.splitlines() + ["## end"]:
            if line.startswith("## "):
                if heading:
                    passages.append(self._passage(heading, lines, source, url))
                heading, lines = line[3:], []
            elif line.startswith("# "):
                source = line[2:].strip()
            elif line.startswith("URL:") and heading is None:
                url = line[4:].strip()
            elif heading:
                lines.append(line)
        return passages

    @staticmethod
    def _passage(heading: str, lines: list[str], source: str, url: str) -> Passage:
        reference, _, title = heading.partition("|")
        return Passage(reference.strip(), title.strip(), source, url, " ".join(" ".join(lines).split()))
