"""
entrainer.py
Étape 2 du pipeline : chargement du jeu d'entraînement train.csv,
instanciation de l'algorithme choisi dans params.yaml, entraînement et sauvegarde.
"""

import os
import yaml
import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import GradientBoostingClassifier, HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

def etape_entrainement():
    with open('params.yaml', 'r', encoding='utf-8') as f:
        cfg = yaml.safe_load(f)['entrainement']
        
    algo_nom = cfg['algorithme']
    
    train_df = pd.read_csv('data/prepare/train.csv')
    X_train = train_df.drop(columns='generique').astype('float64')
    y_train = train_df['generique'].astype('int64')
    
    if algo_nom == 'hist_gradient_boosting':
        params = cfg.get('hist_gradient_boosting', {})
        modele = HistGradientBoostingClassifier(**params)
    elif algo_nom == 'gradient_boosting':
        params = cfg.get('gradient_boosting', {})
        modele = GradientBoostingClassifier(**params)
    elif algo_nom == 'arbre_decision':
        params = cfg.get('arbre_decision', {})
        modele = DecisionTreeClassifier(**params)
    elif algo_nom == 'reg_logistique':
        params = cfg.get('reg_logistique', {})
        modele = make_pipeline(StandardScaler(), LogisticRegression(**params))
    else:
        raise ValueError(f"Algorithme inconnu dans params.yaml : {algo_nom}")
        
    modele.fit(X_train, y_train)
    
    os.makedirs('models', exist_ok=True)
    joblib.dump(modele, 'models/model.pkl')
    print(f"entrainement : algorithme '{algo_nom}' entraîné et écrit dans models/model.pkl ({len(X_train)} lignes).")

if __name__ == '__main__':
    etape_entrainement()
