import tree_sitter_java
from tree_sitter import Language, Parser

from .base import InternalDependency, LangSupport

PARSER = Parser(Language(tree_sitter_java.language()))


class JavaLang(LangSupport):
    @property
    def parser(self) -> Parser:
        return PARSER

    @classmethod
    def extract_dependencies(
        cls, node, code: bytes, file_path: str, dependencies: list[InternalDependency]
    ) -> None:
        for child in node.children:
            if child.type == "import_declaration":
                import_path = cls.get_node_text(
                    child.child_by_field_name("source"), code
                )
                dependencies.append(
                    InternalDependency(file_path, import_path, "import")
                )
            elif (
                child.type == "class_declaration"
                or child.type == "interface_declaration"
            ):
                class_name = cls.get_node_text(child.child_by_field_name("name"), code)
                print(class_name)
                # Traverse class body to find type usages
                if class_name is not None:
                    cls.extract_java_type_usages(
                        child, code, file_path, class_name, dependencies
                    )
            else:
                cls.extract_dependencies(child, code, file_path, dependencies)

    @classmethod
    def extract_java_type_usages(
        cls,
        node,
        code: bytes,
        file_path: str,
        class_name: str,
        dependencies: list[InternalDependency],
    ):
        for child in node.children:
            if child.type == "type_identifier":
                type_name = cls.get_node_text(child, code)
                dependencies.append(
                    InternalDependency(class_name, type_name, "type_usage")
                )
            else:
                cls.extract_java_type_usages(
                    child, code, file_path, class_name, dependencies
                )
