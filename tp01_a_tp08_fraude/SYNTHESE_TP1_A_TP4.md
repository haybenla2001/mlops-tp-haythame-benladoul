# SYNTHÈSE COMPLÈTE DES TRAVAUX RÉALISÉS : TP 1, TP 2, TP 3 ET TP 4
**Projet Antérieur : Détection de Fraude sur Transactions Bancaires**
*Dépôt de référence : `tp-mlops` — Module MLOps*

---

## 1. Vue d'Ensemble des Quatre Premiers TP

Avant le TP de synthèse, les TP 1, 2, 3 et 4 ont permis de construire progressivement les briques fondamentales du cycle de vie MLOps sur un cas d'usage guidé : la détection des transactions bancaires frauduleuses.

```
+---------------------------------------------------------------------------------------------------------+
|                              ÉVOLUTION DE LA MATURITÉ MLOPS AU COURS DES TP 1 À 4                       |
+---------------------------------------------------------------------------------------------------------+
| TP 1 : EXPÉRIMENTATION   | TP 2 : INDUSTRIALISATION | TP 3 : EXPLOITATION         | TP 4 : VERSIONING DVC       |
| - Suivi MLflow           | - Pipeline modulaire     | - Model Registry            | - Initialisation DVC        |
| - Tracking paramètres    | - params.yaml externe    | - Signatures & Schéma       | - Tracking pointeurs .dvc   |
| - Métriques & F1         | - MLproject universel    | - Alias & Rollback          | - dvc.yaml & graphe DAG     |
| - Comparaison manuelle   | - Règle seuil bloquante  | - Mesures taille et latence | - Rollback combiné Git/DVC  |
+---------------------------------------------------------------------------------------------------------+
```

---

## 2. TP 1 — Découverte de MLflow et Suivi d'Expériences (Tracking)

### 2.1 Contexte et Données (`donnees.py`)
Dans le TP 1, le problème traité était la détection de transactions frauduleuses. 
Le script `donnees.py` a généré un jeu de données synthétique de **5 000 transactions bancaires** sauvegardé dans `data/transactions.csv`.

Les variables générées comprenaient :
- `montant` : Montant de la transaction en euros (loi log-normale).
- `anciennete` : Ancienneté du client en mois (0 à 120 mois).
- `freq_24h` : Fréquence des transactions au cours des dernières 24 heures (loi de Poisson).
- `nuit` : Variable binaire indiquant si la transaction a eu lieu la nuit (18 % des cas).
- `fraude` : Variable cible binaire (1 = transaction frauduleuse, 0 = transaction légitime).

### 2.2 Entraînement et Traçabilité (`src/train.py` & `run_tp1.ps1`)
- **Modèle utilisé :** `RandomForestClassifier` de scikit-learn.
- **Suivi MLflow :** Connexion au serveur local `http://127.0.0.1:5000` et enregistrement dans l'expérience `tp1-decouverte`.
- **Mécanisme :** Utilisation conjointe de `mlflow.sklearn.autolog()` et de la journalisation explicite de `f1_test`.
- **Automatisation :** Le script PowerShell `run_tp1.ps1` a lancé automatiquement une grille de 5 entraînements avec variations d'hyperparamètres :
  - Run 1 : `n_estimators=100`, `max_depth=4`
  - Run 2 : `n_estimators=200`, `max_depth=8`
  - Run 3 : `n_estimators=300`, `max_depth=12`
  - Run 4 : `n_estimators=500`, `max_depth=16`
  - Run 5 : `n_estimators=600`, `max_depth=24`
- **Résultat :** Visualisation dans l'interface MLflow de la courbe d'apprentissage et corrélation entre la profondeur des arbres et le score F1.

---

## 3. TP 2 — Pipeline Reproductible et Règle de Validation Automatique

