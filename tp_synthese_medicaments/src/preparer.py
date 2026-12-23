"""
preparer.py
Étape 1 du pipeline : lecture du fichier XLSX brut, transformation numérique
via transformer_donnees(), découpage train/test selon params.yaml et sauvegarde CSV.
"""

import os
import sys
import yaml
import pandas as pd
from sklearn.model_selection import train_test_split

sys.path.append(os.path.abspath('src'))
try:
    from preparer_donnees import transformer_donnees
except ImportError:
    from tp_synthese.src.preparer_donnees import transformer_donnees

def etape_preparation():
    # Lecture des paramètres
    with open('params.yaml', 'r', encoding='utf-8') as f:
        p = yaml.safe_load(f)['preparation']
        
    chemin_xlsx = 'data/brut/ref-des-medicaments-cnops-2014.xlsx'
    if not os.path.exists(chemin_xlsx):
        chemin_xlsx = 'tp_synthese/data/brut/ref-des-medicaments-cnops-2014.xlsx'
        
    df_raw = pd.read_excel(chemin_xlsx)
    X, y = transformer_donnees(df_raw)
    
    # Concaténation pour sauvegarder des fichiers complets avec la cible 'generique'
    df_complet = pd.concat([X, y], axis=1)
    
    # Découpage train/test
    train_df, test_df = train_test_split(
        df_complet,
        test_size=p['test_size'],
        random_state=p['random_state']
    )
    
    os.makedirs('data/prepare', exist_ok=True)
    train_df.to_csv('data/prepare/train.csv', index=False)
    test_df.to_csv('data/prepare/test.csv', index=False)
    
    print(f"preparation : {len(train_df)} lignes train / {len(test_df)} lignes test")
    print(f"data/prepare/train.csv et data/prepare/test.csv écrits avec succès ({X.shape[1]} variables + cible).")

if __name__ == '__main__':
    etape_preparation()
