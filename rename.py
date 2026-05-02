#!/usr/bin/env python3
"""
Batch file renamer with multiple strategies.

Usage:
  python rename.py <directory> --strategy <name> [options]

Strategies:
  enumerate    - Rename to prefixed numbers (e.g., "photo_001.jpg")
  regex        - Regex find-and-replace (--pattern, --replacement)
  strip        - Remove prefix/suffix (--prefix, --suffix)
  insert       - Insert text at position (--text, --position)
  case         - Change case (--case lower|upper|title)
  date         - Prepend/append date from EXIF or file mtime
  trim         - Trim whitespace or specific chars
  numbering    - Add sequential numbering to existing names
  extension    - Change all extensions

Options:
  --strategy     Rename strategy (enumerate|regex|strip|insert|case|date|trim|numbering|extension)
  --pattern      Regex pattern (for regex strategy)
  --replacement  Replacement string (for regex strategy)
  --prefix       Prefix to add/remove
  --suffix       Suffix to add/remove
  --text         Text to insert
  --position     Insert position (start|end|index=N)
  --case         Target case (lower|upper|title)
  --date-fmt     Date format (default: %Y%m%d)
  --ext          New extension (for extension strategy)
  --filter       Glob filter (e.g., "*.jpg")
  --dry-run      Preview changes without renaming
  --recursive    Process subdirectories
  --start-num    Starting number for enumeration (default: 1)
  --padding      Number padding width (default: 3)
  --sep          Separator between prefix and number (default: "_")

Examples:
  # Enumerate all jpg files as photo_001, photo_002, ...
  python rename.py ./photos --strategy enumerate --filter "*.jpg" --prefix photo --dry-run

  # Replace spaces with underscores
  python rename.py ./docs --strategy regex --pattern " " --replacement "_" --dry-run

  # Remove "IMG_" prefix from all files
  python rename.py ./photos --strategy strip --prefix "IMG_" --dry-run

  # Add date prefix from file mtime
  python rename.py ./photos --strategy date --filter "*.jpg" --dry-run

  # Change all .jpeg to .jpg
  python rename.py ./photos --strategy extension --ext jpg --filter "*.jpeg" --dry-run
"""

import os
import re
import sys
import glob
import fnmatch
import argparse
import datetime
from pathlib import Path

# Try to load EXIF date (optional PIL dependency)
HAS_PIL = False
try:
    from PIL import Image
    from PIL.ExifTags import TAGS
    HAS_PIL = True
except ImportError:
    pass


def get_exif_date(filepath):
    """Extract original date from EXIF, fall back to mtime."""
    if HAS_PIL:
        try:
            img = Image.open(filepath)
            exif = img._getexif()
            if exif:
                for tag_id, value in exif.items():
                    tag = TAGS.get(tag_id, tag_id)
                    if tag == 'DateTimeOriginal':
                        return datetime.datetime.strptime(value, '%Y:%m:%d %H:%M:%S')
        except Exception:
            pass
    # Fallback to mtime
    ts = os.path.getmtime(filepath)
    return datetime.datetime.fromtimestamp(ts)


def get_files(directory, filter_pattern, recursive):
    """Get list of files to process."""
    directory = Path(directory)
    if not directory.is_dir():
        print(f"Error: '{directory}' is not a directory")
        sys.exit(1)

    if recursive:
        pattern = f"**/{filter_pattern or '*'}"
    else:
        pattern = filter_pattern or '*'

    files = []
    for p in sorted(directory.glob(pattern)):
        if p.is_file():
            files.append(p)

    return files


