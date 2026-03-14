# Project Specification: vgrep (Vector Grep)

## 1. Overview
`vgrep` is a command-line tool written in Python that enables semantic search across local text and code directories. It uses natural language processing to find conceptually related code snippets or notes, operating entirely locally to ensure maximum privacy and zero cloud costs.

## 2. Tech Stack
* **Language:** Python 3.10+
* **CLI Framework:** `Typer` (for intuitive argument parsing) and `Rich` (for beautiful terminal formatting and syntax highlighting).
* **Embedding Model:** `sentence-transformers` (specifically `all-MiniLM-L6-v2` for a balance of speed and accuracy).
* **Vector Database:** `ChromaDB` (local, lightweight, persistent vector storage).
* **Parsing/Chunking:** `tree-sitter` (for intelligent code chunking) and standard regex/string splitting for markdown and plain text.

## 3. Core Architecture

### 3.1. Indexing Engine (`vgrep index`)
* **File Traversal:** Recursively walks directories, respecting `.gitignore` and `.vgrepignore` files.
* **Chunking Strategy:**
    * *Code files (`.py`, `.js`, etc.):* Uses `tree-sitter` to extract functions and classes to maintain semantic context.
    * *Text files (`.md`, `.txt`):* Splits by paragraphs or Markdown headers.
* **Embedding Generation:** Converts chunks into vector embeddings via the local model.
* **Storage:** Saves embeddings, metadata (file path, line numbers), and original text chunks into the local ChromaDB instance stored in a `.vgrep/` directory at the project root.

### 3.2. Search Engine (`vgrep search`)
* **Query Embedding:** Converts the user's natural language string into a vector using the same model.
* **Retrieval:** Performs an approximate nearest neighbor (ANN) search in ChromaDB.
* **Formatting:** Uses `Rich` to display the file path, line numbers, and a syntax-highlighted snippet of the matching chunk.

## 4. Coding Standards & Style
* **Self-Documenting Code:** The codebase should rely on highly descriptive variable and function names rather than inline comments. Unnecessary comments that just repeat what the code is doing should be strictly avoided.
* **Clean Architecture:** Keep the CLI interface layer strictly separated from the core indexing and embedding logic so the components remain easily testable.

## 5. MVP Milestones
1.  **Phase 1: Basic Scaffolding:** Set up Typer CLI commands (`init`, `index`, `search`).
2.  **Phase 2: Naive Indexing & Search:** Implement file reading (naive fixed-size chunking), generate embeddings, and store/retrieve from ChromaDB.
3.  **Phase 3: Smart Chunking:** Integrate `tree-sitter` for accurate code parsing.
4.  **Phase 4: Optimization:** Implement a lightweight background daemon to keep the embedding model loaded in memory, eliminating the 2-3 second boot delay on every search.

## 6. Non-Functional Requirements
* **Privacy:** No data leaves the local machine.
* **Speed:** Search queries (once the model is loaded) should return in < 500ms.
