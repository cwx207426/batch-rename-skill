---
name: batch-rename
description: Batch file renaming with multiple strategies (enumerate, regex, strip, insert, case, date, trim, numbering, extension). Use when the user needs to rename multiple files at once — e.g., rename photos, clean up filenames, replace patterns, add numbering, change extensions, or standardize case.
---

# Batch Rename

## Quick Start

```bash
python3 scripts/rename.py <directory> --strategy <name> [options] --dry-run
```

Always run with `--dry-run` first so the user can review changes before applying.

## Strategy Selection

| User says | Strategy | Key flags |
|-----------|----------|-----------|
| "rename files as photo 01, 02, 03" | `enumerate` | `--prefix`, `--start-num`, `--padding` |
| "replace X with Y in filenames" | `regex` | `--pattern`, `--replacement` |
| "remove IMG_ prefix" | `strip` | `--prefix` |
| "add date to filenames" | `date` | `--date-fmt` |
| "change to lowercase/uppercase" | `case` | `--case lower\|upper\|title` |
| "change .jpeg to .jpg" | `extension` | `--ext` |
| "clean whitespace from names" | `trim` | — |
| "add numbering in front" | `numbering` | `--start-num`, `--sep` |
| "insert text at start" | `insert` | `--text`, `--position start` |

## Common Scenarios

### Photo batch rename
```bash
python3 scripts/rename.py ./photos --strategy enumerate --filter "*.jpg" --prefix vacation --dry-run
```

### Clean downloaded files
```bash
python3 scripts/rename.py ./downloads --strategy regex --pattern "[^a-zA-Z0-9_.-]" --replacement "_" --dry-run
```

### Standardize extensions
```bash
python3 scripts/rename.py ./images --strategy extension --filter="*.jpeg" --ext jpg --dry-run
```

### Add date prefix from file time
```bash
python3 scripts/rename.py ./exports --strategy date --filter "*.pdf" --date-fmt "%Y-%m-%d" --sep " - " --dry-run
```

### Recursive subdirectory processing
```bash
python3 scripts/rename.py ./project --strategy strip --prefix "old_" --recursive --dry-run
```

## Flags

- `--dry-run` — Preview only (always use first)
- `--filter "*.jpg"` — Only process matching files
- `--recursive` — Include subdirectories
- `--start-num 1` — Starting number for enumerate/numbering
- `--padding 3` — Zero-pad width (default 3)
- `--sep "_"` — Separator character (default _)
- `--date-fmt "%Y%m%d"` — strftime format for date strategy
- `--prefix` — Prefix for enumerate, or prefix to remove in strip
- `--suffix` — Suffix to remove in strip
- `--text` — Text to insert in insert strategy
- `--position` — `start`, `end`, or `index=N` for insert strategy
- `--case` — `lower`, `upper`, or `title` for case strategy
- `--ext` — New extension for extension strategy

## Safety

- Always use `--dry-run` first
- The script avoids overwriting by appending `_1`, `_2`, etc. on name conflicts
- The script prompts for confirmation before applying changes (non-dry-run)
- PIL (Pillow) is optional — only needed for EXIF date extraction; falls back to file mtime
