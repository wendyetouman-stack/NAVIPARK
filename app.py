from math import ceil
from datetime import datetime, timedelta
from functools import wraps
from flask import Flask, jsonify, request, render_template, session, redirect
from werkzeug.security import generate_password_hash, check_password_hash
import psycopg2
from psycopg2.extras import RealDictCursor
from zoneinfo import ZoneInfo
from config import DATABASE_URL, SECRET_KEY

app = Flask(__name__,static_folder="public/static")
app.secret_key = SECRET_KEY

FUSEAU = ZoneInfo("Africa/Douala")

def maintenant():
    """Heure locale du Cameroun (le serveur Vercel tourne en UTC)."""
    return datetime.now(FUSEAU).replace(tzinfo=None)

def get_db():
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

def curseur(db):
    cur = db.cursor()
    # NOW() et CURRENT_DATE donnent l'heure du Cameroun pour cette transaction
    cur.execute("SET LOCAL TIME ZONE 'Africa/Douala'")
    return cur

def requete(sql, params=(), un=False):
    db = get_db()
    try:
        with curseur(db) as cur:
            cur.execute(sql, params)
            return cur.fetchone() if un else cur.fetchall()
    finally:
        db.close()

def transaction(*ops):
    db = get_db()
    try:
        ids = []
        with curseur(db) as cur:
            for sql, params in ops:
                cur.execute(sql, params)
                # INSERT ... RETURNING id : on recupere l'id genere
                ids.append(list(cur.fetchone().values())[0] if cur.description else None)
        db.commit()
        return ids
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

@app.route("/")
def accueil():
    return render_template("accueil.html")

@app.route("/parking")
def page_parking():
    return render_template("index.html")



#route pour récupérer les informations d'un parking spécifique

@app.route("/api/parkings")
def parkings():
    return jsonify(requete("""
        SELECT p.id_parking, p.nom, p.ville, p.capacite_totale,
               COUNT(*) FILTER (WHERE pl.statut='libre') AS libres,
               COUNT(*) FILTER (WHERE pl.statut='occupee') AS occupees,
               COUNT(*) FILTER (WHERE pl.statut='reservee') AS reservees
        FROM parking p LEFT JOIN place pl ON pl.id_parking = p.id_parking
        GROUP BY p.id_parking"""))

@app.route("/api/parkings/<int:id_parking>/places")
def places(id_parking):
    return jsonify(requete(
        "SELECT id_place, numero, niveau, statut FROM place "
        "WHERE id_parking=%s ORDER BY niveau, numero", (id_parking,)))
    
@app.route("/api/mes-vehicules")
def mes_vehicules():
    if "id_client" not in session:
        return jsonify(erreur="Non connecté"), 401
    return jsonify(requete(
        "SELECT id_vehicule, plaque, marque, modele, couleur "
        "FROM vehicule WHERE id_client=%s", (session["id_client"],)))

@app.route("/api/vehicules", methods=["POST"])
def ajouter_vehicule():
    if "id_client" not in session:
        return jsonify(erreur="Non connecté"), 401
    d = request.get_json()
    if not d.get("plaque", "").strip():
        return jsonify(erreur="La plaque est obligatoire."), 400
    ids = transaction((
        "INSERT INTO vehicule (id_client,plaque,marque,modele,couleur) "
        "VALUES (%s,%s,%s,%s,%s) RETURNING id_vehicule",
        (session["id_client"], d["plaque"].strip().upper(), d.get("marque", ""),
         d.get("modele", ""), d.get("couleur", ""))))
    return jsonify(id_vehicule=ids[0]), 201

@app.route("/api/parkings/<int:id_parking>/tarif")
def tarif_parking(id_parking):
    t = requete("SELECT id_tarif, libelle, prix_heure, prix_jour FROM tarif "
                "WHERE id_parking=%s LIMIT 1", (id_parking,), un=True)
    return jsonify(t or {})    
    
#route pour reserver une place de parking

