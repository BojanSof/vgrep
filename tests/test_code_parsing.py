from vgrep.indexing.code_parsing import get_code_parser_for_extension


def test_get_code_parser_for_extension_returns_none_for_unknown_extension() -> None:
    assert get_code_parser_for_extension(".rb") is None


def test_get_code_parser_for_extension_uses_tree_sitter_factory(monkeypatch) -> None:
    captured_language_names: list[str] = []

    def fake_get_parser(language_name: str):
        captured_language_names.append(language_name)
        return object()

    monkeypatch.setattr(
        "vgrep.indexing.code_parsing._load_tree_sitter_parser_factory",
        lambda: fake_get_parser,
    )

    parser = get_code_parser_for_extension(".py")

    assert parser is not None
    assert captured_language_names == ["python"]


def test_get_code_parser_for_extension_uses_cpp_language_for_cpp_files(
    monkeypatch,
) -> None:
    captured_language_names: list[str] = []

    def fake_get_parser(language_name: str):
        captured_language_names.append(language_name)
        return object()

    monkeypatch.setattr(
        "vgrep.indexing.code_parsing._load_tree_sitter_parser_factory",
        lambda: fake_get_parser,
    )

    parser = get_code_parser_for_extension(".cpp")

    assert parser is not None
    assert captured_language_names == ["cpp"]
