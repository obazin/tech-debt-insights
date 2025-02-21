from .base import LangSupport
from . import javascript
from tree_sitter import Parser, Language
import tree_sitter_typescript

PARSER = Parser(Language(tree_sitter_typescript.language_typescript()))


class TypescriptLang(LangSupport):
    @property
    def parser(self) -> Parser:
        return PARSER

    @classmethod
    def extract_dependencies(
        cls, node, code: bytes, file_path: str, dependencies: list
    ) -> None:
        javascript.JavascriptLang.extract_dependencies(
            node, code, file_path, dependencies
        )

