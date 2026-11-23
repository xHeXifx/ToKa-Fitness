import sqlite3
from time import time as timestamp
import hashlib

from pprint import pprint

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    email TEXT NOT NULL,
    passHash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'general',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    likes INTEGER DEFAULT 0,
    shares INTEGER DEFAULT 0,
    views INTEGER DEFAULT 0,
    comments_count INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS page_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    page TEXT NOT NULL,
    visit_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    duration_seconds INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    message TEXT NOT NULL,
    type TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    read INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS completed_workouts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    workout_name TEXT NOT NULL,
    completed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    duration_minutes INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS workout_exercises (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    workout_id INTEGER NOT NULL,
    exercise_name TEXT NOT NULL,
    weight REAL DEFAULT 0,
    sets INTEGER NOT NULL,
    repetitions INTEGER NOT NULL,

    FOREIGN KEY (workout_id)
        REFERENCES completed_workouts(id)
);

"""

class Database:
    def __init__(self, DB_PATH: str = "database.db"):
        self.con = sqlite3.connect(DB_PATH, check_same_thread=False)

        self.con.executescript(SCHEMA)

    def _create_test_user(self):
        userName = f"test-{timestamp()}"
        email = "test@test.com"
        password = hashlib.sha256("test".encode("utf-8")).hexdigest()

        self.con.execute("INSERT INTO users (username, email, passHash) VALUES (?, ?, ?)", (userName, email, password))
        self.con.commit()
        raw = self.con.execute("SELECT id FROM users WHERE username = ?", (userName,))
        return raw.fetchone()

    def _remove_all_test_users(self):
        self.con.execute("DELETE FROM users WHERE userName LIKE 'test-%';")
        self.con.commit()
        print("Test users removed")


    def addPost(self, session, data):
        cursor = self.con.cursor()

        cursor.execute("""
            INSERT INTO posts (user_id, title, content, category)
            VALUES (?, ?, ?, ?)
        """, (
            session['user_id'],
            data['title'],
            data['content'],
            data.get('category', 'general')
        ))

        self.con.commit()
        post_id = cursor.lastrowid
        return post_id

    def loginUser(self, username):
        cursor = self.con.cursor()

        cursor.execute(
            "SELECT id, passHash FROM users WHERE username = ?",
            (username,)
        )

        user = cursor.fetchone()
        return user

if __name__ == "__main__":
    db = Database()
    db._remove_all_test_users()

    pprint(f"New test user created with id: {db._create_test_user()}")