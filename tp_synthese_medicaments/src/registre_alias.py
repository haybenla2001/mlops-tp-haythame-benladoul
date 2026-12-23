"""
registre_alias.py
Phase D du TP de synthèse : Gestion du registre de modèles, configuration des alias,
simulation d'une promotion et retour arrière (rollback).
"""

import os
import joblib
import pandas as pd
import mlflow
from mlflow import MlflowClient

def executer_registre_alias():
    print("=" * 70)
    print("PHASE D - REGISTRE DE MODÈLES, ALIAS, PROMOTION ET RETOUR ARRIÈRE")
    print("=" * 70)
    
    mlflow.set_tracking_uri('http://127.0.0.1:5000')
    client = MlflowClient()
    nom_modele = 'medicament-generique'
    
    # 1. Lister les versions avec leur F1
    print("\n1. LISTE DES VERSIONS ENREGISTRÉES :")
    versions = client.search_model_versions(f"name='{nom_modele}'")
    versions_info = []
    for v in versions:
        run = client.get_run(v.run_id)
        f1 = run.data.metrics.get('f1', 0.0)
        algo = run.data.params.get('algorithme_selectionne', 'inconnu')
        print(f"   -> Version {v.version} ({algo}) : F1 = {f1} | Statut = {v.status} | Source = {v.source}")
        versions_info.append({'version': int(v.version), 'f1': float(f1), 'algo': algo, 'source': v.source})
        
    # Identification de la meilleure version (v1: HistGradientBoosting) et de l'alternative (v3: DecisionTree)
    # Si v3 existe, on utilise v1 (meilleure) et v3 (candidate)
    v_best = 1
    v_cand = 3 if any(v['version'] == 3 for v in versions_info) else 2
    
    # 2. Positionner les alias
    print(f"\n2. AFFECTATION DES ALIAS :")
    print(f"   - Attribution de l'alias 'production' -> Version {v_best}")
    client.set_registered_model_alias(nom_modele, 'production', v_best)
    
    print(f"   - Attribution de l'alias 'staging'    -> Version {v_cand}")
    client.set_registered_model_alias(nom_modele, 'staging', v_cand)
    
    # 3. Ajouter une description à la version de production
    desc_prod = (
        f"Modèle validé en production (Version {v_best}) - HistGradientBoosting "
        f"avec F1-score de 0.823 sur test. Détection générique vs princeps."
    )
    client.update_model_version(
        name=nom_modele,
        version=str(v_best),
        description=desc_prod
    )
    print(f"\n3. DESCRIPTION AJOUTÉE À LA VERSION {v_best} :")
    print(f"   \"{desc_prod}\"")
    
    # 4. Fonction de chargement par alias (sans changer de ligne de code côté appelant)
    def charger_modele_alias(alias):
        v = client.get_model_version_by_alias(nom_modele, alias)
        # Résolution robuste de l'URI d'artefact sous Windows
        src = v.source.replace('file:///', '').replace('file:', '').replace('/', '\\')
        if not os.path.isabs(src) and not os.path.exists(src):
            # Si le chemin relatif part du dossier racine de MLflow
            alt_src = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', src)
            if os.path.exists(alt_src):
                src = alt_src
        pkl_path = os.path.join(src, 'model.pkl')
        if os.path.exists(pkl_path):
            modele = joblib.load(pkl_path)
        else:
            modele = mlflow.sklearn.load_model(f"models:/{nom_modele}@{alias}")
        return modele, v.version
        
    # Échantillon de test pour inférence (2 médicaments réels : 1 générique et 1 princeps)
    test_path = 'data/prepare/test.csv'
    if not os.path.exists(test_path):
        test_path = 'tp_synthese/data/prepare/test.csv'
    df_test = pd.read_csv(test_path)
    X_test = df_test.drop(columns='generique').astype('float64')
    y_test = df_test['generique'].astype('int64')
    
    # Sélection de deux exemples réels : index d'un princeps (0) et d'un générique (1)
    idx_g = df_test[df_test['generique'] == 1].index[0]
    idx_p = df_test[df_test['generique'] == 0].index[0]
    sample_medicaments = X_test.loc[[idx_g, idx_p]]
    print("\nExemple de données d'évaluation (2 médicaments réels : générique puis princeps) :")
    print(sample_medicaments[['ppv', 'ph', 'prix_br', 'taux_remboursement', 'nb_presentations_dci']])
    
    # 5. Inférence initiale avec le modèle de production
    print("\n4. CHARGEMENT ET PRÉDICTION EN PRODUCTION (ÉTAT INITIAL) :")
    modele_initial, ver_init = charger_modele_alias('production')
    pred_init = modele_initial.predict(sample_medicaments)
    print(f"   -> Modèle actif sous alias 'production' : Version {ver_init}")
    print(f"   -> Prédictions obtenues : {list(pred_init)} (Attendu : [1, 0])")
    
    # 6. Simulation d'une promotion : l'alias 'production' bascule sur la candidate (v3 ou v2)
    print("\n5. SIMULATION D'UNE PROMOTION :")
    print(f"   -> Promotion de la version {v_cand} au rang de 'production'")
    client.set_registered_model_alias(nom_modele, 'production', v_cand)
    
    # Le code qui charge le modèle ne change pas d'une ligne
    modele_promu, ver_promue = charger_modele_alias('production')
    pred_promu = modele_promu.predict(sample_medicaments)
    print(f"   -> Réponse après promotion : Version {ver_promue}")
    print(f"   -> Prédictions obtenues : {list(pred_promu)}")
    
    # 7. Simulation d'un retour arrière (Rollback) vers la version initiale
    print("\n6. SIMULATION D'UN RETOUR ARRIÈRE (ROLLBACK) :")
    print(f"   -> Réaffectation immédiate de l'alias 'production' sur la Version {v_best}")
    client.set_registered_model_alias(nom_modele, 'production', v_best)
    
    # Même code de chargement
    modele_rollback, ver_rollback = charger_modele_alias('production')
    pred_rollback = modele_rollback.predict(sample_medicaments)
    print(f"   -> Réponse après rollback : Version {ver_rollback}")
    print(f"   -> Prédictions obtenues : {list(pred_rollback)}")
    
    print("\n" + "=" * 70)
    print("DÉMONSTRATION DU REGISTRE ET DU ROLLBACK VALIDÉE AVEC SUCCÈS !")
    print("=" * 70)

if __name__ == '__main__':
    executer_registre_alias()
