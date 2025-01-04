from .base import LangSupport
from tree_sitter import Parser, Language
import tree_sitter_javascript

PARSER = Parser(Language(tree_sitter_javascript.language()))


class JavascriptLang(LangSupport):
    @property
    def parser(self) -> Parser:
        return PARSER

    @classmethod
    def extract_dependencies(
        cls, node, code: bytes, file_path: str, dependencies: list
    ) -> None:
        for child in node.children:
            if child.type == "import_statement":
                import_path = cls.get_node_text(
                    child.child_by_field_name("source"), code
                )
                dependencies.append(
                    {"from": file_path, "to": import_path, "type": "import"}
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
                        {"from": file_path, "to": import_path, "type": "require"}
                    )
            else:
                cls.extract_javascript_dependencies(
                    child, code, file_path, dependencies
                )

