from abc import ABC, abstractmethod
from tree_sitter import Parser


class LangSupport(ABC):
    @property
    @abstractmethod
    def parser(self) -> Parser:
        """Provide the parser instance for the language."""
        pass

    def parse(self, code: bytes, file_path: str, dependencies: list):
        tree = self.parser.parse(code)
        self.extract_dependencies(tree.root_node, code, file_path, dependencies)

    @classmethod
    @abstractmethod
    def extract_dependencies(
        cls, node, code: bytes, file_path: str, dependencies: list
    ) -> None:
        """Extract dependencies for the given language."""
        pass

    @staticmethod
    def get_node_text(node, code: bytes) -> str:
        if code is not None and node is not None:
            """Utility to get text content of a node."""
            return code[node.start_byte : node.end_byte].decode("utf-8")
        return ""
