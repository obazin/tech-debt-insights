import tree_sitter_javascript
from tree_sitter import Language, Parser

from .base import InternalDependency, LangSupport

PARSER = Parser(Language(tree_sitter_javascript.language()))


class JavascriptLang(LangSupport):
    @property
    def parser(self) -> Parser:
        return PARSER

    @classmethod
    def extract_dependencies(
        cls, node, code: bytes, file_path: str, dependencies: list[InternalDependency]
    ) -> None:
        for child in node.children:
            if child.type == "import_statement":
                import_path = cls.get_node_text(
                    child.child_by_field_name("source"), code
                )
                dependencies.append(
                    InternalDependency(file_path, import_path, "import")
                )
            elif child.type == "call_expression":
                # Check for require statements in CommonJS
                callee = child.child_by_field_name("function")
                if (
                    callee
                    and callee.type == "identifier"
                    and cls.get_node_text(callee, code) == "require"
                ):
                    argument = child.child_by_field_name("arguments").children[1]
                    import_path = cls.get_node_text(argument, code)
                    dependencies.append(
                        InternalDependency(file_path, import_path, "require")
                    )
            else:
                cls.extract_dependencies(child, code, file_path, dependencies)
