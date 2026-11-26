from flask import Flask, render_template, jsonify, request, session, redirect, abort, render_template_string
from database import db

from core.auth import registerAuth

app = Flask(__name__)
app.secret_key = 'tokafitness 100% secure key'

@app.route("/")
def renderRoot():
    return render_template(
        "index.html",
        username=session.get('username', 'Guest')
    )

@app.route('/api/posts/add', methods=['POST'])
def add_post():
    if 'user_id' not in session:
        return jsonify({'error': 'Login required'}), 401

    data = request.get_json()

    if not data or not data.get('title') or not data.get('content'):
        return jsonify({'error': 'Title and content are required'}), 400

    post_id = db.addPost(session['user_id'], data)

    return jsonify({
        'message': 'Post created successfully',
        'post_id': post_id
    }), 201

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

registerAuth(app)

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

db._remove_all_test_users()
app.run(debug=True)