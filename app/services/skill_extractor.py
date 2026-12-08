import json
import re
import unicodedata
from pathlib import Path

from spacy.language import Language
from spacy.matcher import PhraseMatcher
from spacy.util import filter_spans


CATALOG_PATH = Path(__file__).resolve().parents[1] / "data" / "skills.json"


def _matching_form(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).casefold()
    # Separate list punctuation consistently in both catalog phrases and input.
    text = re.sub(r"([,;/|()])", r" \1 ", text)
    # Separate a sentence-ending period while preserving .NET and Node.js.
    text = re.sub(r"(?<=\w)\.(?=\s|$)", " . ", text)
    return " ".join(text.split())


class SkillExtractor:
    def __init__(self, nlp: Language, catalog_path: Path = CATALOG_PATH):
        self.nlp = nlp
        self.matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))

        for skill in catalog:
            name = skill["name"]
            phrases = [name, *skill["aliases"]]
            patterns = [nlp.make_doc(_matching_form(phrase)) for phrase in phrases]
            self.matcher.add(name, patterns)

    def extract(self, text: str) -> list[str]:
        doc = self.nlp.make_doc(_matching_form(text))
        spans = self.matcher(doc, as_spans=True)
        # Prefer "Docker Compose" over counting "Docker" at the same position.
        names = {span.label_ for span in filter_spans(spans)}
        return sorted(names, key=str.casefold)
