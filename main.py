from flask import Flask, render_template, jsonify, request, session, redirect, abort, render_template_string
from database import db
import json
from datetime import datetime, timedelta

from core.auth import registerAuth
from core.posts import registerPosts
from core.community import registerCommunity
from core.membership import registerMembership
from core.plans import registerPlans

app = Flask(__name__)
app.secret_key = 'tokafitness 100% secure key'

@app.route("/")
def renderRoot():
    if not session.get("username", None):
        return redirect("/login")

    userID = session.get('user_id')

    # find this week's monday and get every workout done since then
    today = datetime.now()
    monday = today - timedelta(days=today.weekday())
    workouts = db.getWorkoutsSince(userID, monday.strftime("%Y-%m-%d"))

    # which days of the week had a workout (0 = Monday)
    doneDays = []
    for workout in workouts:
        day = datetime.strptime(workout['completed_at'][:10], "%Y-%m-%d").weekday()
        doneDays.append(day)

    # the weekly target comes from the user's plan, 4 if they don't have one yet
    plan = db.getPlan(userID)
    weeklyTarget = plan['sessions'] if plan else 4

    return render_template(
        "index.html",
        username=session.get('username', 'Guest'),
        workouts_done=len(workouts),
        weekly_target=weeklyTarget,
        done_days=doneDays,
        today=today.weekday()
    )

@app.route("/community")
def renderCommunity():
    return render_template("community.html", username=session.get('username', 'Guest'))

@app.route("/accessibility")
def renderAccessibility():
    return render_template("accessibility.html", username=session.get('username', 'Guest'))

@app.route("/community/newpost")
def renderCommunityNewPost():
    initial_title = (request.args.get("title") or "").strip()
    return render_template(
        "newpost.html",
        username=session.get('username', 'Guest'),
        initial_title=initial_title
    )

@app.route("/community/post/<int:postid>")
def renderCommunityPost(postid):
    post = db.getPost(postid)

    if post is None:
        abort(404)

    post_user = db.getUser(post.get("user_id"))
    post["user"] = post_user if post_user else {"username": "Community member"}

    replies = db.getReplies(postid)
    for reply in replies:
        reply_user = db.getUser(reply.get("user_id", None))
        reply["user"] = reply_user if reply_user else {"username": "Community member"}

    current_user_id = session.get("user_id")
    users_liked = post.get("users_liked", [])

    if isinstance(users_liked, str):
        try:
            users_liked = json.loads(users_liked)
        except json.JSONDecodeError:
            users_liked = []

    normalized_users_liked = []
    for liked_user_id in users_liked if isinstance(users_liked, list) else []:
        try:
            normalized_users_liked.append(int(liked_user_id))
        except (TypeError, ValueError):
            continue

    user_liked = current_user_id is not None and int(current_user_id) in normalized_users_liked

    return render_template(
        "community_post.html",
        username=session.get("username", "Guest"),
        post=post,
        replies=replies,
        user_liked=user_liked
    )

@app.route("/user/me", methods=["GET"])
def currentUserPage():
    user_id = session.get('user_id')
    if user_id is None:
        return redirect('/login')

    user = db.getUser(user_id=user_id)
    if user is None:
        session.clear()
        return redirect('/login')

    posts = db.getUserPosts(user_id)

    return render_template(
        "user.html",
        posts=posts,
        username=user['username'],
        user=user,
        is_owner=True
    )


@app.route("/user/<username>", methods=["GET"])
def userPage(username):
    user = db.getUser(username=username)
    if user is None:
        abort(404)

    is_owner = session.get('user_id') == user['id']

    return render_template(
        "user.html",
        username=session.get('username', 'Guest'),
        profile=user,
        is_owner=is_owner
    )

@app.route("/api/user/get_goals", methods=['GET'])
def getUserGoals():
    if 'user_id' not in session:
        return jsonify({"error": "Login required"}), 401

    userID = session['user_id']
    goalsRow = db.fetchUserGoals(userID)
    jsonRes = []

    for row in goalsRow:
        jsonRes.append({
            "id": row['id'],
            "goal": row['goal'],
            "target": row['target'],
            "progress": row['progress']
        })

    return jsonify({
        "status": "ok",
        "goals": jsonRes
    })


# to save space here we store big routes in core/ and register here
registerAuth(app)
registerPosts(app)
registerCommunity(app)
registerMembership(app)
registerPlans(app)

@app.errorhandler(404)
def notfound(e): # function to handle not existant urls
    return render_template('404.html', username=session.get('username', 'Guest'), e=e)

app.run(debug=True)