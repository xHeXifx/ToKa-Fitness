from flask import Flask, render_template, jsonify, request, session, redirect
from database import Database
import hashlib

app = Flask(__name__)
db = Database()

@app.route("/")
def renderRoot():
    return render_template(
        "index.html",
        username=session.get('username', 'Guest')
    )

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')

    username = request.form.get('username')
    password = request.form.get('password')

    hashed_password = hashlib.sha256(password.encode("utf-8")).hexdigest()

    user = db.loginUser(username)

    if user and user[1] == hashed_password:
        session['user_id'] = user[0]
        session['username'] = username
        return redirect('/')

    return render_template('login.html', error="Invalid username or password")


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

@app.route("/user/{username}", methods=["GET"])
def userPage(username):
    return render_template("user.html") 

app.run(debug=True)