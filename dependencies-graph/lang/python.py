from .base import LangSupport
from tree_sitter import Parser, Language
import tree_sitter_python

PARSER = Parser(Language(tree_sitter_python.language()))


class PythonLang(LangSupport):
    @property
    def parser(self) -> Parser:
        return PARSER

    @classmethod
    def extract_dependencies(
        cls, node, code: bytes, file_path: str, dependencies: list
    ) -> None:
        for child in node.children:
            if child.type == "import_statement":
                for name in child.named_children:
                    module_name = cls.get_node_text(name, code)
                    dependencies.append(
                        {"from": file_path, "to": module_name, "type": "import"}
                    )
            elif child.type == "import_from_statement":
                module_name = cls.get_node_text(
                    child.child_by_field_name("module_name"), code
                )
                dependencies.append(
                    {"from": file_path, "to": module_name, "type": "from_import"}
                )
            else:
                cls.extract_dependencies(child, code, file_path, dependencies)