@app.route("/api/reservations", methods=["POST"])
def reserver():
    if "id_client" not in session:
        return jsonify(erreur="Veuillez vous connecter."), 401
    d = request.get_json()
    try:
        debut = datetime.fromisoformat(d["date_debut"])
        fin = datetime.fromisoformat(d["date_fin"])
    except (KeyError, ValueError):
        return jsonify(erreur="Dates invalides."), 400
    if fin <= debut:
        return jsonify(erreur="La fin doit être après le début."), 400
    if debut < maintenant() - timedelta(minutes=5):
        return jsonify(erreur="Le début ne peut pas être dans le passé."), 400
    veh = requete("SELECT id_vehicule FROM vehicule WHERE id_vehicule=%s AND id_client=%s",
                  (d.get("id_vehicule"), session["id_client"]), un=True)
    if not veh:
        return jsonify(erreur="Véhicule invalide."), 400
    place = requete("SELECT statut FROM place WHERE id_place=%s", (d.get("id_place"),), un=True)
    if not place or place["statut"] != "libre":
        return jsonify(erreur="Cette place n'est plus disponible."), 409
    ids = transaction(
        ("INSERT INTO reservation (id_client,id_vehicule,id_place,date_debut,date_fin,statut) "
         "VALUES (%s,%s,%s,%s,%s,'en_attente') RETURNING id_reservation",
         (session["id_client"], d["id_vehicule"], d["id_place"], debut, fin)),
        ("UPDATE place SET statut='reservee' WHERE id_place=%s", (d["id_place"],)),
    )
    return jsonify(id_reservation=ids[0]), 201
 #routes pour l'entrée et la sortie des véhicules
 
@app.route("/api/entree", methods=["POST"])
def entree():
    d = request.get_json()
    id_res = d.get("id_reservation")
    place = requete("SELECT statut FROM place WHERE id_place=%s", (d["id_place"],), un=True)
    ok = place and (place["statut"] == "libre" or (place["statut"] == "reservee" and id_res))
    if not ok:
        return jsonify(erreur="place indisponible"), 409
    ids = transaction(
        ("INSERT INTO session_parking (id_vehicule,id_place,id_reservation,id_tarif,heure_entree) "
         "VALUES (%s,%s,%s,%s,NOW()) RETURNING id_session",
         (d["id_vehicule"], d["id_place"], id_res, d["id_tarif"])),
        ("UPDATE place SET statut='occupee' WHERE id_place=%s", (d["id_place"],)),
    )
    return jsonify(id_session=ids[0]), 201

#routes pour la sortie et le paiement

@app.route("/api/sortie/<int:id_session>", methods=["POST"])
def sortie(id_session):
    s = requete("""SELECT s.id_place, s.heure_sortie, t.prix_heure,
                   FLOOR(EXTRACT(EPOCH FROM (NOW() - s.heure_entree)) / 60)::int AS minutes
                   FROM session_parking s JOIN tarif t ON t.id_tarif = s.id_tarif
                   WHERE s.id_session=%s""", (id_session,), un=True)
    if not s or s["heure_sortie"]:
        return jsonify(erreur="session introuvable ou déjà terminée"), 400
    heures = max(1, ceil(s["minutes"] / 60))
    montant = heures * s["prix_heure"]
    transaction(
        ("UPDATE session_parking SET heure_sortie=NOW(), montant_total=%s WHERE id_session=%s",
         (montant, id_session)),
        ("UPDATE place SET statut='libre' WHERE id_place=%s", (s["id_place"],)),
    )
    return jsonify(heures=heures, montant_total=montant)

#routes pour le paiement

@app.route("/api/paiement/<int:id_session>", methods=["POST"])
def payer(id_session):
    d = request.get_json()
    s = requete("SELECT montant_total FROM session_parking WHERE id_session=%s",
                (id_session,), un=True)
    if not s or s["montant_total"] is None:
        return jsonify(erreur="session non terminée"), 400
    ids = transaction(
        ("INSERT INTO paiement (id_session,montant,mode_paiement,date_paiement,statut) "
         "VALUES (%s,%s,%s,NOW(),'paye') RETURNING id_paiement",
         (id_session, s["montant_total"], d["mode_paiement"])),
    )
    return jsonify(id_paiement=ids[0]), 201

 #routes pour l'Arduino
 
