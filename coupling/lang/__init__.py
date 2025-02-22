import os
from dataclasses import dataclass

from . import java, javascript, python, rust, typescript
from .base import LangSupport


# TODO: use this class instead of list of dict of strings
@dataclass
class InternalDependency:
    inside: str
    to: str
    dependency_type: str


class LanguageRegistry:
    _registry = {
        ".java": java.JavaLang,
        ".rs": rust.RustLang,
        ".js": javascript.JavascriptLang,
        ".ts": typescript.TypescriptLang,
        ".py": python.PythonLang,
    }
    _instances: dict[str, LangSupport] = {}

    @classmethod
    def get_language(cls, language_key: str) -> LangSupport:
        if language_key in cls._instances:
            return cls._instances[language_key]
        if language_key in cls._registry:
            cls._instances[language_key] = cls._registry[language_key]()
            return cls._instances[language_key]
        raise ValueError(f"Language '{language_key}' is not supported.")


def parse_project(project_path) -> list[dict[str, str]]:
    dependencies: list[dict[str, str]] = []
    for root, _, files in os.walk(project_path):
        for file in files:
            file_extension = os.path.splitext(file)[1]
            try:
                language = LanguageRegistry.get_language(file_extension)
            except ValueError:
                continue  # Skip unsupported file extensions
            if language:
                file_path = os.path.join(root, file)
                with open(file_path, "rb") as f:
                    code = f.read()
                language.parse(code, file_path, dependencies)
    for dependency in dependencies:
        dependency["from"] = str(dependency["from"]).replace(project_path, "")
        dependency["to"] = str(dependency["to"]).replace(project_path, "")
    return dependencies
