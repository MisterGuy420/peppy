"""Basic tests for Peppy."""

import pytest
from pathlib import Path
from peppy import CodebaseIndexer, CodebaseSearcher
from peppy.cache import IndexCache


def test_cache_initialization():
    """Test that cache can be initialized."""
    cache = IndexCache()
    assert cache.cache_dir.exists()


def test_indexer_initialization():
    """Test that indexer can be initialized."""
    indexer = CodebaseIndexer()
    assert indexer is not None
    assert indexer.parser is not None


def test_searcher_initialization():
    """Test that searcher can be initialized."""
    searcher = CodebaseSearcher()
    assert searcher is not None


def test_extension_detection():
    """Test language detection from file extensions."""
    from peppy.parsers import CodeParser

    parser = CodeParser()
    assert parser.get_language_from_extension("test.py") == "python"
    assert parser.get_language_from_extension("test.js") == "javascript"
    assert parser.get_language_from_extension("test.ts") == "typescript"
    assert parser.get_language_from_extension("test.go") == "go"
    assert parser.get_language_from_extension("test.rs") == "rust"
    assert parser.get_language_from_extension("test.java") == "java"


def test_index_codebase_in_temporary_directory(tmp_path):
    """Test indexing a small deterministic temporary codebase."""
    indexer = CodebaseIndexer()

    test_file = tmp_path / "sample.py"
    test_file.write_text("def hello():\n    return 'world'\n", encoding="utf-8")

    index = indexer.index_codebase(tmp_path, force_reindex=True)

    assert index is not None
    assert "total_files" in index
    assert "symbol_count" in index
    assert index["total_files"] >= 1


def test_search_symbols(tmp_path):
    """Test symbol search functionality on a controlled codebase."""
    indexer = CodebaseIndexer()
    searcher = CodebaseSearcher()

    test_file = tmp_path / "sample.py"
    test_file.write_text("class CodebaseIndexer:\n    pass\n", encoding="utf-8")

    # Index first
    indexer.index_codebase(tmp_path, force_reindex=True)

    # Search for a symbol that should exist
    results = searcher.search_symbols(tmp_path, "CodebaseIndexer", use_regex=False)

    assert results is not None
    assert len(results) > 0
    assert any(r.get("name") == "CodebaseIndexer" for r in results)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
