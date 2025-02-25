import os

from . import java, javascript, python, rust, typescript
from .base import InternalDependency, LangSupport


class LanguageRegistry:
    _registry: dict[str, type[LangSupport]] = {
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


def parse_project(project_path) -> list[InternalDependency]:
    dependencies: list[InternalDependency] = []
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
        dependency.from_file = str(dependency.from_file).replace(project_path, "")
        dependency.to_file = str(dependency.to_file).replace(project_path, "")
    return dependencies