@app.route("/api/releve", methods=["POST"])  # pour l'Arduino plus tard
def releve():
    d = request.get_json()
    cap = requete("SELECT id_place FROM capteur WHERE id_capteur=%s", (d["id_capteur"],), un=True)
    if not cap or d["etat"] not in ("libre", "occupee"):
        return jsonify(erreur="données invalides"), 400
    ops = [("INSERT INTO releve_capteur (id_capteur,date_heure,etat) VALUES (%s,NOW(),%s)",
            (d["id_capteur"], d["etat"]))]
    if d["etat"] == "occupee":
        ops.append(("UPDATE place SET statut='occupee' WHERE id_place=%s", (cap["id_place"],)))
    else:
        ops.append(("UPDATE place SET statut='libre' WHERE id_place=%s AND statut='occupee'",
                    (cap["id_place"],)))
    transaction(*ops)
    return jsonify(ok=True), 201

#routes pour l'inscription et la connexion des clients

@app.route("/api/statut-session")
def statut_session():
    admin = False
    if "id_client" in session:
        u = requete("SELECT role FROM client WHERE id_client=%s", (session["id_client"],), un=True)
        admin = bool(u and u["role"] == "admin")
    return jsonify(connecte="id_client" in session, prenom=session.get("prenom"), admin=admin)

@app.route("/api/inscription", methods=["POST"])
def inscription():
    d = request.get_json()
    champs = ("nom", "prenom", "telephone", "email", "mot_de_passe")
    if not all(d.get(c, "").strip() for c in champs):
        return jsonify(erreur="Tous les champs sont obligatoires."), 400
    if len(d["mot_de_passe"]) < 6:
        return jsonify(erreur="Le mot de passe doit contenir au moins 6 caractères."), 400
    if requete("SELECT id_client FROM client WHERE email=%s", (d["email"],), un=True):
        return jsonify(erreur="Cet email est déjà utilisé."), 409
    ids = transaction((
        "INSERT INTO client (nom,prenom,telephone,email,mot_de_passe,date_inscription) "
        "VALUES (%s,%s,%s,%s,%s,NOW()) RETURNING id_client",
        (d["nom"], d["prenom"], d["telephone"], d["email"],
         generate_password_hash(d["mot_de_passe"])),
    ))
    session["id_client"] = ids[0]
    session["prenom"] = d["prenom"]
    return jsonify(ok=True), 201
@app.route("/connexion")
def page_connexion():
    return render_template("connexion.html")

@app.route("/api/connexion", methods=["POST"])
def connexion():
    d = request.get_json()
    c = requete("SELECT id_client, prenom, mot_de_passe FROM client WHERE email=%s",
                (d.get("email", ""),), un=True)
    if not c or not check_password_hash(c["mot_de_passe"], d.get("mot_de_passe", "")):
        return jsonify(erreur="Email ou mot de passe incorrect."), 401
    session["id_client"] = c["id_client"]
    session["prenom"] = c["prenom"]
    return jsonify(ok=True)

@app.route("/deconnexion")
def deconnexion():
    session.clear()
    return redirect("/")

DELAI_PAIEMENT_MIN = 15

def liberer_reservations_expirees():
    expirees = requete(
        "SELECT id_reservation, id_place FROM reservation "
        "WHERE statut='en_attente' "
        "AND date_creation < NOW() - %s * INTERVAL '1 minute'", (DELAI_PAIEMENT_MIN,))
    for r in expirees:
        transaction(
            ("UPDATE reservation SET statut='annulee' WHERE id_reservation=%s",
             (r["id_reservation"],)),
            ("UPDATE place SET statut='libre' WHERE id_place=%s AND statut='reservee'",
             (r["id_place"],)),
        )

@app.before_request
def nettoyage():
    if request.path.startswith("/api/"):
        liberer_reservations_expirees()

