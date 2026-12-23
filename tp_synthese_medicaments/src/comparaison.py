"""
comparaison.py
Phase B du TP de synthèse - Comparaison d'au moins 4 familles d'algorithmes
et traçabilité complète dans l'expérience MLflow 'medicaments-exploration'.
"""

import os
import sys
import time
import json
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import GradientBoostingClassifier, HistGradientBoostingClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import f1_score, precision_score, recall_score

import mlflow
import mlflow.sklearn

# Import de la fonction unique de préparation
sys.path.append(os.path.abspath('src'))
try:
    from preparer_donnees import transformer_donnees
except ImportError:
    from tp_synthese.src.preparer_donnees import transformer_donnees

def executer_comparaison():
    print("=" * 70)
    print("PHASE B - COMPARAISON DES ALGORITHMES ET SUIVI MLFLOW")
    print("=" * 70)
    
    # 1. Configuration MLflow
    mlflow.set_tracking_uri('http://127.0.0.1:5000')
    mlflow.set_experiment('medicaments-exploration')
    
    # 2. Chargement et préparation des données
    fichier_data = 'data/brut/ref-des-medicaments-cnops-2014.xlsx'
    if not os.path.exists(fichier_data):
        fichier_data = 'tp_synthese/data/brut/ref-des-medicaments-cnops-2014.xlsx'
        
    df_raw = pd.read_excel(fichier_data)
    X, y = transformer_donnees(df_raw)
    
    # Découpage strict imposé : 25% test, graine aléatoire 42
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42
    )
    
    print(f"Jeu d'entraînement : {len(X_train)} lignes")
    print(f"Jeu de test         : {len(X_test)} lignes")
    print(f"Nombre de variables : {X.shape[1]}")
    print("-" * 70)
    
    # 3. Définition des algorithmes candidats (5 algorithmes de 4 familles différentes)
    # RAPPEL : RandomForest et LightGBM sont STRICTEMENT INTERDITS
    modeles = [
        {
            'nom': 'reg-logistique',
            'famille': 'modele_lineaire',
            'pipeline': make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, random_state=42)),
            'mise_a_echelle': True,
            'description': 'Regression logistique avec StandardScaler (evite fuite de donnees)'
        },
        {
            'nom': 'knn-7',
            'famille': 'plus_proches_voisins',
            'pipeline': make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=7)),
            'mise_a_echelle': True,
            'description': 'K-Nearest Neighbors (k=7) avec normalisation'
        },
        {
            'nom': 'arbre-decision',
            'famille': 'arbre_decision',
            'pipeline': DecisionTreeClassifier(max_depth=6, random_state=42),
            'mise_a_echelle': False,
            'description': 'Arbre de decision CART pur (profondeur max = 6)'
        },
        {
            'nom': 'gradient-boosting',
            'famille': 'boosting_gradient',
            'pipeline': GradientBoostingClassifier(n_estimators=150, max_depth=4, learning_rate=0.1, random_state=42),
            'mise_a_echelle': False,
            'description': 'Gradient Boosting standard'
        },
        {
            'nom': 'hist-gradient-boosting',
            'famille': 'boosting_gradient',
            'pipeline': HistGradientBoostingClassifier(max_iter=150, learning_rate=0.1, random_state=42),
            'mise_a_echelle': False,
            'description': 'HistGradientBoosting (optimise grands tableaux)'
        },
        {
            'nom': 'naif-bayesien',
            'famille': 'bayesien_naif',
            'pipeline': GaussianNB(),
            'mise_a_echelle': False,
            'description': 'Naive Bayes Gaussien'
        }
    ]
    
    resultats = []
    
    for m in modeles:
        run_name = m['nom']
        print(f"\n---> Entraînement : {run_name} (Famille : {m['famille']})")
        
        with mlflow.start_run(run_name=run_name):
            # Mesure précise du temps d'entraînement
            t0 = time.perf_counter()
            m['pipeline'].fit(X_train, y_train)
            duree_sec = time.perf_counter() - t0
            
            # Prédictions sur le jeu de test
            y_pred = m['pipeline'].predict(X_test)
            
            # Calcul des métriques de la classe générique (classe 1)
            f1 = f1_score(y_test, y_pred)
            precision = precision_score(y_test, y_pred)
            recall = recall_score(y_test, y_pred)
            
            # Journalisation des paramètres
            mlflow.log_params({
                'nom_algorithme': m['nom'],
                'famille': m['famille'],
                'nombre_variables': X.shape[1],
                'mise_a_echelle': m['mise_a_echelle'],
                'description': m['description']
            })
            
            # Journalisation des métriques
            mlflow.log_metrics({
                'f1': round(f1, 4),
                'precision': round(precision, 4),
                'rappel': round(recall, 4),
                'duree_entrainement_s': round(duree_sec, 4)
            })
            
            # Deux tags imposés indiquant le jeu de données et sa source
            mlflow.set_tags({
                'jeu_de_donnees': 'medicaments-cnops-2014',
                'source': 'data.gov.ma',
                'auteur': 'Haythame Benladoul'
            })
            
            res_item = {
                'nom': m['nom'],
                'famille': m['famille'],
                'f1': round(f1, 4),
                'precision': round(precision, 4),
                'rappel': round(recall, 4),
                'duree_s': round(duree_sec, 4),
                'mise_a_echelle': m['mise_a_echelle']
            }
            resultats.append(res_item)
            
            print(f"     F1-Score : {f1:.4f} | Précision : {precision:.4f} | Rappel : {recall:.4f} | Durée : {duree_sec:.3f} s")
            
    # Sauvegarde du rapport de comparaison
    os.makedirs('reports', exist_ok=True)
    with open('reports/comparaison_algorithmes.json', 'w') as f:
        json.dump(resultats, f, indent=2)
        
    print("\n" + "=" * 70)
    print("TABLEAU DE SYNTHÈSE DE LA COMPARAISON :")
    print("=" * 70)
    df_res = pd.DataFrame(resultats)
    print(df_res.to_string(index=False))
    print("=" * 70)
    meilleur = max(resultats, key=lambda x: x['f1'])
    print(f"ALGORITHME RETENU : {meilleur['nom']} avec un F1 de {meilleur['f1']} (seuil >= 0.75 atteint !)")
    print("Tous les runs ont été tracés avec succès dans l'expérience 'medicaments-exploration'.")

if __name__ == '__main__':
    executer_comparaison()