def apply_strategy(files, args):
    """Generate (old_path, new_name) pairs based on strategy."""
    results = []

    for i, filepath in enumerate(files):
        old_stem = filepath.stem
        old_ext = filepath.suffix

        if args.strategy == 'enumerate':
            num = args.start_num + i
            prefix = args.prefix or 'file'
            pad = f"{{:0{args.padding}d}}"
            new_stem = f"{prefix}{args.sep}{pad.format(num)}"

        elif args.strategy == 'regex':
            if not args.pattern:
                print("Error: --pattern required for regex strategy")
                sys.exit(1)
            replacement = args.replacement or ''
            new_stem = re.sub(args.pattern, replacement, old_stem)
            if new_stem == old_stem:
                continue  # No change

        elif args.strategy == 'strip':
            new_stem = old_stem
            if args.prefix and new_stem.startswith(args.prefix):
                new_stem = new_stem[len(args.prefix):]
            if args.suffix and new_stem.endswith(args.suffix):
                new_stem = new_stem[:-len(args.suffix)]

        elif args.strategy == 'insert':
            text = args.text or ''
            if args.position == 'start':
                new_stem = text + old_stem
            elif args.position == 'end':
                new_stem = old_stem + text
            elif args.position and args.position.startswith('index='):
                idx = int(args.position.split('=')[1])
                new_stem = old_stem[:idx] + text + old_stem[idx:]
            else:
                new_stem = text + old_stem

        elif args.strategy == 'case':
            if args.case == 'lower':
                new_stem = old_stem.lower()
            elif args.case == 'upper':
                new_stem = old_stem.upper()
            elif args.case == 'title':
                new_stem = old_stem.title()
            else:
                new_stem = old_stem.lower()

        elif args.strategy == 'date':
            dt = get_exif_date(str(filepath))
            date_str = dt.strftime(args.date_fmt or '%Y%m%d')
            new_stem = f"{date_str}{args.sep}{old_stem}"

        elif args.strategy == 'trim':
            new_stem = old_stem.strip(args.prefix)
            if not new_stem:
                new_stem = old_stem.strip()

        elif args.strategy == 'numbering':
            num = args.start_num + i
            pad = f"{{:0{args.padding}d}}"
            new_stem = f"{pad.format(num)}{args.sep}{old_stem}"

        elif args.strategy == 'extension':
            new_ext = f".{args.ext.lstrip('.')}" if args.ext else old_ext
            old_ext = new_ext
            new_stem = old_stem

        else:
            print(f"Error: Unknown strategy '{args.strategy}'")
            sys.exit(1)

        new_name = new_stem + old_ext

        # Handle conflicts
        new_path = filepath.parent / new_name
        counter = 1
        while new_path.exists() and new_path != filepath:
            new_name = f"{new_stem}_{counter}{old_ext}"
            new_path = filepath.parent / new_name
            counter += 1

        results.append((filepath, new_name))

    return results


def main():
    parser = argparse.ArgumentParser(description='Batch file renamer')
    parser.add_argument('directory', help='Target directory')
    parser.add_argument('--strategy', required=True,
                        choices=['enumerate', 'regex', 'strip', 'insert',
                                 'case', 'date', 'trim', 'numbering', 'extension'])
    parser.add_argument('--pattern', help='Regex pattern for regex strategy')
    parser.add_argument('--replacement', help='Replacement for regex strategy')
    parser.add_argument('--prefix', help='Prefix to add/remove')
    parser.add_argument('--suffix', help='Suffix to add/remove')
    parser.add_argument('--text', help='Text to insert for insert strategy')
    parser.add_argument('--position', help='Insert position', default='start')
    parser.add_argument('--case', help='Target case', choices=['lower', 'upper', 'title'])
    parser.add_argument('--date-fmt', help='Date format', default='%Y%m%d')
    parser.add_argument('--ext', help='New extension for extension strategy')
    parser.add_argument('--filter', help='Glob filter (e.g. *.jpg)', default=None)
    parser.add_argument('--dry-run', action='store_true', help='Preview only')
    parser.add_argument('--recursive', action='store_true', help='Include subdirectories')
    parser.add_argument('--start-num', type=int, default=1, help='Start number')
    parser.add_argument('--padding', type=int, default=3, help='Number padding width')
    parser.add_argument('--sep', default='_', help='Separator character')

    args = parser.parse_args()
    files = get_files(args.directory, args.filter, args.recursive)

    if not files:
        print(f"No files found in '{args.directory}'")
        return

    results = apply_strategy(files, args)

    if not results:
        print("No files to rename (all names unchanged)")
        return

    # Print preview
    max_old = max(len(f.name) for f, _ in results) if results else 0
    print(f"\n{'[DRY RUN] ' if args.dry_run else ''}Renaming {len(results)} files:\n")
    print(f"  {'OLD NAME':<{max_old}}    →  NEW NAME")
    print(f"  {'─' * max_old}    ──  {'─' * max_old}")

    for old_path, new_name in results:
        arrow = f"{old_path.name:<{max_old}}    →  {new_name}"
        print(f"  {arrow}")

    if args.dry_run:
        print(f"\n  [DRY RUN] No files were renamed. Remove --dry-run to apply.")
        return

    # Confirm and rename
    print(f"\n  Rename {len(results)} files? (y/N): ", end='')
    confirm = input().strip().lower()
    if confirm != 'y':
        print("  Cancelled.")
        return

    renamed = 0
    errors = 0
    for old_path, new_name in results:
        new_path = old_path.parent / new_name
        try:
            old_path.rename(new_path)
            renamed += 1
        except Exception as e:
            print(f"  Error: {old_path.name}: {e}")
            errors += 1

    print(f"\n  Done: {renamed} renamed, {errors} errors.")


if __name__ == '__main__':
    main()
