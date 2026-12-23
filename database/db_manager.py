import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "organizer.db")

def connect():
    con = sqlite3.connect(DB_PATH)
    con.execute("PRAGMA foreign_keys = ON")
    return con

def initialize_database():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS activities(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT NOT NULL, details TEXT,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS favorites(
            path TEXT PRIMARY KEY, added_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS recent_files(
            path TEXT PRIMARY KEY, opened_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS rules(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            extension TEXT NOT NULL, destination TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS file_records(
            path TEXT PRIMARY KEY, name TEXT, size INTEGER,
            extension TEXT, indexed_at TEXT
        );
        """)

def log_activity(action, details=""):
    with connect() as con:
        con.execute("INSERT INTO activities(action,details,created_at) VALUES(?,?,?)",
                    (action, details, datetime.now().isoformat(timespec="seconds")))

def get_activities(limit=250):
    with connect() as con:
        return con.execute(
            "SELECT action, details, created_at FROM activities ORDER BY id DESC LIMIT ?",
            (limit,)).fetchall()

def save_file_record(path, name, size, extension):
    with connect() as con:
        con.execute("""INSERT OR REPLACE INTO file_records
            (path,name,size,extension,indexed_at) VALUES(?,?,?,?,?)""",
            (path, name, size, extension, datetime.now().isoformat(timespec="seconds")))

def add_favorite(path):
    with connect() as con:
        con.execute("INSERT OR IGNORE INTO favorites(path,added_at) VALUES(?,?)",
                    (path, datetime.now().isoformat(timespec="seconds")))

def remove_favorite(path):
    with connect() as con:
        con.execute("DELETE FROM favorites WHERE path=?", (path,))

def get_favorites():
    with connect() as con:
        return [r[0] for r in con.execute("SELECT path FROM favorites ORDER BY added_at DESC")]

def add_recent(path):
    with connect() as con:
        con.execute("INSERT OR REPLACE INTO recent_files(path,opened_at) VALUES(?,?)",
                    (path, datetime.now().isoformat(timespec="seconds")))

def get_recent(limit=100):
    with connect() as con:
        return [r[0] for r in con.execute(
            "SELECT path FROM recent_files ORDER BY opened_at DESC LIMIT ?", (limit,))]

def add_rule(extension, destination):
    with connect() as con:
        con.execute("INSERT INTO rules(extension,destination) VALUES(?,?)",
                    (extension.lower(), destination))

def get_rules():
    with connect() as con:
        return con.execute("SELECT id,extension,destination FROM rules ORDER BY id").fetchall()

def delete_rule(rule_id):
    with connect() as con:
        con.execute("DELETE FROM rules WHERE id=?", (rule_id,))

def get_record_count():
    with connect() as con:
        return con.execute("SELECT COUNT(*) FROM file_records").fetchone()[0]
