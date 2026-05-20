"""Tests for notes_mcp_server.py module."""

import json
from pathlib import Path
from unittest.mock import patch

import pytest

# Import the functions to test
from notes_mcp_server import (
    delete_note,
    list_notes,
    load_notes,
    save_note,
    save_notes,
    search_notes,
)


@pytest.fixture
def mock_notes_file(tmp_path: Path) -> Path:
    """Create a temporary notes file for testing."""
    notes_file = tmp_path / "notes.json"
    return notes_file


@pytest.fixture
def sample_notes() -> list[dict]:
    """Sample notes data for testing."""
    return [
        {
            "id": 1,
            "title": "Architecture Review",
            "content": "Found several performance bottlenecks",
            "tags": ["architecture", "performance"],
        },
        {
            "id": 2,
            "title": "Security Findings",
            "content": "Need to add input validation",
            "tags": ["security", "validation"],
        },
        {
            "id": 3,
            "title": "Code Quality",
            "content": "Missing type hints in several modules",
            "tags": ["quality", "typing"],
        },
    ]


class TestLoadNotes:
    """Test suite for load_notes function."""

    def test_load_notes_file_exists(
        self, mock_notes_file: Path, sample_notes: list[dict]
    ) -> None:
        """Test loading notes from existing file."""
        with patch("notes_mcp_server.NOTES_FILE", mock_notes_file):
            mock_notes_file.write_text(json.dumps(sample_notes))
            notes = load_notes()
            assert notes == sample_notes

    def test_load_notes_file_not_exists(self, mock_notes_file: Path) -> None:
        """Test loading notes when file doesn't exist."""
        with patch("notes_mcp_server.NOTES_FILE", mock_notes_file):
            notes = load_notes()
            assert notes == []

    def test_load_notes_corrupted_file(self, mock_notes_file: Path) -> None:
        """Test loading notes from corrupted JSON file."""
        with patch("notes_mcp_server.NOTES_FILE", mock_notes_file):
            mock_notes_file.write_text("invalid json content")
            notes = load_notes()
            assert notes == []


class TestSaveNotes:
    """Test suite for save_notes function."""

    def test_save_notes_success(
        self, mock_notes_file: Path, sample_notes: list[dict]
    ) -> None:
        """Test saving notes to file."""
        with patch("notes_mcp_server.NOTES_FILE", mock_notes_file):
            save_notes(sample_notes)
            assert mock_notes_file.exists()

            loaded_data = json.loads(mock_notes_file.read_text())
            assert loaded_data == sample_notes

    def test_save_notes_empty_list(self, mock_notes_file: Path) -> None:
        """Test saving empty notes list."""
        with patch("notes_mcp_server.NOTES_FILE", mock_notes_file):
            save_notes([])
            assert mock_notes_file.exists()

            loaded_data = json.loads(mock_notes_file.read_text())
            assert loaded_data == []


class TestSaveNote:
    """Test suite for save_note tool function."""

    def test_save_note_basic(self, mock_notes_file: Path) -> None:
        """Test saving a basic note."""
        with patch("notes_mcp_server.NOTES_FILE", mock_notes_file):
            result = save_note("Test Title", "Test Content")

            assert "Saved note: Test Title" in result

            notes = load_notes()
            assert len(notes) == 1
            assert notes[0]["title"] == "Test Title"
            assert notes[0]["content"] == "Test Content"
            assert notes[0]["id"] == 1

    def test_save_note_with_tags(self, mock_notes_file: Path) -> None:
        """Test saving a note with tags."""
        with patch("notes_mcp_server.NOTES_FILE", mock_notes_file):
            save_note("Tagged Note", "Content", ["tag1", "tag2"])

            notes = load_notes()
            assert notes[0]["tags"] == ["tag1", "tag2"]

    def test_save_note_incremental_ids(
        self, mock_notes_file: Path, sample_notes: list[dict]
    ) -> None:
        """Test that note IDs increment correctly."""
        with patch("notes_mcp_server.NOTES_FILE", mock_notes_file):
            save_notes(sample_notes)

            save_note("New Note", "New Content")

            notes = load_notes()
            assert len(notes) == 4
            assert notes[-1]["id"] == 4


