import sqlite3
from time import time as timestamp
import hashlib

from pprint import pprint

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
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
        """Creates a session temporary user with details:
            Username: test-{timestamp-of-creation}
            Email: test@test.com
            Password: test
        """
        userName = f"test-{timestamp()}"
        email = "test@test.com"
        password = hashlib.sha256("test".encode("utf-8")).hexdigest()

        self.con.execute("INSERT INTO users (username, email, passHash) VALUES (?, ?, ?)", (userName, email, password))
        self.con.commit()
        raw = self.con.execute("SELECT id FROM users WHERE username = ?", (userName,))
        return raw.fetchone()

    def _remove_all_test_users(self):
        """Deletes all users beginning with 'test-'"""
        self.con.execute("DELETE FROM users WHERE userName LIKE 'test-%';")
        self.con.commit()
        print("Test users removed")


    def addPost(self, user_id, data):
        """Add a post to a user account.
        
            Data should contain:
                title - Post title
                content - Content of post
                category - Category, sets to general if none provided.
        """
        cursor = self.con.cursor()

        cursor.execute("""
            INSERT INTO posts (user_id, title, content, category)
            VALUES (?, ?, ?, ?)
        """, (
            user_id,
            data['title'],
            data['content'],
            data.get('category', 'general')
        ))

        self.con.commit()
        post_id = cursor.lastrowid
        return post_id

    def loginUser(self, username):
        """Similar to getUser but provides the entire user row so password verification can be done"""
        cursor = self.con.cursor()

        cursor.execute(
            "SELECT id, passHash FROM users WHERE username = ?",
            (username,)
        )

        return cursor.fetchone()

    def getUser(self, user_id=None, username=None) -> dict:
        """Gets user email, username and id using input fields"""
        cursor = self.con.cursor()

        if user_id is not None:
            cursor.execute(
                "SELECT id, username, email FROM users WHERE id = ?",
                (user_id,)
            )
        elif username is not None:
            cursor.execute(
                "SELECT id, username, email FROM users WHERE username = ?",
                (username,)
            )
        else:
            return None

        user = cursor.fetchone()
        if not user:
            return None

        return {
            "id": user[0],
            "username": user[1],
            "email": user[2]
        }

    def createUser(self, username, email, passwordRaw) -> int|None:
        """Creates a user and returns the userid"""
        cursor = self.con.cursor()
        passHash = hashlib.sha256(passwordRaw.encode('utf-8')).hexdigest()

        cursor.execute("INSERT INTO users (username, email, passHash) VALUES (?, ?, ?)", (username, email, passHash))
        self.con.commit()
        return cursor.lastrowid
    
db = Database()

if __name__ == "__main__":
    db._remove_all_test_users()

    pprint(f"New test user created with id: {db._create_test_user()}")