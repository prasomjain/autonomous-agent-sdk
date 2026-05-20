"""Custom MCP server for persistent note storage and retrieval."""

import json
from pathlib import Path

from mcp.server.fastmcp import FastMCP

# ============================================================
# MCP SERVER INITIALIZATION
# ============================================================

mcp = FastMCP("notes-memory-server")


# ============================================================
# STORAGE SETUP
# ============================================================

ROOT_DIR = Path(__file__).parent.resolve()
DATA_DIR = ROOT_DIR / "notes_data"
DATA_DIR.mkdir(exist_ok=True)

NOTES_FILE = DATA_DIR / "notes.json"


# ============================================================
# HELPER FUNCTIONS
# ============================================================


def load_notes() -> list[dict]:
    """
    Load notes from persistent storage.
    """

    if not NOTES_FILE.exists():
        return []

    try:
        with open(NOTES_FILE, encoding="utf-8") as f:
            data: list[dict] = json.load(f)
            return data

    except Exception:
        return []



def save_notes(notes: list[dict]) -> None:
    """
    Persist notes to disk.
    """

    with open(NOTES_FILE, "w", encoding="utf-8") as f:
        json.dump(notes, f, indent=2)


# ============================================================
# MCP TOOLS
# ============================================================


@mcp.tool()
def save_note(title: str, content: str, tags: list[str] | None = None) -> str:
    """
    Save a persistent note into the memory system.

    Useful for:
    - architecture findings
    - debugging observations
    - implementation ideas
    - repository insights
    - future improvements

    Args:
        title: Note title
        content: Note content/body
        tags: Optional list of tags for categorization

    Returns:
        Confirmation message with note title
    """
    if not title or not title.strip():
        return "Error: Title cannot be empty"

    if not content or not content.strip():
        return "Error: Content cannot be empty"

    notes = load_notes()

    note = {
        "id": len(notes) + 1,
        "title": title.strip(),
        "content": content.strip(),
        "tags": tags if tags is not None else [],
    }

    notes.append(note)
    save_notes(notes)

    return f"Saved note: {title}"


@mcp.tool()
def list_notes() -> list[dict]:
    """
    Return all stored notes.

    Returns:
        List of all notes with their metadata
    """
    return load_notes()


@mcp.tool()
def search_notes(query: str) -> list[dict]:
    """
    Search notes by keyword.

    Args:
        query: Search term (case-insensitive, searches title, content, and tags)

    Returns:
        List of matching notes
    """
    if not query or not query.strip():
        return []

    notes = load_notes()

    query = query.strip().lower()

    results = []

    for note in notes:

        searchable_text = (
            note.get("title", "") + " " +
            note.get("content", "") + " " +
            " ".join(note.get("tags", []))
        ).lower()

        if query in searchable_text:
            results.append(note)

    return results


@mcp.tool()
def delete_note(note_id: int) -> str:
    """
    Delete a note by ID.

    Args:
        note_id: ID of the note to delete

    Returns:
        Confirmation message
    """
    if note_id <= 0:
        return "Error: Note ID must be positive"

    notes = load_notes()

    original_count = len(notes)
    filtered_notes = [n for n in notes if n["id"] != note_id]

    if len(filtered_notes) == original_count:
        return f"Error: Note with ID {note_id} not found"

    save_notes(filtered_notes)

    return f"Deleted note with ID {note_id}"


# ============================================================
# SERVER ENTRYPOINT
# ============================================================


if __name__ == "__main__":
    print("Starting Notes MCP Server...")
    mcp.run()

