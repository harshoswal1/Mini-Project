import os
from flask import Flask, jsonify, request, session, send_from_directory, redirect
from config import Config
from models import db, User, Product, CartItem, Order, OrderItem, Wishlist, Newsletter
from werkzeug.security import generate_password_hash, check_password_hash
from flask_cors import CORS
from decimal import Decimal
from flask_migrate import Migrate  


def create_app():
    app = Flask(__name__, static_folder='static', static_url_path='/')
    app.config.from_object(Config)
    db.init_app(app)
    migrate = Migrate(app, db)  # ← ADD THIS LINE
    CORS(app, supports_credentials=True)


    # ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # simple health route
    @app.route('/api/health')
    def health():
        return jsonify({"status": "ok"})

    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    @app.route('/api/newsletter', methods=['POST'])
    def subscribe_newsletter():
        data = request.get_json() or {}
        email = (data.get('email') or '').strip().lower()
        if not email or '@' not in email:
            return jsonify({"success": False, "message": "Please enter a valid email address"}), 400
        if not Newsletter.query.filter_by(email=email).first():
            db.session.add(Newsletter(email=email))
            db.session.commit()
        return jsonify({"success": True, "message": "Thanks for subscribing!"})

    @app.route('/api/contact', methods=['POST'])
    def contact_message():
        data = request.get_json() or {}
        required = ['name', 'email', 'message']
        if any(not (data.get(field) or '').strip() for field in required):
            return jsonify({"success": False, "message": "Please fill in all required fields"}), 400
        return jsonify({"success": True, "message": "Thanks for reaching out. We will get back to you soon."})

    # Serve frontend root
    @app.route('/')
    def index():
        return app.send_static_file('index.html')

    # Serve any other static html by path (so admin.html etc. work)
    @app.route('/<path:path>')
    def static_proxy(path):
        return app.send_static_file(path)

    # AUTH: register
    @app.route('/api/register', methods=['POST'])
    def register():
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        first = data.get('first_name') or ''
        last = data.get('last_name') or ''
        if not email or not password:
            return jsonify({"success": False, "message": "Missing email or password"}), 400
        existing = User.query.filter_by(email=email).first()
        if existing:
            return jsonify({"success": False, "message": "Email already registered"}), 409
        hashed = generate_password_hash(password, method='pbkdf2:sha256')
        user = User(first_name=first, last_name=last, email=email, password=hashed, role='user')
        db.session.add(user)
        db.session.commit()
        return jsonify({"success": True, "message": "Registered successfully"})

    # AUTH: login
    @app.route('/api/login', methods=['POST'])
    def login():
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        user = User.query.filter_by(email=email).first()
        if not user or not check_password_hash(user.password, password):
            return jsonify({"success": False, "message": "Invalid credentials"}), 401
        session['user_id'] = user.id
        session['role'] = user.role
        session.permanent = True
        redirect_page = 'admin.html' if user.role == 'admin' else 'index.html'
        return jsonify({"success": True, "redirect": redirect_page, "user": {"id": user.id, "email": user.email, "role": user.role}})

    # AUTH: logout
    @app.route('/api/logout', methods=['POST'])
    def logout():
        session.clear()
        return jsonify({"success": True})

    # PRODUCTS: list & filters
    def product_payload(p):
        return {
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "price": str(p.price),
            "discount_percent": p.discount_percent,
            "description": p.description,
            "image": p.image,
            "stock": p.stock,
            "trending": p.trending
        }

    @app.route('/api/products', methods=['GET'])
    def get_products():
        q = Product.query
        category = request.args.get('category')
        search = request.args.get('search')
        discount = request.args.get('discount')
        trending = request.args.get('trending')
        
        if category:
            q = q.filter(Product.category == category)
        
        if search:
            q = q.filter(Product.name.ilike(f'%{search}%'))
        if discount and discount.lower() in ['true','1']:
            q = q.filter(Product.discount_percent > 0)
        if trending and trending.lower() in ['true','1']:
            q = q.filter(Product.trending == True)
        
        # simple sorting
        sort = request.args.get('sort')
        if sort == 'price_asc':
            q = q.order_by(Product.price.asc())
        elif sort == 'price_desc':
            q = q.order_by(Product.price.desc())
        else:
            q = q.order_by(Product.created_at.desc())
        
        products = q.all()
        return jsonify([product_payload(p) for p in products])

    # PRODUCT: single
    @app.route('/api/product/<int:prod_id>', methods=['GET'])
    def get_product(prod_id):
        p = Product.query.get_or_404(prod_id)
        return jsonify(product_payload(p))

    # CART endpoints (require login)
    def require_login():
        if 'user_id' not in session:
            return None
        return session['user_id']

    @app.route('/api/cart', methods=['GET'])
    def get_cart():
        uid = require_login()
        if not uid:
            return jsonify({"success": False, "message": "Not authenticated"}), 401
        items = CartItem.query.filter_by(user_id=uid).all()
        out = []
        for it in items:
            prod = Product.query.get(it.product_id)
            if not prod:
                db.session.delete(it)
                continue
            out.append({
                "cart_id": it.id,
                "product": {
                    "id": prod.id,
                    "name": prod.name,
                    "price": str(prod.price),
                    "image": prod.image,
                    "stock": prod.stock
                },
                "quantity": it.quantity
            })
        db.session.commit()
        return jsonify(out)

    @app.route('/api/cart/add', methods=['POST'])
    def add_to_cart():
        uid = require_login()
        if not uid:
            return jsonify({"success": False, "message": "Not authenticated"}), 401
        data = request.get_json() or {}
        product_id = data.get('product_id')
        try:
            quantity = int(data.get('quantity', 1))
        except (TypeError, ValueError):
            return jsonify({"success": False, "message": "Invalid quantity"}), 400
        if quantity < 1:
            return jsonify({"success": False, "message": "Quantity must be at least 1"}), 400
        prod = Product.query.get(product_id)
        if not prod:
            return jsonify({"success": False, "message": "Product not found"}), 404
        if prod.stock <= 0:
            return jsonify({"success": False, "message": "Product is out of stock"}), 400
        existing = CartItem.query.filter_by(user_id=uid, product_id=product_id).first()
        requested_total = quantity + (existing.quantity if existing else 0)
        if requested_total > prod.stock:
            return jsonify({"success": False, "message": f"Only {prod.stock} available in stock"}), 400
        if existing:
            existing.quantity += quantity
        else:
            ci = CartItem(user_id=uid, product_id=product_id, quantity=quantity)
            db.session.add(ci)
        db.session.commit()
        return jsonify({"success": True, "message": "Added to cart"})

    @app.route('/api/cart/update', methods=['PUT'])
    def update_cart_item():
        uid = require_login()
        if not uid:
            return jsonify({"success": False, "message": "Not authenticated"}), 401
        data = request.get_json() or {}
        cart_id = data.get('cart_id')
        try:
            quantity = int(data.get('quantity', 1))
        except (TypeError, ValueError):
            return jsonify({"success": False, "message": "Invalid quantity"}), 400
        ci = CartItem.query.filter_by(id=cart_id, user_id=uid).first()
        if not ci:
            return jsonify({"success": False, "message": "Cart item not found"}), 404
        if quantity <= 0:
            db.session.delete(ci)
        else:
            prod = Product.query.get(ci.product_id)
            if not prod:
                db.session.delete(ci)
                db.session.commit()
                return jsonify({"success": False, "message": "Product is no longer available"}), 404
            if quantity > prod.stock:
                return jsonify({"success": False, "message": f"Only {prod.stock} available in stock"}), 400
            ci.quantity = quantity
        db.session.commit()
        return jsonify({"success": True})

    @app.route('/api/cart/remove/<int:cart_id>', methods=['DELETE'])
    def remove_cart_item(cart_id):
        uid = require_login()
        if not uid:
            return jsonify({"success": False, "message": "Not authenticated"}), 401
        ci = CartItem.query.filter_by(id=cart_id, user_id=uid).first()
        if not ci:
            return jsonify({"success": False, "message": "Cart item not found"}), 404
        db.session.delete(ci)
        db.session.commit()
        return jsonify({"success": True})

    # ORDERS: place order    
    @app.route('/api/order/place', methods=['POST'])
    def place_order():
        uid = require_login()
        if not uid:
            return jsonify({"success": False, "message": "Not authenticated"}), 401
        
        data = request.get_json() or {}
        if data.get('payment_method', 'cod') != 'cod':
            return jsonify({"success": False, "message": "Only cash on delivery is available right now"}), 400
        
        cart_items = CartItem.query.filter_by(user_id=uid).all()
        if not cart_items:
            return jsonify({"success": False, "message": "Cart is empty"}), 400
        
        total = Decimal('0.00')
        for it in cart_items:
            product = Product.query.get(it.product_id)
            if not product:
                return jsonify({"success": False, "message": "A product in your cart is no longer available"}), 400
            if it.quantity > product.stock:
                return jsonify({"success": False, "message": f"Only {product.stock} available for {product.name}"}), 400
            total += product.price * it.quantity
        
        # Add tax (10%)
        tax = total * Decimal('0.1')
        total_with_tax = total + tax
        
        order = Order(
            user_id=uid, 
            total_price=total_with_tax, 
            status='pending',
            shipping_address=f"{data.get('address', '')}, {data.get('city', '')}, {data.get('state', '')} {data.get('zip', '')}",
            payment_method=data.get('payment_method', 'cod')
        )
        db.session.add(order)
        db.session.flush()
        
        for it in cart_items:
            product = Product.query.get(it.product_id)
            if product:
                oi = OrderItem(
                    order_id=order.id, 
                    product_id=it.product_id, 
                    quantity=it.quantity, 
                    price_at_purchase=product.price
                )
                db.session.add(oi)
                product.stock -= it.quantity
                
            db.session.delete(it)
        
        db.session.commit()
        return jsonify({"success": True, "order_id": order.id})

    @app.route('/api/orders', methods=['GET'])
    def get_orders():
        uid = require_login()
        if not uid:
            return jsonify({"success": False, "message": "Not authenticated"}), 401
        orders = Order.query.filter_by(user_id=uid).order_by(Order.created_at.desc()).all()
        out = []
        for o in orders:
            items = []
            for it in o.items:
                p = Product.query.get(it.product_id)
                items.append({"product_id": it.product_id, "name": p.name if p else None, "quantity": it.quantity, "price": str(it.price_at_purchase)})
            out.append({"id": o.id, "total_price": str(o.total_price), "status": o.status, "created_at": o.created_at.isoformat(), "items": items})
        return jsonify(out)

    # ADMIN: stats, manage products, orders, users
    def require_admin():
        if 'role' not in session or session.get('role') != 'admin':
            return None
        return session.get('user_id')

    @app.route('/api/admin/stats', methods=['GET'])
    def admin_stats():
        if not require_admin():
            return jsonify({"success": False, "message": "Forbidden"}), 403
        total_users = User.query.count()
        total_products = Product.query.count()
        total_orders = Order.query.count()
        total_revenue = db.session.query(db.func.coalesce(db.func.sum(Order.total_price), 0)).scalar()
        return jsonify({"total_users": total_users, "total_products": total_products, "total_orders": total_orders, "total_revenue": str(total_revenue)})

    @app.route('/api/admin/products', methods=['POST'])
    def admin_add_product():
        if not require_admin():
            return jsonify({"success": False, "message": "Forbidden"}), 403
        data = request.form
        name = data.get('name')
        category = data.get('category')
        price = data.get('price')
        stock = data.get('stock', 0)
        description = data.get('description')
        discount = data.get('discount_percent', 0)
        trending_flag = data.get('trending', 'false') == 'true'
        file = request.files.get('image')
        filename = None
        if file:
            import uuid
            ext = os.path.splitext(file.filename)[1]
            filename = f"{uuid.uuid4().hex}{ext}"
            path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(path)
        product = Product(name=name, category=category, price=price, stock=stock, description=description, discount_percent=discount, image=filename, trending=trending_flag)
        db.session.add(product)
        db.session.commit()
        return jsonify({"success": True, "product_id": product.id})

    @app.route('/api/admin/products/<int:pid>', methods=['PUT'])
    def admin_update_product(pid):
        if not require_admin():
            return jsonify({"success": False, "message": "Forbidden"}), 403
        product = Product.query.get_or_404(pid)
        data = request.form if request.form else (request.get_json() or {})
        product.name = data.get('name', product.name)
        product.category = data.get('category', product.category)
        if data.get('price') is not None:
            product.price = data.get('price')
        if data.get('stock') is not None:
            product.stock = data.get('stock')
        product.description = data.get('description', product.description)
        if data.get('discount_percent') is not None:
            product.discount_percent = data.get('discount_percent')
        if data.get('trending') is not None:
            product.trending = str(data.get('trending')).lower() == 'true'
        file = request.files.get('image')
        if file and file.filename:
            import uuid
            ext = os.path.splitext(file.filename)[1]
            filename = f"{uuid.uuid4().hex}{ext}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            product.image = filename
        db.session.commit()
        return jsonify({"success": True})

    @app.route('/api/admin/products/<int:pid>', methods=['DELETE'])
    def admin_delete_product(pid):
        if not require_admin():
            return jsonify({"success": False, "message": "Forbidden"}), 403
        product = Product.query.get_or_404(pid)
        db.session.delete(product)
        db.session.commit()
        return jsonify({"success": True})

    @app.route('/api/admin/orders', methods=['GET'])
    def admin_get_orders():
        if not require_admin():
            return jsonify({"success": False, "message": "Forbidden"}), 403
        orders = Order.query.order_by(Order.created_at.desc()).all()
        out = []
        for o in orders:
            items = []
            for it in o.items:
                p = Product.query.get(it.product_id)
                items.append({
                    "product_id": it.product_id, 
                    "name": p.name if p else None, 
                    "quantity": it.quantity, 
                    "price": str(it.price_at_purchase)
                })
            
            # Get user details
            user = User.query.get(o.user_id)
            user_name = f"{user.first_name} {user.last_name}".strip() if user else f"User #{o.user_id}"
            if not user_name or user_name == "":
                user_name = user.email if user else f"User #{o.user_id}"
            
            out.append({
                "id": o.id, 
                "user_id": o.user_id,
                "user_name": user_name,
                "user_email": user.email if user else None,
                "total_price": str(o.total_price), 
                "status": o.status, 
                "created_at": o.created_at.isoformat(), 
                "items": items
            })
        return jsonify(out)

    @app.route('/api/admin/orders/<int:oid>', methods=['PUT'])
    def admin_update_order(oid):
        if not require_admin():
            return jsonify({"success": False, "message": "Forbidden"}), 403
        data = request.get_json()
        new_status = data.get('status')
        o = Order.query.get_or_404(oid)
        if new_status in ['pending','processing','shipped','delivered','cancelled']:
            old_status = o.status
            if old_status != 'cancelled' and new_status == 'cancelled':
                for item in o.items:
                    product = Product.query.get(item.product_id)
                    if product:
                        product.stock += item.quantity
            elif old_status == 'cancelled' and new_status != 'cancelled':
                for item in o.items:
                    product = Product.query.get(item.product_id)
                    if product and item.quantity > product.stock:
                        return jsonify({"success": False, "message": f"Not enough stock to reopen order for {product.name}"}), 400
                for item in o.items:
                    product = Product.query.get(item.product_id)
                    if product:
                        product.stock -= item.quantity
            o.status = new_status
            db.session.commit()
            return jsonify({"success": True})
        return jsonify({"success": False, "message": "Invalid status"}), 400

    @app.route('/api/admin/users', methods=['GET'])
    def admin_get_users():
        if not require_admin():
            return jsonify({"success": False, "message": "Forbidden"}), 403
        users = User.query.order_by(User.created_at.desc()).all()
        out = [{"id": u.id, "first_name": u.first_name, "last_name": u.last_name, "email": u.email, "role": u.role, "created_at": u.created_at.isoformat()} for u in users]
        return jsonify(out)

    @app.route('/api/admin/users/<int:uid>', methods=['DELETE'])
    def admin_delete_user(uid):
        if not require_admin():
            return jsonify({"success": False, "message": "Forbidden"}), 403
        if uid == session.get('user_id'):
            return jsonify({"success": False, "message": "You cannot delete your own admin account"}), 400
        u = User.query.get_or_404(uid)
        if u.role == 'admin' and User.query.filter_by(role='admin').count() <= 1:
            return jsonify({"success": False, "message": "At least one admin account is required"}), 400
        db.session.delete(u)
        db.session.commit()
        return jsonify({"success": True})

    # USER PROFILE endpoints
    @app.route('/api/user/profile', methods=['GET'])
    def get_user_profile():
        uid = require_login()
        if not uid:
            return jsonify({"success": False, "message": "Not authenticated"}), 401
        
        user = User.query.get(uid)
        if not user:
            return jsonify({"success": False, "message": "User not found"}), 404
        
        return jsonify({
            "id": user.id,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "phone": user.phone if hasattr(user, 'phone') else None,
            "role": user.role,
            "created_at": user.created_at.isoformat()
        })

    @app.route('/api/user/profile', methods=['PUT'])
    def update_user_profile():
        uid = require_login()
        if not uid:
            return jsonify({"success": False, "message": "Not authenticated"}), 401
        
        user = User.query.get(uid)
        if not user:
            return jsonify({"success": False, "message": "User not found"}), 404
        
        data = request.get_json()
        user.first_name = data.get('first_name', user.first_name)
        user.last_name = data.get('last_name', user.last_name)
        
        # Phone field might not exist in your User model yet
        if hasattr(user, 'phone'):
            user.phone = data.get('phone', user.phone)
        
        db.session.commit()
        return jsonify({"success": True, "message": "Profile updated"})

    @app.route('/api/user/change-password', methods=['POST'])
    def change_user_password():
        uid = require_login()
        if not uid:
            return jsonify({"success": False, "message": "Not authenticated"}), 401
        
        user = User.query.get(uid)
        if not user:
            return jsonify({"success": False, "message": "User not found"}), 404
        
        data = request.get_json()
        current_password = data.get('current_password')
        new_password = data.get('new_password')
        
        # Verify current password
        if not check_password_hash(user.password, current_password):
            return jsonify({"success": False, "message": "Current password is incorrect"}), 400
        
        # Update to new password
        user.password = generate_password_hash(new_password, method='pbkdf2:sha256')
        db.session.commit()
        
        return jsonify({"success": True, "message": "Password updated successfully"})

    return app


app = create_app()


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
