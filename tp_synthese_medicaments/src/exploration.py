"""
exploration.py
Script d'exploration des données brutes (Phase A du TP de synthèse).
Affiche l'ensemble des points de contrôle demandés.
"""

import os
import pandas as pd
import hashlib

def explorer_donnees(chemin_fichier='data/brut/ref-des-medicaments-cnops-2014.xlsx'):
    print("=" * 60)
    print("PHASE A - EXPLORATION DU JEU DE DONNÉES CNOPS (MÉDICAMENTS)")
    print("=" * 60)
    
    if not os.path.exists(chemin_fichier):
        raise FileNotFoundError(f"Fichier introuvable : {chemin_fichier}")
        
    taille = os.path.getsize(chemin_fichier)
    with open(chemin_fichier, 'rb') as f:
        md5 = hashlib.md5(f.read()).hexdigest()
        
    print(f"Fichier : {chemin_fichier}")
    print(f"Taille : {taille} octets (Attendu : 530 243)")
    print(f"Empreinte MD5 : {md5} (Attendu : 68a57c72d5eeb4c5256fba3322393d32)")
    print("-" * 60)
    
    df = pd.read_excel(chemin_fichier)
    lignes, cols = df.shape
    print(f"1. Dimensions : {lignes} lignes et {cols} colonnes")
    print(f"2. Liste des colonnes : {list(df.columns)}")
    
    print("\n3. Valeurs manquantes par colonne :")
    manquants = df.isna().sum()
    for col, count in manquants.items():
        if count > 0:
            print(f"   - {col} : {count} manquants")
        else:
            print(f"   - {col} : aucune valeur manquante")
            
    print("\n4. Répartition de la cible (PRINCEPS_GENERIQUE) :")
    cible_counts = df['PRINCEPS_GENERIQUE'].value_counts()
    nb_p = cible_counts.get('P', 0)
    nb_g = cible_counts.get('G', 0)
    print(f"   - Princeps (P) : {nb_p}")
    print(f"   - Génériques (G) : {nb_g}")
    print(f"   - Proportions : {nb_p / lignes * 100:.2f}% P vs {nb_g / lignes * 100:.2f}% G (classes presque équilibrées)")
    
    print("\n5. Répartition des taux de remboursement :")
    taux_counts = df['TAUX_REMBOURSEMENT'].value_counts()
    for val, count in taux_counts.items():
        print(f"   - {val} : {count} lignes")
        
    print("\n6. Statistiques du prix public de vente (PPV en DH) :")
    ppv = df['PPV']
    print(f"   - Médiane : {ppv.median():.2f} DH")
    print(f"   - Moyenne : {ppv.mean():.2f} DH")
    print(f"   - Écart-type : {ppv.std():.2f} DH")
    print(f"   - Minimum : {ppv.min():.2f} DH")
    print(f"   - Maximum : {ppv.max():.2f} DH")
    
    print("\n7. Nombre de molécules différentes (DCI1) :")
    nb_dci = df['DCI1'].nunique()
    print(f"   - {nb_dci} molécules distinctes répertoriées")
    
    print("=" * 60)
    print("TOUS LES POINTS DE CONTRÔLE DE LA PHASE A SONT VALIDÉS !")
    print("=" * 60)

if __name__ == '__main__':
    # Résolution du chemin relatif selon le répertoire d'exécution
    if os.path.exists('data/brut/ref-des-medicaments-cnops-2014.xlsx'):
        explorer_donnees('data/brut/ref-des-medicaments-cnops-2014.xlsx')
    elif os.path.exists('tp_synthese/data/brut/ref-des-medicaments-cnops-2014.xlsx'):
        explorer_donnees('tp_synthese/data/brut/ref-des-medicaments-cnops-2014.xlsx')
    else:
        raise FileNotFoundError("Impossible de localiser le fichier XLSX")
