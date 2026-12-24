---
name: mac-tidy
description: All-in-one tidy-up of a Mac - biggest files and folders, exact duplicate files, and messy folders sorted by type with undo. Use for "what fills my Mac", "large files", "duplicates", "free up space", "messy folder", "sort my Downloads" or "clean up this folder".
---

# Mac tidy: space, duplicates, messy folders

The script only looks, except `sort --go`, which moves files inside one folder and can be undone. It never deletes. Folders listed in `private.txt` stay closed. If there is a `local.md` next to this file, read it first.

## 1. Look (run the ones needed at the same time)
- `python3 -I <this folder>/tidy.py big`
- `python3 -I <this folder>/tidy.py dupes`
- `python3 -I <this folder>/tidy.py messy`

## 2. Judge before reporting
- A duplicate is not always rubbish: a project may need its own copy, and a backup is a copy on purpose. Check what uses a file before suggesting to remove it.
- Say what a big file is and when it last changed, not only its size.

## 3. Sort one folder
`tidy.py sort <folder>` shows the plan. Show it to the user and get a yes, then run the same with `--go`. To go back: `tidy.py undo` (last sort only). The Desktop and project folders are refused, because apps and scripts depend on where files are.

## 4. Remove (only after the user's yes to a list with names and sizes)
Move to the Trash, never `rm`: `trash "<file>"` (macOS 15 or newer). Run `dupes` again right before, and always leave one copy. The user empties the Trash.

## 5. Answer
At most 8 short lines: how much is free, the 3 to 5 best things to remove with sizes, one recommendation.
