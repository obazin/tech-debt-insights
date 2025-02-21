from .base import LangSupport
from tree_sitter import Parser, Language
import tree_sitter_rust

PARSER = Parser(Language(tree_sitter_rust.language()))


class RustLang(LangSupport):
    @property
    def parser(self) -> Parser:
        return PARSER

    @classmethod
    def extract_dependencies(
        cls, node, code: bytes, file_path: str, dependencies: list
    ) -> None:
        for child in node.children:
            if child.type == "use_declaration":
                use_path = cls.get_node_text(
                    child.child_by_field_name("argument"), code
                )
                dependencies.append({"from": file_path, "to": use_path, "type": "use"})
            elif child.type == "struct_item" or child.type == "enum_item":
                item_name = cls.get_node_text(child.child_by_field_name("name"), code)
                cls.extract_rust_type_usages(
                    child, code, file_path, item_name, dependencies
                )
            else:
                cls.extract_dependencies(child, code, file_path, dependencies)

    @classmethod
    def extract_rust_type_usages(
        cls, node, code: bytes, file_path: str, item_name: str, dependencies: list
    ):
        for child in node.children:
            if child.type == "type_identifier":
                type_name = cls.get_node_text(child, code)
                dependencies.append(
                    {"from": item_name, "to": type_name, "type": "type_usage"}
                )
            else:
                cls.extract_rust_type_usages(
                    child, code, file_path, item_name, dependencies
                )
