from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from extensions import db, login_manager
from models import User, Livre, Commande
from werkzeug.security import generate_password_hash, check_password_hash

main = Blueprint("main", __name__)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# -------------------- PAGE D'ACCUEIL --------------------
@main.route("/home")
def home():
    return render_template("home.html")

# -------------------- AUTHENTIFICATION --------------------
@main.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        mot_de_passe = request.form["password"]
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.mot_de_passe, mot_de_passe):
            login_user(user)
            if user.role == "admin":
                return redirect(url_for("main.admin_dashboard"))
            elif user.role == "bibliothecaire":
                return redirect(url_for("main.biblio_dashboard"))
            else:
                return redirect(url_for("main.lecteur_dashboard"))
        flash("Identifiants incorrects")
    return render_template("login.html")

@main.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        nom = request.form["nom"]
        email = request.form["email"]
        mot_de_passe = generate_password_hash(request.form["password"])

        if User.query.filter_by(email=email).first():
            flash("Cet email est déjà utilisé.")
            return redirect(url_for("main.register"))

        user = User(nom=nom, email=email, mot_de_passe=mot_de_passe, role="lecteur")
        db.session.add(user)
        db.session.commit()
        flash("Compte créé avec succès. Vous pouvez vous connecter.")
        return redirect(url_for("main.login"))

    return render_template("register.html")

@main.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("main.login"))

# -------------------- ADMIN --------------------
@main.route("/admin/dashboard")
@login_required
def admin_dashboard():
    if current_user.role != "admin":
        return redirect(url_for("main.login"))
    return render_template("admin/dashboard.html")

@main.route("/admin/bibliothecaires", methods=["GET", "POST"])
@login_required
def manage_bibliothecaires():
    if current_user.role != "admin":
        return redirect(url_for("main.login"))

    bibliothecaires = User.query.filter_by(role="bibliothecaire").all()
    return render_template("admin/manage_bibliothecaires.html", bibliothecaires=bibliothecaires)

@main.route("/admin/add_bibliothecaire", methods=["POST"])
@login_required
def add_bibliothecaire():
    if current_user.role != "admin":
        return redirect(url_for("main.login"))

    nom = request.form["nom"]
    email = request.form["email"]
    mot_de_passe = generate_password_hash(request.form["password"])

    if User.query.filter_by(email=email).first():
        flash("Cet email est déjà utilisé.")
        return redirect(url_for("main.manage_bibliothecaires"))

    new_biblio = User(nom=nom, email=email, mot_de_passe=mot_de_passe, role="bibliothecaire")
    db.session.add(new_biblio)
    db.session.commit()
    flash("Bibliothécaire ajouté avec succès.")
    return redirect(url_for("main.manage_bibliothecaires"))

@main.route("/admin/delete_bibliothecaire/<int:id>", methods=["POST"])
@login_required
def delete_bibliothecaire(id):
    if current_user.role != "admin":
        return redirect(url_for("main.login"))

    biblio = User.query.get_or_404(id)
    db.session.delete(biblio)
    db.session.commit()
    flash("Bibliothécaire supprimé.")
    return redirect(url_for("main.manage_bibliothecaires"))

# -------------------- BIBLIOTHECAIRE --------------------
@main.route("/bibliothecaire/dashboard")
@login_required
def biblio_dashboard():
    if current_user.role != "bibliothecaire":
        return redirect(url_for("main.login"))
    return render_template("bibliothecaire/dashboard.html")

@main.route("/bibliothecaire/publier", methods=["GET", "POST"])
@login_required
def publier_livre():
    if current_user.role != "bibliothecaire":
        return redirect(url_for("main.login"))

    if request.method == "POST":
        titre = request.form["titre"]
        auteur = request.form["auteur"]
        livre = Livre(titre=titre, auteur=auteur, bibliothecaire_id=current_user.id)
        db.session.add(livre)
        db.session.commit()
        flash("Livre publié avec succès.")
        return redirect(url_for("main.publier_livre"))

    livres = Livre.query.filter_by(bibliothecaire_id=current_user.id).all()
    return render_template("bibliothecaire/publier_livre.html", livres=livres)

@main.route("/bibliothecaire/commandes")
@login_required
def voir_commandes():
    if current_user.role != "bibliothecaire":
        return redirect(url_for("main.login"))

    commandes = Commande.query.join(Livre).filter(Livre.bibliothecaire_id == current_user.id).all()
    return render_template("bibliothecaire/commandes.html", commandes=commandes)

@main.route("/bibliothecaire/commande/confirmer/<int:id>", methods=["POST"])
@login_required
def confirmer_commande(id):
    if current_user.role != "bibliothecaire":
        return redirect(url_for("main.login"))

    commande = Commande.query.get_or_404(id)
    commande.statut = "confirmé"
    db.session.commit()
    return redirect(url_for("main.voir_commandes"))

@main.route("/bibliothecaire/commande/refuser/<int:id>", methods=["POST"])
@login_required
def refuser_commande(id):
    if current_user.role != "bibliothecaire":
        return redirect(url_for("main.login"))

    commande = Commande.query.get_or_404(id)
    commande.statut = "refusé"
    db.session.commit()
    return redirect(url_for("main.voir_commandes"))

# -------------------- LECTEUR --------------------
@main.route("/lecteur/dashboard")
@login_required
def lecteur_dashboard():
    if current_user.role != "lecteur":
        return redirect(url_for("main.login"))
    return render_template("lecteur/dashboard.html")

@main.route("/lecteur/livres")
@login_required
def liste_livres():
    if current_user.role != "lecteur":
        return redirect(url_for("main.login"))

    livres = Livre.query.all()
    return render_template("lecteur/liste_livres.html", livres=livres)

@main.route("/lecteur/commande/<int:id>", methods=["POST"])
@login_required
def commander_livre(id):
    if current_user.role != "lecteur":
        return redirect(url_for("main.login"))

    livre = Livre.query.get_or_404(id)
    commande = Commande(lecteur_id=current_user.id, livre_id=livre.id)
    db.session.add(commande)
    db.session.commit()
    flash("Commande envoyée.")
    return redirect(url_for("main.liste_livres"))

@main.route("/lecteur/mes_commandes")
@login_required
def mes_commandes():
    if current_user.role != "lecteur":
        return redirect(url_for("main.login"))

    commandes = Commande.query.filter_by(lecteur_id=current_user.id).all()
    return render_template("lecteur/mes_commandes.html", commandes=commandes)

@main.route("/lecteur/commande/annuler/<int:id>", methods=["POST"])
@login_required
def annuler_commande(id):
    if current_user.role != "lecteur":
        return redirect(url_for("main.login"))

    commande = Commande.query.get_or_404(id)
    if commande.statut == "en_attente":
        commande.statut = "annulé"
        db.session.commit()
        flash("Commande annulée.")
    return redirect(url_for("main.mes_commandes"))
