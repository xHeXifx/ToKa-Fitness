from flask import Flask, render_template, request, redirect, session, jsonify
from database import db

def registerPosts(app: Flask):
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

    @app.route('/api/posts/highlight', methods=['GET'])
    def getHighlightPost():
        """ 'Highlight Post' is one that appears in the home page under FROM THE COMMUNITY """

        if 'user_id' not in session:
            return jsonify({"error": "Login required"}), 401

        post = db.getRandomPost()

        if post:
            return jsonify({
                "status": "ok",
                "post": post
            })
        else:
            return jsonify({
                "status": "error",
                "error": "No posts found"
            })