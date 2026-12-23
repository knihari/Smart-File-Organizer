# Project Report: Smart File Organizer

## 1. Abstract
Smart File Organizer is a Python desktop application that helps users browse, search, categorize, organize and analyze files in a selected folder. It combines a Tkinter graphical interface with SQLite persistence and practical data structures and algorithms.

## 2. Problem Statement
Large folders become difficult to manage when files are mixed together, duplicates accumulate, and users cannot quickly locate files by name, type or size. Manual organization takes time and can lead to mistakes.

## 3. Objectives
- Provide a central desktop interface for file management.
- Search using multiple conditions and prefix matching.
- Sort and filter files.
- Categorize files and support custom organization rules.
- Detect identical files using content hashing.
- Demonstrate FIFO task processing, favorites, recent files and activity history.
- Summarize storage use by category.

## 4. Technology Stack
Python 3, Tkinter, SQLite, `os`, `shutil`, `hashlib`, `collections.deque`, `unittest`.

## 5. Modules
- `interface/app.py`: desktop GUI and page navigation.
- `modules/file_manager.py`: searching, sorting, categorization, hashing and file operations.
- `dsa/trie.py`: prefix index.
- `database/db_manager.py`: persistent application data.
- `tests/`: automated unit tests.

## 6. DSA Concepts
### Trie
Stores filename characters in a prefix tree. Prefix search walks the tree to the prefix node and collects matching paths.

### Queue
Uses `collections.deque`; `popleft()` provides FIFO processing.

### Hashing
SHA-256 is calculated for files with matching sizes to identify identical content with a very low collision probability.

### Sorting
Python's `sorted()` is used to order file paths by selected keys. Python uses Timsort.

### Dictionary / Counter
Groups files by category and accumulates counts and storage totals.

## 7. Database
SQLite stores activity history, favorites, recent files, custom organization rules and indexed file metadata.

## 8. Safety Considerations
- Organizing files moves them and requires confirmation.
- Duplicate deletion requires a separate confirmation and deletes one selected copy from a duplicate group.
- Test on copied sample files before using important folders.
- The app does not upload files to any server.

## 9. Testing
Run `python -m unittest discover -s tests -v` from the project root. The tests cover extension filtering, category classification, sorting and duplicate detection.

## 10. Future Enhancements
Background queue workers, undo/restore for file moves, embedded image/PDF preview, file watcher automation, exportable reports and richer charting.
