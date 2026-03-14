# vgrep

`vgrep` is a local semantic search CLI for code and notes. It builds an embedding index on your machine and lets you query your project with natural language.

## What It Is

`vgrep` is designed for fast, local project search when keyword grep is not enough.

- Local-first: embeddings and index data stay on your machine.
- Language-flexible indexing: text files are indexed even when extensions are unknown.
- Code-aware chunking where available: known languages use tree-sitter-based symbol chunking; other files fall back to fixed-size chunking.
- Ignore-aware traversal: respects `.gitignore` and `.vgrepignore`.

Index data is stored under `.vgrep/` in the project root.

## Installation

Recommended global install with `uv tool`:

```bash
uv tool install .
vgrep --help
```

Alternative global install with `pipx`:

```bash
pipx install .
vgrep --help
```

Local editable install for development:

```bash
uv venv
source .venv/bin/activate
uv pip install -e .
vgrep --help
```

## Usage

1. Initialize vgrep storage in a project:

```bash
uv run vgrep init .
```

2. Build or refresh the semantic index:

```bash
uv run vgrep index .
```

3. Search using natural language:

```bash
uv run vgrep search "database connection pooling logic"
```

Common options:

```bash
# Run embeddings in-process instead of daemon mode
uv run vgrep index . --no-daemon

# Search a specific project root
uv run vgrep search "queue retries" --project-root /path/to/project

# Adjust result count
uv run vgrep search "authentication flow" --limit 20
```

## Development

Install dependencies:

```bash
uv sync --extra dev
```

Initialize local vgrep storage in this repo:

```bash
uv run vgrep init .
```

Run local quality checks:

```bash
uv run ruff check src tests
uv run python -m pytest -q
```

Minimal CI baseline:

```bash
uv sync --extra dev
uv run ruff check src tests
uv run python -m pytest -q
```
