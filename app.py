from flask import Flask
from config import Config
from extensions import db, login_manager

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)

    with app.app_context():
        from models import User  # import ici
        db.create_all()

        # Création admin par défaut
        from werkzeug.security import generate_password_hash
        if not User.query.filter_by(role="admin").first():
            admin = User(
                nom="Administrateur",
                email="admin@biblio.com",
                mot_de_passe=generate_password_hash("admin123"),
                role="admin"
            )
            db.session.add(admin)
            db.session.commit()

    from routes import main
    app.register_blueprint(main)

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