@app.route("/api/reservations/<int:id_reservation>/payer", methods=["POST"])
def payer_reservation(id_reservation):
    if "id_client" not in session:
        return jsonify(erreur="Veuillez vous connecter."), 401
    d = request.get_json()
    mode = d.get("mode_paiement")
    if mode not in ("mobile_money", "carte", "especes"):
        return jsonify(erreur="Mode de paiement invalide."), 400

    r = requete("SELECT r.id_reservation, r.id_place, r.date_debut, r.date_fin, r.statut, "
                "t.prix_heure "
                "FROM reservation r "
                "JOIN place p ON p.id_place = r.id_place "
                "JOIN tarif t ON t.id_parking = p.id_parking "
                "WHERE r.id_reservation=%s AND r.id_client=%s",
                (id_reservation, session["id_client"]), un=True)
    if not r:
        return jsonify(erreur="Réservation introuvable."), 404
    if r["statut"] != "en_attente":
        return jsonify(erreur="Cette réservation n'est plus à payer "
                              "(déjà payée ou expirée)."), 409

    heures = max(1, ceil((r["date_fin"] - r["date_debut"]).total_seconds() / 3600))
    montant = heures * r["prix_heure"]

    # Simulation : on enregistre directement le paiement comme réussi.
    ids = transaction(
        ("INSERT INTO paiement (id_reservation,montant,mode_paiement,date_paiement,statut) "
         "VALUES (%s,%s,%s,NOW(),'paye') RETURNING id_paiement",
         (id_reservation, montant, mode)),
        ("UPDATE reservation SET statut='confirmee' WHERE id_reservation=%s",
         (id_reservation,)),
    )
    return jsonify(id_paiement=ids[0], montant=float(montant)), 201

@app.route("/api/reservations/<int:id_reservation>/annuler", methods=["POST"])
def annuler_reservation(id_reservation):
    if "id_client" not in session:
        return jsonify(erreur="Veuillez vous connecter."), 401
    r = requete("SELECT id_place, statut FROM reservation "
                "WHERE id_reservation=%s AND id_client=%s",
                (id_reservation, session["id_client"]), un=True)
    if not r or r["statut"] != "en_attente":
        return jsonify(erreur="Annulation impossible."), 409
    transaction(
        ("UPDATE reservation SET statut='annulee' WHERE id_reservation=%s", (id_reservation,)),
        ("UPDATE place SET statut='libre' WHERE id_place=%s AND statut='reservee'", (r["id_place"],)),
    )
    return jsonify(ok=True)

@app.route("/api/ma-reservation")
def ma_reservation():
    if "id_client" not in session:
        return jsonify(erreur="Non connecté"), 401
    return jsonify(requete("""
        SELECT r.id_reservation, r.statut,
               CASE WHEN r.date_debut <= NOW() THEN 'en_cours' ELSE 'a_venir' END AS phase,
               TO_CHAR(r.date_debut, 'DD/MM/YYYY "à" HH24"h"MI') AS debut,
               TO_CHAR(r.date_fin,   'DD/MM/YYYY "à" HH24"h"MI') AS fin,
               p.numero, pk.nom AS parking,
               v.plaque, v.marque, v.modele,
               COALESCE(pay.montant,
                        CEIL(EXTRACT(EPOCH FROM (r.date_fin - r.date_debut)) / 3600) * t.prix_heure
               ) AS montant
        FROM reservation r
        JOIN place p    ON p.id_place = r.id_place
        JOIN parking pk ON pk.id_parking = p.id_parking
        JOIN vehicule v ON v.id_vehicule = r.id_vehicule
        LEFT JOIN tarif t    ON t.id_parking = p.id_parking
        LEFT JOIN paiement pay ON pay.id_reservation = r.id_reservation AND pay.statut = 'paye'
        WHERE r.id_client = %s
          AND r.statut IN ('en_attente', 'confirmee')
          AND r.date_fin >= NOW()
        ORDER BY r.date_debut""", (session["id_client"],)))
    
