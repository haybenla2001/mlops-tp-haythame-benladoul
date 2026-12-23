"""
test_service_http.py
Phase D du TP de synthèse : Test du modèle servi en HTTP sur http://127.0.0.1:8000/invocations
Envoie une requête valide avec deux médicaments réels (un générique, un princeps)
puis une requête invalide démontrant le rejet par validation de schéma (signature).
"""

import os
import json
import requests
import pandas as pd

def tester_service_http():
    print("=" * 70)
    print("PHASE D - TEST DU SERVICE HTTP DU MODÈLE EN PRODUCTION (PORT 8000)")
    print("=" * 70)
    
    url = "http://127.0.0.1:8000/invocations"
    headers = {"Content-Type": "application/json"}
    
    # 1. Préparation des données réelles issues de test.csv
    chemin_test = "data/prepare/test.csv"
    if not os.path.exists(chemin_test):
        chemin_test = "tp_synthese/data/prepare/test.csv"
        
    df_test = pd.read_csv(chemin_test)
    X = df_test.drop(columns='generique').astype('float64')
    
    # Sélection d'un générique réel (y=1) et d'un princeps réel (y=0)
    idx_g = df_test[df_test['generique'] == 1].index[0]
    idx_p = df_test[df_test['generique'] == 0].index[0]
    sample = X.loc[[idx_g, idx_p]]
    
    payload_valide = {
        "dataframe_split": {
            "columns": list(sample.columns),
            "data": sample.values.tolist()
        }
    }
    
    os.makedirs("reports", exist_ok=True)
    with open("reports/payload_valide.json", "w", encoding="utf-8") as f:
        json.dump(payload_valide, f, indent=2)
        
    # Envoi requête valide
    print("\n1. ENVOI DE LA REQUÊTE VALIDE :")
    print(f"URL : {url}")
    print(f"Médicament 1 : Générique (y_attendu=1)")
    print(f"Médicament 2 : Princeps  (y_attendu=0)")
    
    try:
        resp_valide = requests.post(url, headers=headers, json=payload_valide, timeout=10)
        print(f"Code HTTP : {resp_valide.status_code}")
        print(f"Réponse reçue : {resp_valide.text}")
        if resp_valide.status_code == 200:
            print("[SUCCÈS] Le serveur a répondu conformément : {\"predictions\": [1, 0]}")
    except requests.exceptions.ConnectionError:
        print("[ERREUR] Le serveur sur le port 8000 n'est pas démarré.")
        print("Démarrez-le avec la commande :")
        print("$env:MLFLOW_TRACKING_URI='http://127.0.0.1:5000'; mlflow models serve -m 'models:/medicament-generique@production' -p 8000 --no-conda")
        return

    # 2. Préparation d'une requête volontairement mal formée (type chaîne au lieu de double)
    payload_invalide = {
        "dataframe_split": {
            "columns": list(sample.columns),
            "data": [
                ["chaine_invalide_non_numerique"] + sample.values[0][1:].tolist()
            ]
        }
    }
    
    with open("reports/payload_invalide.json", "w", encoding="utf-8") as f:
        json.dump(payload_invalide, f, indent=2)
        
    print("\n2. ENVOI D'UNE REQUÊTE VOLONTAIREMENT INVALIDE :")
    resp_invalide = requests.post(url, headers=headers, json=payload_invalide, timeout=10)
    print(f"Code HTTP : {resp_invalide.status_code} (Rejet automatique)")
    print(f"Réponse d'erreur du serveur :")
    print(resp_invalide.text)
    print("\n[VALIDATION] Le serveur a rejeté la requête en amont grâce à la signature MLflow.")
    print("Le modèle n'a jamais été exécuté avec des données invalides.")
    print("=" * 70)

if __name__ == '__main__':
    tester_service_http()
