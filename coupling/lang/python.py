import tree_sitter_python
from tree_sitter import Language, Parser

from .base import InternalDependency, LangSupport

PARSER = Parser(Language(tree_sitter_python.language()))


class PythonLang(LangSupport):
    @property
    def parser(self) -> Parser:
        return PARSER

    @classmethod
    def extract_dependencies(
        cls, node, code: bytes, file_path: str, dependencies: list[InternalDependency]
    ) -> None:
        for child in node.children:
            if child.type == "import_statement":
                for name in child.named_children:
                    module_name = cls.get_node_text(name, code)
                    dependencies.append(
                        InternalDependency(file_path, module_name, "import")
                    )
            elif child.type == "import_from_statement":
                module_name = cls.get_node_text(
                    child.child_by_field_name("module_name"), code
                )
                dependencies.append(
                    InternalDependency(file_path, module_name, "from_import")
                )
            else:
                cls.extract_dependencies(child, code, file_path, dependencies)
