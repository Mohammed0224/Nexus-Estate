import os
import uuid
from datetime import datetime, timezone
from flask import request, jsonify, current_app
from werkzeug.utils import secure_filename
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import or_
from models import db, Property, PropertyImage, Category
from routes import properties_bp

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

@properties_bp.route('/categories', methods=['GET'])
def get_categories():
    cats = Category.query.all()
    return jsonify([{"id": c.id, "name": c.name, "parent_id": c.parent_id} for c in cats])

@properties_bp.route('/categories', methods=['POST'])
@jwt_required()
def create_category():
    # Simplified: assumes admin or owner checks via role claim
    data = request.get_json()
    cat = Category(name=data['name'], parent_id=data.get('parent_id'))
    db.session.add(cat)
    db.session.commit()
    return jsonify({"msg": "Category created", "id": cat.id}), 201

@properties_bp.route('', methods=['GET'])
def list_properties():
    q = Property.query
    search = request.args.get('search', '')
    if search:
        q = q.filter(Property.search_vector.match(search))
    
    listing_type = request.args.get('listing_type')
    if listing_type: q = q.filter(Property.listing_type == listing_type)
    
    category = request.args.get('category')
    if category: q = q.filter(Property.category_id == category)
    
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    if min_price is not None: q = q.filter(Property.price >= min_price)
    if max_price is not None: q = q.filter(Property.price <= max_price)
    
    sort = request.args.get('sort', 'newest')
    if sort == 'newest': q = q.order_by(Property.created_at.desc())
    elif sort == 'oldest': q = q.order_by(Property.created_at.asc())
    elif sort == 'price_asc': q = q.order_by(Property.price.asc())
    elif sort == 'price_desc': q = q.order_by(Property.price.desc())
    elif sort == 'views': q = q.order_by(Property.view_count.desc())
    elif sort == 'comments': q = q.order_by(Property.comment_count.desc())
    
    props = q.all()
    return jsonify([{
        "id": str(p.id), "title": p.title, "price": p.price, "location_name": p.location_name,
        "listing_type": p.listing_type, "property_type": p.property_type, "view_count": p.view_count,
        "comment_count": p.comment_count, "created_at": p.created_at.isoformat(),
        "primary_image": next((img.image_url for img in p.images if img.is_primary), None)
    } for p in props])

@properties_bp.route('/<prop_id>', methods=['GET'])
def get_property(prop_id):
    p = Property.query.get(prop_id)
    if not p: return jsonify({"msg": "Not found"}), 404
    p.view_count += 1
    db.session.commit()
    return jsonify({
        "id": str(p.id), "title": p.title, "description": p.description, "price": p.price,
        "location_name": p.location_name, "lat": p.lat, "lng": p.lng, "property_type": p.property_type,
        "listing_type": p.listing_type, "bedrooms": p.bedrooms, "bathrooms": p.bathrooms,
        "view_count": p.view_count, "comment_count": p.comment_count, "created_at": p.created_at.isoformat(),
        "owner": {"id": str(p.owner.id), "username": p.owner.username, "profile_picture_url": p.owner.profile_picture_url},
        "images": [{"url": img.image_url, "primary": img.is_primary} for img in p.images]
    })

@properties_bp.route('', methods=['POST'])
@jwt_required()
def create_property():
    if 'title' not in request.form or 'description' not in request.form or 'price' not in request.form:
        return jsonify({"msg": "Missing required fields"}), 400
    
    user_id = uuid.UUID(get_jwt_identity())
    prop = Property(
        user_id=user_id, title=request.form['title'], description=request.form['description'],
        price=float(request.form['price']), location_name=request.form['location_name'],
        lat=float(request.form.get('lat', 0)), lng=float(request.form.get('lng', 0)),
        property_type=request.form.get('property_type', 'House'),
        listing_type=request.form.get('listing_type', 'Sell'),
        bedrooms=int(request.form.get('bedrooms', 0)),
        bathrooms=int(request.form.get('bathrooms', 0)),
        category_id=int(request.form['category_id']) if request.form.get('category_id') else None
    )
    db.session.add(prop)
    db.session.flush()
    
    if 'images' in request.files:
        for i, file in enumerate(request.files.getlist('images')):
            if file and allowed_file(file.filename):
                filename = secure_filename(f"{prop.id}_{uuid.uuid4().hex}.{file.filename.rsplit('.',1)[1]}")
                path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                file.save(path)
                img = PropertyImage(property_id=prop.id, image_url=f"/uploads/{filename}", is_primary=(i==0))
                db.session.add(img)
    
    db.session.commit()
    return jsonify({"msg": "Property created", "id": str(prop.id)}), 201