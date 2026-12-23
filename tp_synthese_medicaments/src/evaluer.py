"""
evaluer.py
Étape 3 du pipeline : chargement de test.csv et du modèle entraîné models/model.pkl,
calcul des métriques (F1, précision, rappel) et sauvegarde de la matrice de confusion.
"""

import os
import json
import joblib
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import f1_score, precision_score, recall_score, ConfusionMatrixDisplay

def etape_evaluation():
    test_df = pd.read_csv('data/prepare/test.csv')
    X_test = test_df.drop(columns='generique').astype('float64')
    y_test = test_df['generique'].astype('int64')
    
    modele = joblib.load('models/model.pkl')
    y_pred = modele.predict(X_test)
    
    mets = {
        'f1': round(float(f1_score(y_test, y_pred)), 4),
        'precision': round(float(precision_score(y_test, y_pred)), 4),
        'recall': round(float(recall_score(y_test, y_pred)), 4)
    }
    
    os.makedirs('reports', exist_ok=True)
    with open('reports/metrics.json', 'w', encoding='utf-8') as f:
        json.dump(mets, f, indent=2)
        
    disp = ConfusionMatrixDisplay.from_predictions(
        y_test, y_pred,
        display_labels=['Princeps (0)', 'Générique (1)'],
        cmap='Blues'
    )
    plt.title("Matrice de Confusion - Modèle Médicaments")
    plt.savefig('reports/confusion.png', dpi=120, bbox_inches='tight')
    plt.close()
    
    print(f"evaluation : {mets}")

if __name__ == '__main__':
    etape_evaluation()
