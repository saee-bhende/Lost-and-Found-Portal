from flask import Flask, render_template
from config import Config
from extensions import db, login_manager, csrf
from models import User

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize Extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register Blueprints
    from routes import main
    app.register_blueprint(main)

    # Custom Error Handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('404.html'), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('500.html'), 500

    @app.errorhandler(403)
    def forbidden(e):
        return render_template('404.html', error_title="Forbidden Action", error_msg="You do not have permission to access this resource."), 403

    return app

app = create_app()

def init_db():
    with app.app_context():
        db.create_all()
        # Seed initial Admin user if not present
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                email='admin@lostfound.com',
                full_name='System Administrator',
                role='Admin'
            )
            admin.set_password('Admin@123')
            db.session.add(admin)
            db.session.commit()
            print("--> Seeded default Admin user: admin@lostfound.com / Admin@123")

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)