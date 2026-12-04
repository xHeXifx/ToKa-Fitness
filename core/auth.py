from flask import Flask, render_template, request, redirect, session
import hashlib
from database import db

def registerAuth(app: Flask):
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'GET':
            return render_template(
                'login.html',
                username=session.get('username', 'Guest')
            )

        username = request.form.get('username')
        password = request.form.get('password')

        hashed_password = hashlib.sha256(password.encode("utf-8")).hexdigest()

        user = db.loginUser(username)

        if user and user[1] == hashed_password:
            session['user_id'] = user[0]
            session['username'] = username
            return redirect('/')

        return render_template('login.html', error="Invalid username or password")


    @app.route('/signup', methods=['GET', 'POST'])
    def signup():
        if request.method == 'GET':
            return render_template(
                'signup.html',
                username=session.get('username', 'Guest')
            )

        username = request.form.get('username')

        if username == "me":
            return render_template("signup.html", error="'me' is a disallowed username. Choose another one.")

        password = request.form.get('password')
        email = request.form.get("email")

        userid = db.createUser(username, email, password)

        if userid:
            return render_template("login.html")

    @app.route('/logout')
    def logout():
        session.pop('user_id', None)
        session.pop('username', None)
        return redirect('/')