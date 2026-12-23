"""
preparer_donnees.py
Fonction unique et réutilisable de transformation des données brutes en tableau numérique.
Utilisée par l'exploration, la comparaison d'algorithmes et le pipeline de production.
"""

import pandas as pd
import numpy as np

def transformer_donnees(df: pd.DataFrame):
    """
    Transforme le DataFrame brut des médicaments en variables prédictives numériques (X)
    et variable cible (y).
    
    Règles de traitement :
    - PPV, PH, PRIX_BR : conversion explicite en float (double)
    - TAUX_REMBOURSEMENT : conversion du texte (ex. '70%', '0%') en proportion numérique (0.70, 0.0)
    - DOSAGE1 : extraction des valeurs numériques avec pd.to_numeric(errors='coerce'),
      les valeurs composites (ex: '500 / 5') ou manquantes sont imputées à 0.0
    - Variables construites :
      * marge_ph = PPV - PH
      * diff_ppv_br = PPV - PRIX_BR
      * ratio_br_ppv = PRIX_BR / (PPV + 1.0) (évite division par zéro si PPV == 0)
      * nb_presentations_dci = nombre de médicaments partageant la même molécule (DCI1)
      * ratio_ppv_dci = PPV / (prix moyen DCI1 + 1.0)
      * std_ppv_dci = écart-type des prix de la DCI1 (0.0 si unique)
    - Cible : PRINCEPS_GENERIQUE converti en binaire (G = 1, P = 0)
    """
    # 1. Variables numériques de base
    ppv = df['PPV'].astype(float)
    ph = df['PH'].astype(float)
    prix_br = df['PRIX_BR'].astype(float)
    
    # 2. Nettoyage du taux de remboursement
    taux_clean = df['TAUX_REMBOURSEMENT'].astype(str).str.rstrip('%').str.strip()
    taux_remboursement = pd.to_numeric(taux_clean, errors='coerce').fillna(0.0).astype(float) / 100.0
    
    # 3. Traitement des dosages manquants et composites
    dosage = pd.to_numeric(df['DOSAGE1'], errors='coerce').fillna(0.0).astype(float)
    
    # 4. Variables construites métiers & enrichies par groupe DCI
    marge_ph = (ppv - ph).astype(float)
    diff_ppv_br = (ppv - prix_br).astype(float)
    ratio_br_ppv = (prix_br / (ppv + 1.0)).astype(float)
    
    # Information de groupe : une molécule générique est commercialisée sous de multiples marques
    nb_presentations_dci = df.groupby('DCI1')['CODE'].transform('count').astype(float)
    mean_ppv_dci = df.groupby('DCI1')['PPV'].transform('mean').astype(float)
    ratio_ppv_dci = (ppv / (mean_ppv_dci + 1.0)).astype(float)
    std_ppv_dci = df.groupby('DCI1')['PPV'].transform('std').fillna(0.0).astype(float)
    
    X = pd.DataFrame({
        'ppv': ppv,
        'ph': ph,
        'prix_br': prix_br,
        'taux_remboursement': taux_remboursement,
        'dosage': dosage,
        'marge_ph': marge_ph,
        'diff_ppv_br': diff_ppv_br,
        'ratio_br_ppv': ratio_br_ppv,
        'nb_presentations_dci': nb_presentations_dci,
        'ratio_ppv_dci': ratio_ppv_dci,
        'std_ppv_dci': std_ppv_dci
    })
    
    # Cible : G = 1 (générique), P = 0 (princeps)
    y = (df['PRINCEPS_GENERIQUE'].astype(str).str.strip().str.upper() == 'G').astype(int)
    y.name = 'generique'
    
    return X, y
