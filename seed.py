from app import create_app
from models import db, User, Product
from werkzeug.security import generate_password_hash

app = create_app()
with app.app_context():
    db.create_all()
    # create admin if not exists
    admin_email = 'admin@clothify.local'
    if not User.query.filter_by(email=admin_email).first():
        admin = User(first_name='Admin', last_name='User', email=admin_email, password=generate_password_hash('admin123', method='pbkdf2:sha256') , role='admin')
        db.session.add(admin)
        print("Created admin user -> email: admin@clothify.local password: admin123")
    # sample products
    if Product.query.count() == 0:
        p1 = Product(name='Luxury Cashmere Sweater', category='Men', price=189.00, description='Soft cashmere', stock=42, image=None, discount_percent=20, trending=True)
        p2 = Product(name='Silk Evening Dress', category='Women', price=249.00, description='Elegant silk', stock=18, image=None)
        p3 = Product(name='Kids Denim Jacket', category='Kids', price=59.99, description='Cute denim', stock=25, image=None)
        db.session.add_all([p1,p2,p3])
        print("Created sample products")
    db.session.commit()
    print("Seed finished.")
