from tree_sitter import Parser


SUPPORTED_CODE_LANGUAGE_BY_EXTENSION = {
    ".c": "c",
    ".cc": "cpp",
    ".cpp": "cpp",
    ".cxx": "cpp",
    ".h": "cpp",
    ".hh": "cpp",
    ".hpp": "cpp",
    ".hxx": "cpp",
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".tsx": "tsx",
}


def get_code_parser_for_extension(file_extension: str) -> Parser | None:
    language_name = SUPPORTED_CODE_LANGUAGE_BY_EXTENSION.get(file_extension.lower())
    if language_name is None:
        return None
    parser_factory = _load_tree_sitter_parser_factory()
    if parser_factory is None:
        return None
    try:
        return parser_factory(language_name)
    except Exception:
        return None


def _load_tree_sitter_parser_factory():
    try:
        from tree_sitter_languages import get_parser
    except ImportError:
        return None
    return get_parser
