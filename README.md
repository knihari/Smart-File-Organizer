<img width="1920" height="1020" alt="Screenshot 2026-11-24 182647" src="https://github.com/user-attachments/assets/6b7ba90e-eb85-4edd-80b1-8bd9c267dd06" />
<img width="1920" height="1020" alt="Screenshot 2026-11-24 182647" src="https://github.com/user-attachments/assets/11b51277-844c-4a3f-837c-536d3b59d693" />
# Smart File Organizer – Complete Edition

A Python desktop application for organizing, searching, analyzing and managing local files. Built with Tkinter, SQLite and practical Data Structures and Algorithms.

## Features
- Modern multi-page desktop dashboard with light/dark theme
- Folder selection and recursive file listing
- Advanced search by filename, extension, category and size range
- Trie-based filename prefix search
- Sorting by name, extension, size and modified date
- File details and opening with the Windows default application
- File categorization and automatic organization
- Custom extension-to-folder organization rules
- Duplicate detection using file size and SHA-256
- Confirmed duplicate deletion (one copy at a time)
- FIFO task queue using `collections.deque`
- Favorites and recently opened files
- Storage analytics and largest-file list
- SQLite activity history and saved settings/rules
- Search performance benchmark
- Unit tests

## Requirements
- Python 3.10 or newer
- Windows recommended (uses `os.startfile` to open files)
- No third-party packages required

## Run on Windows
Open this folder in VS Code, open Terminal, and run:

```powershell
python main.py
```

If the `python` command is unavailable, use your Python executable path:

```powershell
& "C:\Users\kanch\AppData\Local\Programs\Python\Python313\python.exe" main.py
```

## Run tests
From the project root:

```powershell
python -m unittest discover -s tests -v
```

## Safe first run
1. Use the included `test_files` folder or create a separate test folder.
2. Copy sample documents/images/code files into it.
3. Try search, filters, sorting, favorites and analytics first.
4. Organization moves files into subfolders. Confirm before running it.
5. Duplicate deletion is permanent. Keep backups and delete only after checking paths.

## Project structure
```text
Smart_File_Organizer_Complete/
├── main.py
├── interface/app.py
├── modules/file_manager.py
├── dsa/trie.py
├── database/db_manager.py
├── tests/test_file_manager.py
├── test_files/
├── documentation/Project_Report.md
└── README.md
```

## DSA concepts
| Concept | Application |
|---|---|
| Trie | Prefix-based filename lookup |
| Queue | FIFO task processing |
| Hashing | SHA-256 duplicate verification |
| Sorting | File ordering by name, size, type and date |
| Dictionary / Counter | File category and storage summaries |
| SQLite tables | Persistent favorites, recents, rules and activity |

## Limitations
- The queue currently processes a list of file tasks for demonstration; it does not run background jobs or move files.
- The analytics view uses native Tkinter canvas bars rather than external chart libraries.
- File preview is metadata/details plus opening in the operating system's default application; it is not an embedded PDF/image viewer.
- Search benchmark is a simple linear filename scan, not a formal large-scale benchmark.
- Custom rule destinations are interpreted relative to the selected folder unless an absolute path is provided.