### 3.1 Découplage Modulaire du Code (`src/`)
Pour éliminer le script unique monolithique, le processus a été découpé en trois scripts autonomes avec entrées/sorties strictes :
1. `src/preparer.py` : Lit `data/transactions.csv`, découpe en train (75 %) et test (25 %) selon `params.yaml`, et sauvegarde `data/prepare/train.csv` et `data/prepare/test.csv`.
2. `src/entrainer.py` : Charge `train.csv`, lit `n_estimators` et `max_depth` dans `params.yaml`, entraîne le `RandomForestClassifier`, et sauvegarde le modèle binaire dans `models/model.pkl`.
3. `src/evaluer.py` : Charge `test.csv` et `models/model.pkl`, calcule `f1`, `precision`, `recall` dans `reports/metrics.json`, et génère l'image de la matrice de confusion `reports/confusion.png`.

### 3.2 Configuration Externe (`params.yaml`)
Tous les réglages ont été extraits hors du code dans `params.yaml` :
```yaml
preparation:
  test_size: 0.25
  random_state: 42
entrainement:
  n_estimators: 600
  max_depth: 20
validation:
  seuil_f1: 0.82
```

### 3.3 Orchestration DVC et MLflow Pipeline (`pipeline.py`)
- **Orchestration MLflow (`pipeline.py`) :** Exécution d'un **run parent** dans l'expérience `tp2-pipeline` qui encapsule les trois étapes sous forme de **runs enfants imbriqués (`nested=True`)**.
- **Règle de validation bloquante :**
  - Si le score F1 calculé est supérieur ou égal au seuil configuré (`0.82`), le modèle est journalisé et versé automatiquement au registre de modèles sous le nom `fraude-tp2`.
  - Si le F1 est inférieur au seuil, le run reçoit le tag `statut: refuse` et le script s'arrête par une exception bloquante `SystemExit`, empêchant le déploiement.
- **Standardisation `MLproject` :** Définition du fichier `MLproject` permettant de relancer l'ensemble du pipeline via la commande universelle `mlflow run . --env-manager=local`.

---

## 4. TP 3 — Registre de Modèles, Signatures, Rollback et Mesures Système

### 4.1 Entraînement Enrichi et Gouvernance (`src/train_complet.py`)
Dans le TP 3, le modèle a été enrichi pour répondre aux normes de gouvernance en entreprise :
- Enregistrement dans l'expérience `tp3-registre`.
- Métriques complètes : `f1`, `precision`, `recall`, `roc_auc`.
- Artefacts enregistrés : Matrice de confusion (`reports/confusion.png`) et importances relatives des variables calculées par le Random Forest (`reports/importances.json`).
- **Signature du modèle :** Générée automatiquement via `input_example=Xte[:3]`, garantissant le typage strict des colonnes à l'inférence.
- **Tags de traçabilité :** Auteur (`Haythame`), identifiant court du commit Git (`git rev-parse --short HEAD`), et version du jeu de données.