class TestListNotes:
    """Test suite for list_notes tool function."""

    def test_list_notes_with_data(
        self, mock_notes_file: Path, sample_notes: list[dict]
    ) -> None:
        """Test listing notes when notes exist."""
        with patch("notes_mcp_server.NOTES_FILE", mock_notes_file):
            save_notes(sample_notes)
            notes = list_notes()
            assert notes == sample_notes

    def test_list_notes_empty(self, mock_notes_file: Path) -> None:
        """Test listing notes when no notes exist."""
        with patch("notes_mcp_server.NOTES_FILE", mock_notes_file):
            notes = list_notes()
            assert notes == []


class TestSearchNotes:
    """Test suite for search_notes tool function."""

    def test_search_notes_by_title(
        self, mock_notes_file: Path, sample_notes: list[dict]
    ) -> None:
        """Test searching notes by title."""
        with patch("notes_mcp_server.NOTES_FILE", mock_notes_file):
            save_notes(sample_notes)
            results = search_notes("Architecture")

            assert len(results) == 1
            assert results[0]["title"] == "Architecture Review"

    def test_search_notes_by_content(
        self, mock_notes_file: Path, sample_notes: list[dict]
    ) -> None:
        """Test searching notes by content."""
        with patch("notes_mcp_server.NOTES_FILE", mock_notes_file):
            save_notes(sample_notes)
            results = search_notes("validation")

            assert len(results) == 1
            assert results[0]["title"] == "Security Findings"

    def test_search_notes_by_tag(
        self, mock_notes_file: Path, sample_notes: list[dict]
    ) -> None:
        """Test searching notes by tag."""
        with patch("notes_mcp_server.NOTES_FILE", mock_notes_file):
            save_notes(sample_notes)
            results = search_notes("performance")

            assert len(results) == 1
            assert results[0]["tags"] == ["architecture", "performance"]

    def test_search_notes_case_insensitive(
        self, mock_notes_file: Path, sample_notes: list[dict]
    ) -> None:
        """Test that search is case-insensitive."""
        with patch("notes_mcp_server.NOTES_FILE", mock_notes_file):
            save_notes(sample_notes)

            results_lower = search_notes("security")
            results_upper = search_notes("SECURITY")
            results_mixed = search_notes("SeCuRiTy")

            assert results_lower == results_upper == results_mixed

    def test_search_notes_no_results(
        self, mock_notes_file: Path, sample_notes: list[dict]
    ) -> None:
        """Test searching with no matching results."""
        with patch("notes_mcp_server.NOTES_FILE", mock_notes_file):
            save_notes(sample_notes)
            results = search_notes("nonexistent")

            assert results == []

    def test_search_notes_partial_match(
        self, mock_notes_file: Path, sample_notes: list[dict]
    ) -> None:
        """Test searching with partial text match."""
        with patch("notes_mcp_server.NOTES_FILE", mock_notes_file):
            save_notes(sample_notes)
            results = search_notes("type")  # Should match "type hints" in content

            assert len(results) == 1
            assert results[0]["title"] == "Code Quality"


class TestDeleteNote:
    """Test suite for delete_note tool function."""

    def test_delete_note_success(
        self, mock_notes_file: Path, sample_notes: list[dict]
    ) -> None:
        """Test successful note deletion."""
        with patch("notes_mcp_server.NOTES_FILE", mock_notes_file):
            save_notes(sample_notes)

            result = delete_note(2)
            assert "Deleted note with ID 2" in result

            remaining_notes = load_notes()
            assert len(remaining_notes) == 2
            assert all(note["id"] != 2 for note in remaining_notes)

    def test_delete_note_nonexistent(
        self, mock_notes_file: Path, sample_notes: list[dict]
    ) -> None:
        """Test deleting a non-existent note."""
        with patch("notes_mcp_server.NOTES_FILE", mock_notes_file):
            save_notes(sample_notes)

            result = delete_note(999)
            assert "Error: Note with ID 999 not found" in result

            # Notes should remain unchanged
            remaining_notes = load_notes()
            assert len(remaining_notes) == 3

    def test_delete_all_notes(
        self, mock_notes_file: Path, sample_notes: list[dict]
    ) -> None:
        """Test deleting all notes one by one."""
        with patch("notes_mcp_server.NOTES_FILE", mock_notes_file):
            save_notes(sample_notes)

            for note_id in [1, 2, 3]:
                delete_note(note_id)

            remaining_notes = load_notes()
            assert remaining_notes == []
