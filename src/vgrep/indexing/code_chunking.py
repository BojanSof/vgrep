from pathlib import Path

from vgrep.shared.types import ChunkRecord


SYMBOL_NODE_TYPES_BY_EXTENSION = {
    ".c": {"function_definition", "struct_specifier"},
    ".cc": {"function_definition", "class_specifier", "struct_specifier"},
    ".cpp": {"function_definition", "class_specifier", "struct_specifier"},
    ".cxx": {"function_definition", "class_specifier", "struct_specifier"},
    ".h": {"function_definition", "class_specifier", "struct_specifier"},
    ".hh": {"function_definition", "class_specifier", "struct_specifier"},
    ".hpp": {"function_definition", "class_specifier", "struct_specifier"},
    ".hxx": {"function_definition", "class_specifier", "struct_specifier"},
    ".py": {"function_definition", "class_definition"},
    ".js": {"function_declaration", "class_declaration", "method_definition"},
    ".ts": {"function_declaration", "class_declaration", "method_definition"},
    ".tsx": {"function_declaration", "class_declaration", "method_definition"},
}


def create_code_symbol_chunks(
    file_path: Path,
    file_content: str,
    parser,
) -> list[ChunkRecord]:
    source_bytes = file_content.encode("utf-8")
    syntax_tree = parser.parse(source_bytes)
    symbol_node_types = SYMBOL_NODE_TYPES_BY_EXTENSION.get(file_path.suffix.lower(), set())
    chunk_records: list[ChunkRecord] = []

    for syntax_node in _walk_syntax_nodes(syntax_tree.root_node):
        if syntax_node.type not in symbol_node_types:
            continue
        symbol_text = source_bytes[syntax_node.start_byte : syntax_node.end_byte].decode(
            "utf-8",
            errors="ignore",
        )
        if not symbol_text.strip():
            continue
        chunk_records.append(
            ChunkRecord(
                file_path=file_path,
                start_line=syntax_node.start_point[0] + 1,
                end_line=syntax_node.end_point[0] + 1,
                text=symbol_text.strip(),
            )
        )

    return chunk_records


def _walk_syntax_nodes(root_node):
    nodes_to_visit = [root_node]
    while nodes_to_visit:
        current_node = nodes_to_visit.pop()
        yield current_node
        nodes_to_visit.extend(reversed(current_node.children))
