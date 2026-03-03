# redditree

Render Reddit threads as ASCII trees. The CLI fetches Reddit JSON, parses the nested comment structure, and prints it using the familiar `tree` layout.

## Installation

Create a virtual environment with Python 3.10+, then install the package in editable mode:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

This installs the `redditree` command.

## Usage

```
redditree [OPTIONS] URL
```

Example commands:

```bash
# Basic usage
redditree https://www.reddit.com/r/Python/comments/abc123/title/

# Limit depth and total comments
redditree --depth 3 --limit 20 https://www.reddit.com/r/Python/comments/abc123/title/

# Print full comment text and save to a file
redditree --full --output thread.txt https://www.reddit.com/r/Python/comments/abc123/title/
```

### Options

- `--depth N` – limit the reply depth (default 5). Use `0` to hide comments entirely.
- `--limit N` – maximum number of comments to render (default 50).
- `--output FILE` – write the rendered tree to FILE instead of stdout.
- `--full` – show full comment text instead of truncating to ~80 characters.
- `--version`, `-h/--help` – show version or help text.

### Notes

- redditree automatically appends `.json` to Reddit URLs and sends a User-Agent header to avoid rate limits.
- Deleted/removed comments show `[deleted]` or `[removed]` placeholders.
- "More comments" markers appear as `[X more replies]` and are not expanded further.
- Cancelling with Ctrl+C exits cleanly with a short message.

## Development

Run the CLI from the project root without installing by using Python directly:

```bash
python -m redditree.cli --help
```

Formatting matches standard Python tooling; no additional steps are required.