### 4.2 Métriques Système : Taille et Latence d'Inférence (`src/mesurer.py`)
Le script `src/mesurer.py` a mesuré l'impact infrastructure du modèle en production :
- **Taille du modèle sur disque :** ~16,86 Mo (dû au grand nombre d'arbres complexes).
- **Latence d'inférence :** Calcul de la latence médiane en millisecondes sur 20 itérations de prédictions sur le jeu de test.
- Résultat consigné dans `reports/mesures.json`.

### 4.3 Registre de Modèles, Alias et Retour Arrière (`test_rollback.py`)
Le registre MLflow a été utilisé pour gérer les cycles de vie des modèles sans modification du code applicatif :
- Utilisation de `MlflowClient()`.
- Modèle enregistré : `fraude`.
- Gestion des versions : Version 1 et Version 2.
- **Affectation de l'alias `@production` :** Promotion de la Version 2 en production.
- **Test de prédiction :** Chargement dynamique via l'alias `production` et inférence sur une nouvelle transaction bancaire (`montant: 8500, anciennete: 3, freq_24h: 9, nuit: 1`).
- **Retour arrière (Rollback) :** Réaffectation immédiate de l'alias `@production` vers la Version 1 en cas de problème sur la Version 2.
- **Constat clé :** L'application cliente continue d'appeler l'alias `production` de manière transparente sans aucune modification de code.

---

## 5. TP 4 — Versioning des Données et Pipelines Reproductibles avec DVC

### 5.1 Pourquoi DVC en complément de Git ?
Git est optimisé pour les fichiers texte (code source), mais inadapté pour les données volumineuses ou binaires :
- Committer de gros jeux de données fait exploser la taille du dossier `.git` sans possibilité de la réduire par un simple `git rm`.
- DVC (*Data Version Control*) isole le stockage des fichiers volumineux dans son cache (`.dvc/cache`), tout en laissant dans Git de simples fichiers pointeurs légers (`.dvc`) contenant le hash md5 et la taille du fichier.

### 5.2 Traçabilité des Données (`data/transactions.csv.dvc`)
- **Initialisation :** `dvc init` a configuré `.dvc/` et mis à jour `.gitignore` pour ignorer les données brutes dans Git.
- **Ajout des données :** `dvc add data/transactions.csv` a généré le pointeur `data/transactions.csv.dvc`.
- **Évolution de version (v1 -> v2) :** Modification du générateur `donnees.py`, régénération de transactions avec de nouveaux profils de fraude, nouvel ajout sous DVC et commit Git `data: jeu de donnees v2`.
- **Garantie de reproductibilité :** Chaque commit Git pointe vers un hash md5 précis de données sous DVC.

### 5.3 Définition du Pipeline DVC (`dvc.yaml` & `dvc.lock`)
Le fichier `dvc.yaml` définit formellement les 3 étapes modulaires du TP2 sous forme de graphe acyclique dirigé (DAG) :
```yaml
stages:
  preparer:
    cmd: python src/preparer.py
    deps: [src/preparer.py, data/transactions.csv]
    params: [preparation.test_size]
    outs: [data/prepare]
  entrainer:
    cmd: python src/entrainer.py
    deps: [src/entrainer.py, data/prepare]
    params: [entrainement.n_estimators, entrainement.max_depth]
    outs: [models/model.pkl]
  evaluer:
    cmd: python src/evaluer.py
    deps: [src/evaluer.py, models/model.pkl, data/prepare]
    metrics:
      - reports/metrics.json:
          cache: false
```
- **Exécution intelligente (`dvc repro`) :** DVC compare les empreintes numériques (deps, params). Si aucune dépendance n'a changé, l'étape est ignorée (*skipped*), épargnant des heures de calcul en environnement réel.
- **Visualisation du graphe (`dvc dag`) :** Affichage de la chaîne de dépendances de `transactions.csv` jusqu'à `metrics.json`.

### 5.4 Retour Arrière Complet (Code + Données)
La combinaison Git + DVC permet de voyager dans le temps sans divergence :
```bash
# Restaurer le code et le pointeur de données vers le commit v1
git checkout ee6d3d4b^
# Restaurer le fichier de données réel correspondant au pointeur
dvc checkout
```

---

## 6. Synthèse Comparée : TP 1-4 vs TP de Synthèse

| Dimension | TP 1, 2, 3 et 4 (Fraude bancaire) | TP de Synthèse (Médicaments CNOPS) |
| :--- | :--- | :--- |
| **Dossier de travail** | Racine `tp-mlops` | Sous-dossier dédié `tp_synthese/` |
| **Source des données** | Données synthétiques générées (`donnees.py`) | Données réelles ouvertes (`data.gov.ma`) |
| **Volumétrie & Complexité** | 5 000 transactions, 4 variables numériques propres | 5 917 médicaments, 12 colonnes avec texte et dosages |
| **Algorithmes autorisés** | RandomForestClassifier imposé | **RandomForest et LightGBM INTERDITS** ; comparaison de 4 familles |
| **Feature Engineering** | Variables directes | Construction de variables métier (DCI, ratio, dosage) |
| **Seuil de validation** | F1 $\ge 0.82$ dans `params.yaml` | F1 $\ge 0.75$ dans `params.yaml` |
| **Versioning & Reproductibilité** | DVC (`dvc.yaml`, `dvc.lock`, `.dvc`) | Pipeline modulaire MLflow & MLproject isolé |
| **Registre & Déploiement** | Registre local `fraude` et script rollback | Registre `medicament-generique`, alias, et **API HTTP port 8000** |
| **Sécurité des formats** | Format pickle classique | Résolution types `skops` (MLflow 3.16+) et signatures strictes |
