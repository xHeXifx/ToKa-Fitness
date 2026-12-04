from flask import Flask, render_template, jsonify, request, session, redirect, abort, render_template_string
from database import db

from core.auth import registerAuth
from core.posts import registerPosts
from core.community import registerCommunity

app = Flask(__name__)
app.secret_key = 'tokafitness 100% secure key'

@app.route("/")
def renderRoot():
    if not session.get("username", None):
        return redirect("/login")

    return render_template(
        "index.html",
        username=session.get('username', 'Guest')
    )

@app.route("/community")
def renderCommunity():
    return render_template("community.html", username=session.get('username', 'Guest'))

@app.route("/community/newpost")
def renderCommunityNewPost():
    initial_title = (request.args.get("title") or "").strip()
    return render_template(
        "newpost.html",
        username=session.get('username', 'Guest'),
        initial_title=initial_title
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

    return render_template(
        "user.html",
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

@app.errorhandler(404)
def notfound(e): # function to handle not existant urls
    return render_template_string("""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ToKa Fitness - No Page</title>
</head>
<body>
    <h1>404 - No Page</h1>
    <p>Either this url does not exist or is a page that wasnt in the design docs and wasnt worth making (e.g. TOS/Privacy Policy)</p>

    <a style="font-size: large;" href="/">Back to root</a>    
</body>
</html>""")

app.run(debug=True)