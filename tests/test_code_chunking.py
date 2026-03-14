from pathlib import Path

from vgrep.indexing.code_chunking import create_code_symbol_chunks


class FakeNode:
    def __init__(
        self,
        node_type: str,
        start_byte: int,
        end_byte: int,
        start_line: int,
        end_line: int,
        children: list["FakeNode"] | None = None,
    ) -> None:
        self.type = node_type
        self.start_byte = start_byte
        self.end_byte = end_byte
        self.start_point = (start_line, 0)
        self.end_point = (end_line, 0)
        self.children = children or []


class FakeTree:
    def __init__(self, root_node: FakeNode) -> None:
        self.root_node = root_node


class FakeParser:
    def __init__(self, root_node: FakeNode) -> None:
        self.root_node = root_node

    def parse(self, source_bytes: bytes) -> FakeTree:
        _ = source_bytes
        return FakeTree(root_node=self.root_node)


def test_create_code_symbol_chunks_extracts_functions_and_classes() -> None:
    source_code = (
        "class Engine:\n"
        "    pass\n\n"
        "def run() -> None:\n"
        "    return None\n"
    )
    class_end = source_code.index("def run")
    function_start = class_end
    root_node = FakeNode(
        node_type="module",
        start_byte=0,
        end_byte=len(source_code),
        start_line=0,
        end_line=4,
        children=[
            FakeNode(
                node_type="class_definition",
                start_byte=0,
                end_byte=class_end,
                start_line=0,
                end_line=1,
            ),
            FakeNode(
                node_type="function_definition",
                start_byte=function_start,
                end_byte=len(source_code),
                start_line=3,
                end_line=4,
            ),
        ],
    )
    parser = FakeParser(root_node=root_node)

    chunk_records = create_code_symbol_chunks(
        file_path=Path("engine.py"),
        file_content=source_code,
        parser=parser,
    )

    assert len(chunk_records) == 2
    assert chunk_records[0].start_line == 1
    assert chunk_records[0].end_line == 2
    assert "class Engine" in chunk_records[0].text
    assert chunk_records[1].start_line == 4
    assert chunk_records[1].end_line == 5
    assert "def run" in chunk_records[1].text


def test_create_code_symbol_chunks_handles_javascript_symbol_nodes() -> None:
    source_code = (
        "class Queue {\n"
        "  constructor() {}\n"
        "}\n\n"
        "function startWorkers() {\n"
        "  return true;\n"
        "}\n"
    )
    function_start = source_code.index("function startWorkers")
    root_node = FakeNode(
        node_type="program",
        start_byte=0,
        end_byte=len(source_code),
        start_line=0,
        end_line=6,
        children=[
            FakeNode(
                node_type="class_declaration",
                start_byte=0,
                end_byte=function_start,
                start_line=0,
                end_line=2,
            ),
            FakeNode(
                node_type="function_declaration",
                start_byte=function_start,
                end_byte=len(source_code),
                start_line=4,
                end_line=6,
            ),
        ],
    )
    parser = FakeParser(root_node=root_node)

    chunk_records = create_code_symbol_chunks(
        file_path=Path("queue.js"),
        file_content=source_code,
        parser=parser,
    )

    assert len(chunk_records) == 2
    assert chunk_records[0].file_path == Path("queue.js")
    assert chunk_records[0].start_line == 1
    assert chunk_records[0].end_line == 3
    assert chunk_records[1].start_line == 5
    assert chunk_records[1].end_line == 7
    assert "startWorkers" in chunk_records[1].text


def test_create_code_symbol_chunks_handles_cpp_symbol_nodes() -> None:
    source_code = (
        "class Engine {\n"
        "};\n\n"
        "int run() {\n"
        "  return 1;\n"
        "}\n"
    )
    function_start = source_code.index("int run")
    root_node = FakeNode(
        node_type="translation_unit",
        start_byte=0,
        end_byte=len(source_code),
        start_line=0,
        end_line=5,
        children=[
            FakeNode(
                node_type="class_specifier",
                start_byte=0,
                end_byte=function_start,
                start_line=0,
                end_line=1,
            ),
            FakeNode(
                node_type="function_definition",
                start_byte=function_start,
                end_byte=len(source_code),
                start_line=3,
                end_line=5,
            ),
        ],
    )
    parser = FakeParser(root_node=root_node)

    chunk_records = create_code_symbol_chunks(
        file_path=Path("engine.cpp"),
        file_content=source_code,
        parser=parser,
    )

    assert len(chunk_records) == 2
    assert chunk_records[0].file_path == Path("engine.cpp")
    assert chunk_records[0].start_line == 1
    assert chunk_records[0].end_line == 2
    assert "class Engine" in chunk_records[0].text
    assert chunk_records[1].start_line == 4
    assert chunk_records[1].end_line == 6
    assert "int run" in chunk_records[1].text
