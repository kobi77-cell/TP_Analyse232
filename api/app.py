from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from flask_migrate import Migrate
import numpy as np
from sklearn.linear_model import LinearRegression

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///reserve.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'dev_key_secret'

db = SQLAlchemy(app)

class Observation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    espece = db.Column(db.String(100), nullable=False)
    categorie = db.Column(db.String(50), nullable=False) 
    quantite = db.Column(db.Integer, nullable=False)
    pays = db.Column(db.String(100), nullable=False)    
    etat_sante = db.Column(db.String(20), nullable=False)
    date_soumission = db.Column(db.DateTime, default=datetime.utcnow)
    commentaire = db.Column(db.Text)

migrate = Migrate(app, db)

@app.route('/')
def index():
    pays_list = ["Cameroun", "France", "Canada", "Sénégal", "Belgique", "Suisse", "Côte d'Ivoire", "Maroc", "Algérie", "Autre"]
    categories = ["Vertébré", "Invertébré", "Aquatique", "Insecte"]
    return render_template('index.html', pays=pays_list, categories=categories)

@app.route('/submit', methods=['POST'])
def submit():
    try:
        nouvelle_obs = Observation(
            espece=request.form.get('espece'),
            categorie=request.form.get('categorie'),
            quantite=int(request.form.get('quantite')),
            pays=request.form.get('pays'),
            etat_sante=request.form.get('etat_sante'),
            commentaire=request.form.get('commentaire')
        )
        db.session.add(nouvelle_obs)
        db.session.commit()
        return redirect(url_for('dashboard'))
    except Exception as e:
        return f"Erreur : {e}", 400

@app.route('/dashboard')
def dashboard():
    observations = Observation.query.order_by(Observation.date_soumission.asc()).all()
    
    # --- PRÉPARATION DES DONNÉES POUR LES GRAPHIQUES ---
    labels = [obs.date_soumission.strftime('%d/%m') for obs in observations]
    data_quantite = [obs.quantite for obs in observations]
    
    # --- RÉGRESSIONS ---
    prediction_simple = 0
    prediction_double = 0

    
    if len(observations) > 2:
        # X = Temps (index), Y = Quantité
        X = np.array(range(len(observations))).reshape(-1, 1)
        y = np.array(data_quantite)

        # 1. Régression Linéaire Simple (Temps -> Quantité)
        model_simple = LinearRegression().fit(X, y)
        prediction_simple = model_simple.predict([[len(observations)]])[0]

        # 2. Régression Double/Multiple (Temps + Catégorie encodée -> Quantité)
        # Mapping simple des catégories en nombres pour l'exemple
        cat_mapping = {"Vertébré": 1, "Invertébré": 2, "Aquatique": 3, "Insecte": 4}
        X_double = np.array([[i, cat_mapping.get(obs.categorie, 0)] for i, obs in enumerate(observations)])
        
        model_double = LinearRegression().fit(X_double, y)
        # Prédiction pour le prochain point avec la catégorie du dernier élément
        last_cat = cat_mapping.get(observations[-1].categorie, 0)
        prediction_double = model_double.predict([[len(observations), last_cat]])[0]

    return render_template('dashboard.html', 
                           # On ajoute list() autour de reversed()
                           observations=list(reversed(observations)), 
                           labels=labels, 
                           data_quantite=data_quantite,
                           pred_simple=round(prediction_simple, 2),
                           pred_double=round(prediction_double, 2))
    # return render_template('dashboard.html', 
    #                        observations=reversed(observations), 
    #                        labels=labels, 
    #                        data_quantite=data_quantite,
    #                        pred_simple=round(prediction_simple, 2),
    #                        pred_double=round(prediction_double, 2))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True) 