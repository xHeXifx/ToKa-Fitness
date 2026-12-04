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

    @app.route("/api/posts/me")
    def getOwnPosts():
        if 'user_id' not in session:
            return jsonify({"error": "Login required"}), 401

        userID = session['user_id']

        return db.getUserPosts(userID)

    @app.route("/api/posts/get")
    def get_posts():
        if 'user_id' not in session:
            return jsonify({'error': 'Login required'}), 401

        try:
            offset = int(request.args.get("offset", 0))
        except (TypeError, ValueError):
            offset = 0

        category = (request.args.get("category") or "").strip().lower()
        if category == "all":
            category = None
        
        posts = db.getPosts(session['user_id'], offset, category)
        for post in posts:
            usr = db.getUser(post.get("user_id", None))
            post["user"] = usr
            replies = db.getReplies(post.get("id"))

            for reply in replies:
                reply_user = db.getUser(reply.get("user_id", None))
                reply["user"] = reply_user

            post["replies"] = replies

        # unlike getHighlightPost we dont need the if posts check
        # db.getPosts returns either the posts or None so either way
        # the frontend gets a valid response.
        return jsonify({
            "status": "ok",
            "posts": posts,
            "current_user_id": session.get('user_id')
        })

    @app.route("/api/posts/<int:postID>/share")
    def countShare(postID: int):
        res, err = db.countShare(postID)
        if err:
            return jsonify({"status": "error", "error": err})
        else:
            return jsonify({"status": "ok"})

    @app.route("/api/posts/reply/<int:postID>", methods=["POST"])
    def replyPost(postID):
        if 'user_id' not in session:
            return jsonify({"error": "Login required"}), 401

        data = request.get_json(silent=True) or {}
        content = (data.get("reply") or "").strip()

        if not content:
            return jsonify({"error": "Reply content is required"}), 400

        user_id = session.get("user_id", None)

        replyId = db.addReply(user_id, postID, content)

        return jsonify({"status": "ok", "replyID": replyId})

    @app.route("/api/posts/replies/<post_id>")
    def getReplies(post_id):
        replies = db.getReplies(post_id)

        return jsonify({"status": "ok", "replies": replies})

    @app.route("/api/posts/<post_id>/support")
    def interactPost(post_id):
        if "user_id" not in session:
            return jsonify({"status": "error", "error": "Not authorised"})

        likeRes = db.toggleLike(post_id, session['user_id'])

        if likeRes:
            return jsonify({
                "status": "ok"
            })
        else:
            return jsonify({
                "status": "error",
                "error": "Unknown error occured"
            })
    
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