from extensions import db
from flask_login import UserMixin

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    mot_de_passe = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin, bibliothecaire, lecteur

class Livre(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    auteur = db.Column(db.String(100), nullable=False)
    disponible = db.Column(db.Boolean, default=True)
    bibliothecaire_id = db.Column(db.Integer, db.ForeignKey('user.id'))

class Commande(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    lecteur_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    livre_id = db.Column(db.Integer, db.ForeignKey('livre.id'))
    statut = db.Column(db.String(20), default="en_attente")

    lecteur = db.relationship("User", foreign_keys=[lecteur_id])
    livre = db.relationship("Livre", foreign_keys=[livre_id])
