# Module MLOps — Déploiement d'Applications Intelligentes

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![MLflow](https://img.shields.io/badge/MLflow-Tracking%20%26%20Registry-0194E2?logo=mlflow&logoColor=white)](https://mlflow.org/)
[![DVC](https://img.shields.io/badge/DVC-Data%20Versioning-945DD6?logo=dvc&logoColor=white)](https://dvc.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-REST%20API-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Containerization-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)

Ce repository public regroupe la **présentation PowerPoint** du module **MLOps** ainsi que les **codes sources organisés et épurés** de l'ensemble des travaux pratiques (TP) réalisés durant le module, sans fichiers volumineux, modèles entraînés, jeux de données lourds ni secrets.

**Auteur :** Haythame Benladoul — Filière Ingénierie Intelligence Artificielle & Big Data (AISD) · 2026–2027

---

## 📂 Organisation du repository

```text
mlops-tp-haythame-benladoul/
│
├── presentation/
│   └── Presentation_Module_MLOps.pptx       # Présentation complète du module (11 diapositives 16:9)
│
├── tp01_a_tp08_fraude/                      # Cas d'usage : Détection de fraude bancaire (TP 1 à TP 8)
│   ├── donnees.py                           # Générateur du jeu de transactions synthétiques
│   ├── params.yaml                          # Hyperparamètres et seuils de validation
│   ├── pipeline.py                          # Pipeline MLflow avec runs imbriqués & seuil F1 bloquant
│   ├── MLproject                            # Exécution standardisée mlflow run
│   ├── dvc.yaml / dvc.lock                  # Pipeline reproductible DVC (DAG)
│   ├── flow_mlops.py                        # Orchestration Prefect (retries, validation, notification)
│   ├── run_tp1.ps1 / run_tp1.sh             # Scripts de grille d'hyperparamètres (TP 1)
│   ├── test_rollback.py                     # Validation des alias & rollback MLflow (TP 3)
│   ├── MODEL_CARD.md                        # Fiche modèle (usage, limites, équité Fairlearn)
│   ├── SYNTHESE_TP1_A_TP4.md                # Synthèse technique des TP 1 à 4
│   ├── src/                                 # Scripts modulaires (prep, train, eval, AutoML, XAI, équité)
│   ├── nodered/                             # Flux Node-RED exportés (TP 7)
│   └── reports/                             # Rapports synthèses (.md), métriques (.json) et figures clés (.png)
│
├── tp_synthese_medicaments/                 # Projet intégrateur : Référentiel Médicaments CNOPS
│   ├── params.yaml / pipeline.py / MLproject
│   ├── requirements.txt
│   ├── src/                                 # Exploration, feature engineering DCI, benchmark 6 modèles, API FastAPI
│   ├── scripts/                             # Générateur de synthèse PDF
│   ├── reports/                             # Matrice de confusion et métriques JSON
│   ├── COMPTE_RENDU_TP_SYNTHESE.md          # Compte rendu détaillé
│   ├── COMPTE_RENDU_TP_SYNTHESE.pdf         # Compte rendu PDF
│   └── RESUME_ET_QUESTIONS_REFLEXION_TP_SYNTHESE.pdf
│
├── tp10_api_rest_securisee/                 # TP 10 : Déploiement & sécurité d'une API REST FastAPI
│   ├── api/                                 # main.py, main_lent.py, main_securisee.py, brouillon.py
│   ├── attaques/                            # Scripts de démonstration sécurité (clé, injection, débit, erreurs)
│   ├── tests/                               # Tests fonctionnels (test_api.py) et de charge (charge.py)
│   ├── Dockerfile / Dockerfile.mauvais      # Comparaison image root vs utilisateur non privilégié
│   ├── requirements.txt
│   ├── bilan-tp10.md                        # Résultats mesurés localement (Windows, Python 3.11.9)
│   └── compte-rendu.md                      # Réponses détaillées aux questions du TP 10
│
├── tp11_docker_clients/                     # TP 11 : Packaging Docker & bases clientes mobiles
│   ├── fraude-api/                          # Dockerfile, requirements.txt et API FastAPI
│   └── tp11-projet/                         # Code source Flutter (app_fraude/) et React Native Expo (app_mobile/)
│
├── projet_personnel/                        # Espace facultatif pour déposer un projet personnel
│   └── README.md
│
├── .gitignore                               # Exclusions (données lourdes, modèles, venv, secrets, caches)
└── README.md
```

---

## 🧭 Résumé des travaux pratiques

| Module / TP | Thème principal | Outils clés | Résultat notable |
| :--- | :--- | :--- | :--- |
| **TP 1** | Suivi d'expériences | MLflow Tracking, `autolog` | Grille d'hyperparamètres automatisée |
| **TP 2** | Pipeline reproductible | `params.yaml`, `MLproject`, runs imbriqués | Validation bloquante (`seuil_f1 = 0.82`) |
| **TP 3** | Registre & gouvernance | Model Registry, signatures, alias | Rollback instantané, `8.15 Mo` / `27.6 ms` |
| **TP 4** | Versioning des données | Git + DVC (`dvc.yaml`, `dvc.lock`) | Rollback combiné code + données |
| **TP 5 & TP 6** | AutoML & Low-Code | H2O AutoML, FLAML, LightGBM | RF `0.8669` vs H2O `0.8623` (`289 ms`) vs FLAML `0.8359` (`9.6 ms`, `44 Ko`) |
| **TP 7** | Orchestration & automatisation | Prefect, Node-RED, CI/CD | Retries I/O, validation stricte, alertes |
| **TP 8** | Explicabilité & équité | TreeSHAP, LIME, PDP/ICE, EBM, Fairlearn | Audit FPR (`1.08 %` vs `2.13 %`), `MODEL_CARD.md` |
| **TP Synthèse** | Projet « Médicaments » CNOPS | Scikit-learn, MLflow, FastAPI | `HistGradientBoosting` : **F1 = 0.8285** (seuil `0.75`) |
| **TP 10** | API REST & sécurité | FastAPI, Pydantic, Uvicorn, Docker | 5/5 tests, ×3.7 plus rapide (modèle préchargé), `401/422/429` |
| **TP 11** | Conteneurisation & clients | Docker, Flutter, React Native (Expo) | Dockerfile minimal + squelettes clients mobiles |

---

## 🚫 Éléments volontairement exclus (`.gitignore`)

Conformément aux consignes du module, aucun fichier volumineux, généré ou sensible n'est inclus dans ce dépôt public :
- Environnements virtuels et dépendances : `.venv/`, `node_modules/`, `.dart_tool/`, `.gradle/`, `build/`, `.expo/`
- Jeux de données bruts ou générés : `*.csv`, `*.xlsx`, `data/prepare/`
- Modèles entraînés et artefacts binaires : `*.pkl`, `*.joblib`, `*.tar`, `mlflow.db`, `mlartifacts/`
- Secrets et certificats locaux : `.env`, `certs/`, `*.pem`, `*.key`
- Journaux et fichiers temporaires : `*.log`, `__pycache__/`, `*.pyc`, `*.zip`

---

## 🚀 Démarrage rapide

### 1. Environnement Python
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Rejouer le cas Détection de fraude (TP 1 à TP 8)
```powershell
cd tp01_a_tp08_fraude
python donnees.py           # Régénère localement data/transactions.csv
dvc repro                   # Rejoue le pipeline complet
python flow_mlops.py        # Lance l'orchestration Prefect
```

### 3. Lancer les tests de l'API REST sécurisée (TP 10)
```powershell
cd tp10_api_rest_securisee
pip install -r requirements.txt
# Placer un modèle entraîné compatible dans models/model.pkl avant exécution
pytest tests/test_api.py
```

### 4. Consulter la présentation
Ouvrez [`presentation/Presentation_Module_MLOps.pptx`](presentation/Presentation_Module_MLOps.pptx) dans PowerPoint ou LibreOffice Impress.

---

## 💡 Projet personnel (facultatif)

Le dossier [`projet_personnel/`](projet_personnel/README.md) est prévu pour accueillir le code source d'un projet personnel si l'étudiant souhaite le partager.
