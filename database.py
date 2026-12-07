import sqlite3
from datetime import datetime
from time import time as timestamp
import hashlib
import json

from pprint import pprint

SCHEMA = """
CREATE TABLE IF NOT EXISTS goals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    goal TEXT NOT NULL,
    target INTEGER NOT NULL,
    progress INTEGER NOT NULL DEFAULT 0
);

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
    comments_count INTEGER DEFAULT 0,
    users_liked TEXT NOT NULL DEFAULT '[]'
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

CREATE TABLE IF NOT EXISTS post_replies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    content TEXT NOT NULL,
    likes INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS memberships (
    user_id INTEGER PRIMARY KEY,
    billing TEXT NOT NULL,
    auto_renew INTEGER NOT NULL DEFAULT 1,
    card_last4 TEXT NOT NULL,
    card_expiry TEXT NOT NULL,
    renews_on TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    paid_on TEXT NOT NULL,
    amount TEXT NOT NULL,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS plans (
    user_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    goal TEXT NOT NULL,
    sessions INTEGER NOT NULL,
    eating_preference TEXT NOT NULL,
    kcal_target INTEGER NOT NULL,
    dinner_choice TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS plan_exercises (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    day INTEGER NOT NULL,
    exercise_name TEXT NOT NULL,
    sets INTEGER NOT NULL,
    reps INTEGER NOT NULL,
    weight REAL NOT NULL DEFAULT 0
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

    def _create_test_posts(self, user_id=None):
        """Creates a few sample posts and returns their IDs."""
        if user_id is None:
            user = self.con.execute("SELECT id FROM users LIMIT 1").fetchone()
            if user is None:
                user = self._create_test_user()
            user_id = user[0]

        sample_posts = (
            ("Morning workout", "A 30-minute cardio session to start the day.", "cardio"),
            ("Strength training", "Completed three sets of squats and deadlifts.", "strength"),
            ("Recovery day", "Light stretching and a 20-minute walk.", "recovery"),
            ("Good motivation", "Idk stay motivated cause like if you dont bruh thats trash", "motivation"),
            ("You got this", "I remember once time when arngren sold a hoverpod, i really wanted that..", "motivation"),
            ("I might go back to plants vs zombies", "Why? So the peashooter has many forms: fire, ice, electric, shoot, even shadow. But recently there's been new mods that really need to be added to the game. So there's three and the first one is bendy, he shoots wrenches, look at this. Oh that's sick, but why not ink? Dude wait, that's actually a good idea, but look at this one. Oh they should actually add that. Yeah, the game would go viral but look at this, it's John Pork. What? I'm just kidding, actually look at this one. Is that an enderman? Yeah, it's an ender pea, it shoots minecraft blocks", "general")
        )

        cursor = self.con.cursor()
        post_ids = []

        for title, content, category in sample_posts:
            cursor.execute("""
                INSERT INTO posts (user_id, title, content, category)
                VALUES (?, ?, ?, ?)
            """, (user_id, title, content, category))
            post_ids.append(cursor.lastrowid)

        self.con.commit()
        return post_ids

    def _remove_all_test_users(self):
        """Deletes all users beginning with 'test-'"""
        self.con.execute("DELETE FROM users WHERE userName LIKE 'test-%';")
        self.con.commit()
        print("Test users removed")

    def _remove_test_posts(self):
        self.con.execute("DELETE FROM posts;")
        self.con.commit()
        print("All posts removed")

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

    def addReply(self, userid, postid, replyContent):
        cursor = self.con.cursor()

        cursor.execute("INSERT INTO post_replies (user_id, post_id, content) VALUES (?, ?, ?)", (userid, postid, replyContent))
        self.con.commit()
        return cursor.lastrowid

    def getReplies(self, postid):
        cursor = self.con.cursor()
        cursor.row_factory = sqlite3.Row

        cursor.execute("SELECT * FROM post_replies WHERE post_id == ?", (postid,))

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def countShare(self, postID):
        try:
            cursor = self.con.cursor()
            cursor.execute("UPDATE posts SET shares = shares + 1 WHERE id == ?", (postID,))
            self.con.commit()

            return True, None
        except Exception as e:
            return False, e


    def toggleLike(self, postid, user_id):
        cursor = self.con.cursor()
        row = cursor.execute(
            "SELECT users_liked FROM posts WHERE id = ?",
            (postid,)
        ).fetchone()

        if row is None:
            return False

        try:
            who_liked = json.loads(row[0]) if row[0] else []
            if not isinstance(who_liked, list):
                who_liked = []
        except (json.JSONDecodeError, TypeError):
            who_liked = []

        user_id = int(user_id)
        if user_id in who_liked:
            who_liked.remove(user_id)
            likes_delta = -1
        else:
            who_liked.append(user_id)
            likes_delta = 1

        cursor.execute(
            "UPDATE posts SET users_liked = ?, likes = MAX(COALESCE(likes, 0) + ?, 0) WHERE id = ?",
            (json.dumps(who_liked), likes_delta, postid)
        )
        self.con.commit()
        return True

    def getUserPosts(self, user_id):
        cursor = self.con.cursor()
        cursor.row_factory = sqlite3.Row

        cursor.execute("SELECT * FROM POSTS WHERE user_id == ?", (user_id,))

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    # difference between getUserPosts and getPosts is simply
    # getUserPosts get the posts of a specific user 
    # getPosts get the main posts shown in /community

    def getPosts(self, user_id, offset: int = 0, category: str | None = None): # user_id is passed so we dont return posts the user themself sent
        cursor = self.con.cursor()
        cursor.row_factory = sqlite3.Row

        if category and category != "all":
            cursor.execute(
                "SELECT * FROM posts WHERE user_id != ? AND category = ? LIMIT 5 OFFSET ?;",
                (user_id, category, offset)
            )
        else:
            cursor.execute("SELECT * FROM posts WHERE user_id != ? LIMIT 5 OFFSET ?;", (user_id, offset))

        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def getPost(self, post_id):
        cursor = self.con.cursor()
        cursor.row_factory = sqlite3.Row

        row = cursor.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()

        if row is None:
            return None

        return dict(row)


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
        newUserID = cursor.lastrowid

        # Create 3 sample goals for sake of testing
        goals = (
            ("MOVEMENT", 60, 0),
            ("NUTRITION", 1000, 0),
            ("HYDRATION", 2, 0)
        )

        for goal, target, progress in goals:
            cursor.execute("""
                INSERT INTO goals (user_id, goal, target, progress)
                VALUES (?, ?, ?, ?)
            """, (newUserID, goal, target, progress))

        self.con.commit()
        return newUserID


    def getRandomPost(self):
        cur = self.con.cursor()
        cur.row_factory = sqlite3.Row

        postData = cur.execute(
            "SELECT * FROM posts WHERE category == 'motivation' ORDER BY RANDOM() LIMIT 1;"
        ).fetchone()

        if postData is None:
            return None

        userData = cur.execute(
            "SELECT username FROM users WHERE id = ?",
            (postData["user_id"],)
        ).fetchone()

        return {
            "id": postData["id"],
            "user_id": postData["user_id"],
            "title": postData["title"],
            "content": postData["content"],
            "category": postData["category"],
            "posterName": userData["username"] if userData else None,
        }

    def fetchUserGoals(self, user_id):
        cur = self.con.cursor()
        cur.row_factory = sqlite3.Row

        goals = cur.execute(
            "SELECT * FROM goals WHERE user_id = ?",
            (user_id,)
        ).fetchall()

        return goals
    def getMembership(self, user_id):
        cur = self.con.cursor()
        cur.row_factory = sqlite3.Row

        row = cur.execute("SELECT * FROM memberships WHERE user_id = ?", (user_id,)).fetchone()

        if row is None:
            return None

        return dict(row)

    def addMembership(self, user_id, billing, card_last4, card_expiry, renews_on, amount):
        """Adds a membership and saves the first payment.
        Only the last 4 digits of the card are saved, never the full number."""
        cur = self.con.cursor()

        cur.execute("""
            INSERT INTO memberships (user_id, billing, card_last4, card_expiry, renews_on)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, billing, card_last4, card_expiry, renews_on))

        cur.execute("""
            INSERT INTO payments (user_id, paid_on, amount, description)
            VALUES (?, ?, ?, ?)
        """, (user_id, datetime.now().strftime("%d %B %Y"), amount, f"{billing.capitalize()} ToKa Plus membership"))

        self.con.commit()

    def toggleAutoRenew(self, user_id):
        self.con.execute("UPDATE memberships SET auto_renew = NOT auto_renew WHERE user_id = ?", (user_id,))
        self.con.commit()

    def cancelMembership(self, user_id):
        self.con.execute("DELETE FROM memberships WHERE user_id = ?", (user_id,))
        self.con.commit()

    def getPayments(self, user_id):
        cur = self.con.cursor()
        cur.row_factory = sqlite3.Row

        rows = cur.execute("SELECT * FROM payments WHERE user_id = ? ORDER BY id DESC", (user_id,)).fetchall()
        return [dict(row) for row in rows]

    def getPlan(self, user_id):
        cur = self.con.cursor()
        cur.row_factory = sqlite3.Row

        row = cur.execute("SELECT * FROM plans WHERE user_id = ?", (user_id,)).fetchone()

        if row is None:
            return None

        return dict(row)

    def createPlan(self, user_id):
        """Gives a user the starter plan shown in the design."""
        self.con.execute("""
            INSERT INTO plans (user_id, name, goal, sessions, eating_preference, kcal_target, dinner_choice)
            VALUES (?, 'Build strength, feel balanced', 'Build strength', 4, 'Balanced', 2200, 'Chicken & grain bowl')
        """, (user_id,))
        self.con.commit()

    def updatePlan(self, user_id, data):
        self.con.execute("""
            UPDATE plans
            SET name = ?, goal = ?, sessions = ?, eating_preference = ?, kcal_target = ?, dinner_choice = ?
            WHERE user_id = ?
        """, (
            data['name'],
            data['goal'],
            data['sessions'],
            data['eating_preference'],
            data['kcal_target'],
            data['dinner_choice'],
            user_id
        ))
        self.con.commit()

    def getExercises(self, user_id, day):
        cur = self.con.cursor()
        cur.row_factory = sqlite3.Row

        rows = cur.execute(
            "SELECT * FROM plan_exercises WHERE user_id = ? AND day = ? ORDER BY id",
            (user_id, day)
        ).fetchall()
        return [dict(row) for row in rows]

    def setExercises(self, user_id, day, exercises):
        """Replaces all exercises for one day of the week (0 = Monday).
        exercises is a list of (name, sets, reps, weight)"""
        cur = self.con.cursor()

        cur.execute("DELETE FROM plan_exercises WHERE user_id = ? AND day = ?", (user_id, day))

        for name, sets, reps, weight in exercises:
            cur.execute("""
                INSERT INTO plan_exercises (user_id, day, exercise_name, sets, reps, weight)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (user_id, day, name, sets, reps, weight))

        self.con.commit()

    def getWorkoutsSince(self, user_id, date):
        """Gets completed workouts on or after date (YYYY-MM-DD)"""
        cur = self.con.cursor()
        cur.row_factory = sqlite3.Row

        rows = cur.execute(
            "SELECT * FROM completed_workouts WHERE user_id = ? AND DATE(completed_at) >= ?",
            (user_id, date)
        ).fetchall()
        return [dict(row) for row in rows]

db = Database()

if __name__ == "__main__":
    db._remove_all_test_users()
    db._remove_test_posts()

    pprint(f"New test user created with id: {db._create_test_user()}")
    pprint(f"Sample posts created with ids: {db._create_test_posts()}")