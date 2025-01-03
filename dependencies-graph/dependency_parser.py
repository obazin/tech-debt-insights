from tree_sitter import Language, Parser
import tree_sitter_python
import tree_sitter_java
import tree_sitter_javascript
import tree_sitter_typescript
import os

PYTHON_LANGUAGE = Language(tree_sitter_python.language())
PYTHON_PARSER = Parser(PYTHON_LANGUAGE)
JAVA_LANGUAGE = Language(tree_sitter_java.language())
JAVA_PARSER = Parser(JAVA_LANGUAGE)
JAVASCRIPT_LANGUAGE = Language(tree_sitter_javascript.language())
JAVASCRIPT_LANGUAGE_PARSER = Parser(JAVASCRIPT_LANGUAGE)
TYPESCRIPT_LANGUAGE = Language(tree_sitter_typescript.language_typescript())
TYPESCRIPT_PARSER = Parser(TYPESCRIPT_LANGUAGE)

parsers = {
    "java": JAVA_PARSER,
    "javascript": JAVASCRIPT_LANGUAGE_PARSER,
    "typescript": TYPESCRIPT_PARSER,
    "python": PYTHON_PARSER,
}


def get_language(file_extension):
    extension_mapping = {
        ".java": "java",
        ".rs": "rust",
        ".js": "javascript",
        ".ts": "typescript",
        ".py": "python",
    }
    return extension_mapping.get(file_extension, None)


def parse_project(project_path):
    dependencies = []
    for root, _, files in os.walk(project_path):
        for file in files:
            file_extension = os.path.splitext(file)[1]
            language = get_language(file_extension)
            if language:
                file_path = os.path.join(root, file)
                with open(file_path, "rb") as f:
                    code = f.read()
                parser = parsers[language]
                tree = parser.parse(code)
                extract_dependencies(tree, code, language, file_path, dependencies)
    return dependencies


def extract_dependencies(tree, code, language, file_path, dependencies):
    root_node = tree.root_node
    if language == "java":
        extract_java_dependencies(root_node, code, file_path, dependencies)
    elif language == "rust":
        extract_rust_dependencies(root_node, code, file_path, dependencies)
    elif language == "javascript":
        extract_javascript_dependencies(root_node, code, file_path, dependencies)
    elif language == "typescript":
        extract_typescript_dependencies(root_node, code, file_path, dependencies)
    elif language == "python":
        extract_python_dependencies(root_node, code, file_path, dependencies)


def extract_java_dependencies(node, code, file_path, dependencies):
    # Identify import declarations and type usages
    for child in node.children:
        if child.type == "import_declaration":
            import_path = get_node_text(child.child_by_field_name("source"), code)
            dependencies.append(
                {"from": file_path, "to": import_path, "type": "import"}
            )
        elif child.type == "class_declaration" or child.type == "interface_declaration":
            class_name = get_node_text(child.child_by_field_name("name"), code)
            # Traverse class body to find type usages
            extract_java_type_usages(child, code, file_path, class_name, dependencies)
        else:
            extract_java_dependencies(child, code, file_path, dependencies)


def extract_java_type_usages(node, code, file_path, class_name, dependencies):
    for child in node.children:
        if child.type == "type_identifier":
            type_name = get_node_text(child, code)
            dependencies.append(
                {"from": class_name, "to": type_name, "type": "type_usage"}
            )
        else:
            extract_java_type_usages(child, code, file_path, class_name, dependencies)


def extract_rust_dependencies(node, code, file_path, dependencies):
    for child in node.children:
        if child.type == "use_declaration":
            use_path = get_node_text(child.child_by_field_name("argument"), code)
            dependencies.append({"from": file_path, "to": use_path, "type": "use"})
        elif child.type == "struct_item" or child.type == "enum_item":
            item_name = get_node_text(child.child_by_field_name("name"), code)
            extract_rust_type_usages(child, code, file_path, item_name, dependencies)
        else:
            extract_rust_dependencies(child, code, file_path, dependencies)


def extract_rust_type_usages(node, code, file_path, item_name, dependencies):
    for child in node.children:
        if child.type == "type_identifier":
            type_name = get_node_text(child, code)
            dependencies.append(
                {"from": item_name, "to": type_name, "type": "type_usage"}
            )
        else:
            extract_rust_type_usages(child, code, file_path, item_name, dependencies)


def extract_javascript_dependencies(node, code, file_path, dependencies):
    for child in node.children:
        if child.type == "import_statement":
            import_path = get_node_text(child.child_by_field_name("source"), code)
            dependencies.append(
                {"from": file_path, "to": import_path, "type": "import"}
            )
        elif child.type == "call_expression":
            # Check for require statements in CommonJS
            callee = child.child_by_field_name("function")
            if (
                callee
                and callee.type == "identifier"
                and get_node_text(callee, code) == "require"
            ):
                argument = child.child_by_field_name("arguments").children[1]
                import_path = get_node_text(argument, code)
                dependencies.append(
                    {"from": file_path, "to": import_path, "type": "require"}
                )
        else:
            extract_javascript_dependencies(child, code, file_path, dependencies)


def extract_typescript_dependencies(node, code, file_path, dependencies):
    # TypeScript syntax is similar, but includes type annotations
    extract_javascript_dependencies(node, code, file_path, dependencies)
    # Additional extraction for type annotations can be added here


def extract_python_dependencies(node, code, file_path, dependencies):
    for child in node.children:
        if child.type == "import_statement":
            for name in child.named_children:
                module_name = get_node_text(name, code)
                dependencies.append(
                    {"from": file_path, "to": module_name, "type": "import"}
                )
        elif child.type == "import_from_statement":
            module_name = get_node_text(child.child_by_field_name("module_name"), code)
            dependencies.append(
                {"from": file_path, "to": module_name, "type": "from_import"}
            )
        else:
            extract_python_dependencies(child, code, file_path, dependencies)


def get_node_text(node, code):
    return code[node.start_byte : node.end_byte].decode("utf-8")