def admin_requis(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "id_client" not in session:
            return jsonify(erreur="Non connecté"), 401
        u = requete("SELECT role FROM client WHERE id_client=%s", (session["id_client"],), un=True)
        if not u or u["role"] != "admin":
            return jsonify(erreur="Accès réservé à l'administrateur."), 403
        return f(*args, **kwargs)
    return wrapper

@app.route("/admin")
def page_admin():
    if "id_client" not in session:
        return redirect("/connexion")
    u = requete("SELECT role FROM client WHERE id_client=%s", (session["id_client"],), un=True)
    if not u or u["role"] != "admin":
        return "Accès réservé à l'administrateur.", 403
    return render_template("admin.html")

@app.route("/api/admin/stats")
@admin_requis
def admin_stats():
    places = requete("""SELECT COUNT(*) FILTER (WHERE statut='libre') AS libres,
                        COUNT(*) FILTER (WHERE statut='occupee') AS occupees,
                        COUNT(*) FILTER (WHERE statut='reservee') AS reservees FROM place""", un=True)
    rev = requete("""SELECT
        COALESCE(SUM(CASE WHEN date_paiement::date = CURRENT_DATE THEN montant END),0) AS jour,
        COALESCE(SUM(montant),0) AS total
        FROM paiement WHERE statut='paye'""", un=True)
    actives = requete("""SELECT COUNT(*) AS n FROM reservation
                         WHERE statut IN ('en_attente','confirmee') AND date_fin >= NOW()""", un=True)
    clients = requete("SELECT COUNT(*) AS n FROM client WHERE role='client'", un=True)
    hs = requete("SELECT COUNT(*) AS n FROM capteur WHERE etat_marche <> 'actif'", un=True)
    return jsonify(libres=int(places["libres"]), occupees=int(places["occupees"]),
                   reservees=int(places["reservees"]),
                   revenu_jour=float(rev["jour"]), revenu_total=float(rev["total"]),
                   reservations_actives=actives["n"], clients=clients["n"],
                   capteurs_hs=hs["n"])

@app.route("/api/admin/reservations")
@admin_requis
def admin_reservations():
    statut = request.args.get("statut", "")
    if statut not in ("", "en_attente", "confirmee", "annulee"):
        return jsonify(erreur="Statut invalide."), 400
    return jsonify(requete("""
        SELECT r.id_reservation, r.statut,
               CONCAT(c.prenom, ' ', c.nom) AS client, c.telephone,
               p.numero, pk.nom AS parking, v.plaque,
               TO_CHAR(r.date_debut, 'DD/MM/YYYY HH24"h"MI') AS debut,
               TO_CHAR(r.date_fin,   'DD/MM/YYYY HH24"h"MI') AS fin,
               pay.montant
        FROM reservation r
        JOIN client c   ON c.id_client = r.id_client
        JOIN place p    ON p.id_place = r.id_place
        JOIN parking pk ON pk.id_parking = p.id_parking
        JOIN vehicule v ON v.id_vehicule = r.id_vehicule
        LEFT JOIN paiement pay ON pay.id_reservation = r.id_reservation AND pay.statut = 'paye'
        WHERE (%s = '' OR r.statut = %s)
        ORDER BY r.id_reservation DESC LIMIT 200""", (statut, statut)))

@app.route("/api/admin/paiements")
@admin_requis
def admin_paiements():
    return jsonify(requete("""
        SELECT pay.id_paiement, pay.mode_paiement, pay.statut, pay.montant,
               TO_CHAR(pay.date_paiement, 'DD/MM/YYYY HH24"h"MI') AS date_p,
               CONCAT(c.prenom, ' ', c.nom) AS client, p.numero
        FROM paiement pay
        LEFT JOIN reservation r ON r.id_reservation = pay.id_reservation
        LEFT JOIN client c      ON c.id_client = r.id_client
        LEFT JOIN place p       ON p.id_place = r.id_place
        ORDER BY pay.id_paiement DESC LIMIT 200"""))

@app.route("/api/admin/capteurs")
@admin_requis
def admin_capteurs():
    return jsonify(requete("""
        SELECT cp.id_capteur, cp.reference, cp.etat_marche, p.numero,
               (SELECT rc.etat FROM releve_capteur rc
                WHERE rc.id_capteur = cp.id_capteur
                ORDER BY rc.date_heure DESC LIMIT 1) AS dernier_etat,
               (SELECT TO_CHAR(MAX(rc.date_heure), 'DD/MM/YYYY HH24"h"MI')
                FROM releve_capteur rc WHERE rc.id_capteur = cp.id_capteur) AS dernier_releve
        FROM capteur cp JOIN place p ON p.id_place = cp.id_place
        ORDER BY p.numero"""))    
    
if __name__ == "__main__":
    app.run(debug=True)