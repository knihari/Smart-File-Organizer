import os
import shutil
import hashlib
from collections import deque
from datetime import datetime

CATEGORIES = {
    "Documents": {".pdf",".doc",".docx",".txt",".ppt",".pptx",".xls",".xlsx",".csv"},
    "Images": {".png",".jpg",".jpeg",".gif",".bmp",".webp",".svg"},
    "Videos": {".mp4",".mkv",".mov",".avi",".wmv"},
    "Audio": {".mp3",".wav",".aac",".flac"},
    "Code": {".py",".java",".js",".html",".css",".cpp",".c",".cs",".json",".sql"},
    "Archives": {".zip",".rar",".7z",".tar",".gz"}
}

def file_category(path):
    ext = os.path.splitext(path)[1].lower()
    for category, extensions in CATEGORIES.items():
        if ext in extensions:
            return category
    return "Others"

def list_files(folder, recursive=True):
    result = []
    if not folder or not os.path.isdir(folder):
        return result
    if recursive:
        for root, dirs, names in os.walk(folder):
            dirs[:] = [d for d in dirs if d not in {".git", "__pycache__"}]
            for name in names:
                path = os.path.join(root, name)
                if os.path.isfile(path):
                    result.append(os.path.abspath(path))
    else:
        for name in os.listdir(folder):
            path = os.path.join(folder, name)
            if os.path.isfile(path):
                result.append(os.path.abspath(path))
    return result

def format_size(size):
    value = float(size)
    for unit in ("B","KB","MB","GB","TB"):
        if value < 1024 or unit == "TB":
            return f"{value:.1f} {unit}"
        value /= 1024

def advanced_search(files, keyword="", extension="All", category="All",
                    min_size=0, max_size=None):
    found = []
    keyword = keyword.casefold().strip()
    for path in files:
        if not os.path.isfile(path):
            continue
        name = os.path.basename(path)
        ext = os.path.splitext(name)[1].lower()
        size = os.path.getsize(path)
        if keyword and keyword not in name.casefold():
            continue
        if extension != "All" and ext != extension.lower():
            continue
        if category != "All" and file_category(path) != category:
            continue
        if size < min_size:
            continue
        if max_size is not None and size > max_size:
            continue
        found.append(path)
    return found

def sort_files(files, sort_by="name_asc"):
    keys = {
        "Name A-Z": (lambda p: os.path.basename(p).casefold(), False),
        "Name Z-A": (lambda p: os.path.basename(p).casefold(), True),
        "Smallest first": (lambda p: os.path.getsize(p), False),
        "Largest first": (lambda p: os.path.getsize(p), True),
        "Newest first": (lambda p: os.path.getmtime(p), True),
        "Oldest first": (lambda p: os.path.getmtime(p), False),
        "File type": (lambda p: os.path.splitext(p)[1].lower(), False)
    }
    key, reverse = keys.get(sort_by, keys["Name A-Z"])
    return sorted([p for p in files if os.path.isfile(p)], key=key, reverse=reverse)

def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def find_duplicates(folder):
    by_size = {}
    for path in list_files(folder):
        try:
            by_size.setdefault(os.path.getsize(path), []).append(path)
        except OSError:
            continue
    groups = []
    for same_size in by_size.values():
        if len(same_size) < 2:
            continue
        by_hash = {}
        for path in same_size:
            try:
                by_hash.setdefault(sha256(path), []).append(path)
            except OSError:
                pass
        groups.extend(group for group in by_hash.values() if len(group) > 1)
    return groups

def safe_move(source, destination_folder):
    os.makedirs(destination_folder, exist_ok=True)
    name = os.path.basename(source)
    stem, ext = os.path.splitext(name)
    destination = os.path.join(destination_folder, name)
    counter = 1
    while os.path.exists(destination):
        destination = os.path.join(destination_folder, f"{stem}_{counter}{ext}")
        counter += 1
    return shutil.move(source, destination)

def organize_by_category(folder):
    moved = []
    root = os.path.abspath(folder)
    for path in list_files(root, recursive=False):
        target = os.path.join(root, file_category(path))
        new_path = safe_move(path, target)
        moved.append((path, new_path))
    return moved

def apply_rules(folder, rules):
    moved = []
    for path in list_files(folder, recursive=False):
        ext = os.path.splitext(path)[1].lower()
        for rule_ext, destination in rules:
            if ext == rule_ext.lower():
                target = destination if os.path.isabs(destination) else os.path.join(folder, destination)
                moved.append((path, safe_move(path, target)))
                break
    return moved

def process_queue(paths):
    queue = deque(paths)
    completed = []
    while queue:
        path = queue.popleft()
        completed.append(path)
    return completed

def file_metadata(path):
    stat = os.stat(path)
    return {
        "name": os.path.basename(path),
        "extension": os.path.splitext(path)[1].lower() or "(no extension)",
        "size": stat.st_size,
        "modified": datetime.fromtimestamp(stat.st_mtime),
        "path": os.path.abspath(path)
    }

def benchmark_search(files, keyword):
    import time
    start = time.perf_counter()
    result = [p for p in files if keyword.casefold() in os.path.basename(p).casefold()]
    elapsed = (time.perf_counter() - start) * 1000
    return result, elapsed
