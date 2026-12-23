"""
pipeline.py
Orchestration du pipeline MLOps pour le projet Médicaments (Phase C).
Exécute un run parent dans 'medicaments-pipeline' avec 3 étapes enfants imbriquées :
  1. preparer : découpage des données
  2. entrainer : apprentissage du modèle configuré dans params.yaml
  3. evaluer : calcul des métriques et matrice de confusion
Applique la règle de validation stricte selon le seuil F1 défini dans params.yaml.
"""

import os
import sys
import json
import yaml
import joblib
import subprocess
import pandas as pd

import mlflow
import mlflow.sklearn
from mlflow.models.signature import infer_signature

def executer_pipeline():
    # 1. Chargement des paramètres
    with open('params.yaml', 'r', encoding='utf-8') as f:
        params = yaml.safe_load(f)
        
    if len(sys.argv) > 1 and sys.argv[1].strip() != '':
        algo_arg = sys.argv[1].strip()
        params['entrainement']['algorithme'] = algo_arg
        with open('params.yaml', 'w', encoding='utf-8') as f:
            yaml.safe_dump(params, f, default_flow_style=False)
            
    seuil_f1 = params['validation']['seuil_f1']
    algo_choisi = params['entrainement']['algorithme']
    
    # 2. Configuration MLflow
    mlflow.set_tracking_uri('http://127.0.0.1:5000')
    if mlflow.active_run() is None:
        mlflow.set_experiment('medicaments-pipeline')
        parent_run_ctx = mlflow.start_run(run_name=f"pipeline-{algo_choisi}")
    else:
        parent_run_ctx = mlflow.active_run()
    
    trusted_skops = [
        'sklearn.ensemble._hist_gradient_boosting.predictor.TreePredictor',
        'sklearn.tree._tree.Tree',
        'numpy.dtype'
    ]
    
    print("=" * 60)
    print(f"LANCEMENT DU PIPELINE - ALGORITHME : {algo_choisi.upper()} (SEUIL F1 >= {seuil_f1})")
    print("=" * 60)
    
    with parent_run_ctx as parent_run:
        etapes = ['preparer', 'entrainer', 'evaluer']
        
        # Exécution des trois étapes comme runs enfants imbriqués (nested)
        for etape in etapes:
            with mlflow.start_run(run_name=etape, nested=True):
                print(f"\n--- Exécution de l'étape : {etape} ---")
                res = subprocess.run([sys.executable, f'src/{etape}.py'], check=True)
                
        # Lecture des résultats produits par l'étape d'évaluation
        with open('reports/metrics.json', 'r', encoding='utf-8') as f:
            mets = json.load(f)
            
        # Journalisation des paramètres sur le run parent
        mlflow.log_param('algorithme_selectionne', algo_choisi)
        mlflow.log_param('seuil_f1_requis', seuil_f1)
        for k, v in params['preparation'].items():
            mlflow.log_param(f"prep_{k}", v)
        if algo_choisi in params['entrainement']:
            for k, v in params['entrainement'][algo_choisi].items():
                mlflow.log_param(f"train_{k}", v)
                
        # Journalisation des métriques et de l'artefact de confusion sur le run parent
        mlflow.log_metrics(mets)
        mlflow.log_artifact('reports/confusion.png')
        
        f1_obtenu = mets['f1']
        print("-" * 60)
        print(f"RÉSULTAT DE L'ÉVALUATION : F1 = {f1_obtenu:.4f} (Seuil requis : {seuil_f1})")
        print(f"Précision = {mets['precision']:.4f} | Rappel = {mets['recall']:.4f}")
        print("-" * 60)
        
        # Construction de la signature et exemple d'entrée avec types explicites
        test_df = pd.read_csv('data/prepare/test.csv')
        X_sample = test_df.drop(columns='generique').iloc[:5].astype('float64')
        y_sample = test_df['generique'].iloc[:5].astype('int64')
        signature = infer_signature(X_sample, y_sample)
        
        # RÈGLE DE VALIDATION AUTOMATIQUE
        if f1_obtenu >= seuil_f1:
            mlflow.set_tag('statut', 'accepte')
            mlflow.set_tag('validation', f"VALIDE_F1_{f1_obtenu}>={seuil_f1}")
            
            modele = joblib.load('models/model.pkl')
            
            # Enregistrement au registre officiel sous le nom imposé 'medicament-generique'
            model_info = mlflow.sklearn.log_model(
                sk_model=modele,
                name="model",
                registered_model_name="medicament-generique",
                signature=signature,
                input_example=X_sample.iloc[:2],
                skops_trusted_types=trusted_skops
            )
            print(f"[SUCCÈS] Modèle validé et enregistré au registre 'medicament-generique' !")
            print(f"URI du modèle : {model_info.model_uri}")
            print(f"Signature : {len(signature.inputs)} entrées (type double) -> sortie (type long)")
        else:
            # En cas d'échec de validation : tag refusé et arrêt avec code d'erreur != 0
            mlflow.set_tag('statut', 'refuse')
            mlflow.set_tag('motif_refus', f"F1 {f1_obtenu} < seuil {seuil_f1}")
            print(f"[REFUS] Modèle non conforme au seuil qualité requis (F1 {f1_obtenu} < {seuil_f1}).")
            print("Aucun modèle n'est versé au registre.")
            # Sortie avec code d'erreur non nul (sys.exit)
            sys.exit(f"ÉCHEC DU PIPELINE : F1 ({f1_obtenu}) inférieur au seuil minimal ({seuil_f1}).")

if __name__ == '__main__':
    executer_pipeline()
