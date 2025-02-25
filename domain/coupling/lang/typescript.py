import tree_sitter_typescript
from tree_sitter import Language, Parser

from . import javascript
from .base import InternalDependency, LangSupport

PARSER = Parser(Language(tree_sitter_typescript.language_typescript()))


class TypescriptLang(LangSupport):
    @property
    def parser(self) -> Parser:
        return PARSER

    @classmethod
    def extract_dependencies(
        cls, node, code: bytes, file_path: str, dependencies: list[InternalDependency]
    ) -> None:
        javascript.JavascriptLang.extract_dependencies(
            node, code, file_path, dependencies
        )
