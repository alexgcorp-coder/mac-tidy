# Mac Tidy

Find out what fills your Mac, and tidy a messy folder. One small Python script:

| Command | What it does |
|---|---|
| `python3 tidy.py big` | Lists the biggest files and folders |
| `python3 tidy.py dupes` | Finds exact copies of the same file, 1 MB and larger |
| `python3 tidy.py messy` | Finds folders with many loose files of different kinds |
| `python3 tidy.py sort ~/Downloads` | Shows how the files would be sorted into Pictures, Videos, Documents and so on |
| `python3 tidy.py sort ~/Downloads --go` | Sorts them |
| `python3 tidy.py undo` | Puts the last sort back |

It looks in Desktop, Documents, Downloads, Movies, Music and Pictures. It needs macOS and Python 3.9 or newer, and sends nothing over the internet.

## Is it safe?

- It never deletes anything.
- `sort` moves nothing until you add `--go`, and it never overwrites a file.
- It refuses to sort the Desktop, system folders and folders that hold a coding project.
- Two files count as copies only when every byte is the same.
- Files that are only in iCloud are not downloaded.

## Keep folders private

Make a file called `private.txt` next to `tidy.py`, with one folder per line. Those folders are never opened:

```text
Tax papers
~/Documents/Backups
```

## Install as a skill

| Agent | Command |
|---|---|
| Claude Code | `git clone https://github.com/alexgcorp-coder/mac-tidy.git ~/.claude/skills/mac-tidy` |
| Google Antigravity | `git clone https://github.com/alexgcorp-coder/mac-tidy.git ~/.agents/skills/mac-tidy` |

Then ask in plain words: *"What fills my Mac?"* or *"Sort my Downloads"*.

A copy is not always rubbish. A project may need its own copy, so check before you remove one.

Test it: `python3 tidy.py test`

Made by [StarVisible](https://starvisible.com). MIT licence.
