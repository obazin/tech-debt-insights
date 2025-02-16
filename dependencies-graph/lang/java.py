from .base import LangSupport
from tree_sitter import Language, Parser
import tree_sitter_java


PARSER = Parser(Language(tree_sitter_java.language()))


class JavaLang(LangSupport):
    @property
    def parser(self) -> Parser:
        return PARSER

    @classmethod
    def extract_dependencies(
        cls, node, code: bytes, file_path: str, dependencies: list
    ) -> None:
        for child in node.children:
            if child.type == "import_declaration":
                import_path = cls.get_node_text(
                    child.child_by_field_name("source"), code
                )
                dependencies.append(
                    {"from": file_path, "to": import_path, "type": "import"}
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
        cls, node, code: bytes, file_path: str, class_name: str, dependencies: list
    ):
        for child in node.children:
            if child.type == "type_identifier":
                type_name = cls.get_node_text(child, code)
                dependencies.append(
                    {"from": class_name, "to": type_name, "type": "type_usage"}
                )
            else:
                cls.extract_java_type_usages(
                    child, code, file_path, class_name, dependencies
                )
