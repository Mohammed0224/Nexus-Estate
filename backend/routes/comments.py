import uuid
from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from models import db, Comment, Property
from routes import comments_bp

def nest_comments(comments):
    tree, mapping = [], {c.id: c for c in comments}
    for c in comments:
        c_dict = {
            "id": c.id, "content": c.content, "created_at": c.created_at.isoformat(),
            "author": {"id": str(c.author.id), "username": c.author.username, "profile_picture_url": c.author.profile_picture_url},
            "replies": []
        }
        mapping[c.id] = c_dict
        if c.parent_id:
            mapping[c.parent_id]["replies"].append(c_dict)
        else:
            tree.append(c_dict)
    return tree

@comments_bp.route('/<prop_id>', methods=['GET'])
def get_comments(prop_id):
    comments = Comment.query.filter_by(property_id=prop_id).order_by(Comment.created_at.asc()).all()
    return jsonify(nest_comments(comments))

@comments_bp.route('/<prop_id>', methods=['POST'])
@jwt_required()
def add_comment(prop_id):
    user_id = uuid.UUID(get_jwt_identity())
    data = request.get_json()
    comment = Comment(
        property_id=uuid.UUID(prop_id), user_id=user_id, content=data['content'],
        parent_id=data.get('parent_id')
    )
    db.session.add(comment)
    prop = Property.query.get(comment.property_id)
    prop.comment_count += 1
    db.session.commit()
    return jsonify({"msg": "Comment added", "id": comment.id}), 201

@comments_bp.route('/<comment_id>', methods=['DELETE'])
@jwt_required()
def delete_comment(comment_id):
    comment = Comment.query.get(comment_id)
    if not comment: return jsonify({"msg": "Not found"}), 404
    user_id = uuid.UUID(get_jwt_identity())
    role = get_jwt().get('role')
    if comment.user_id != user_id and role != 'admin':
        return jsonify({"msg": "Forbidden"}), 403
    db.session.delete(comment)
    db.session.commit()
    return jsonify({"msg": "Deleted"})