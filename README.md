# Batch Rename Skill

🔧 OpenClaw / LobsterAI skill for batch file renaming with 9 strategies.

## Strategies

| Strategy | Use Case |
|----------|----------|
| `enumerate` | Rename to sequential numbers with prefix |
| `regex` | Find and replace patterns in filenames |
| `strip` | Remove prefixes or suffixes |
| `insert` | Insert text at start, end, or position |
| `case` | Change to lower/upper/title case |
| `date` | Prepend date from EXIF or file mtime |
| `trim` | Trim whitespace or specific characters |
| `numbering` | Add sequential numbering to existing names |
| `extension` | Change file extensions |

## Quick Example

```bash
# Preview rename
python3 scripts/rename.py ./photos --strategy enumerate --filter "*.jpg" --prefix vacation --dry-run

# Apply
python3 scripts/rename.py ./photos --strategy enumerate --filter "*.jpg" --prefix vacation
```

## Install

Copy the `batch-rename` folder to your skills directory:

```
~/AppData/Roaming/LobsterAI/SKILLs/batch-rename/
```

Or use `batch-rename.skill` to install automatically.

## License

MIT
