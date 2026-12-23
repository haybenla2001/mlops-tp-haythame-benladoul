# Module MLOps

Repository public contenant la présentation PowerPoint et les codes sources des travaux pratiques réalisés durant le module **MLOps**.

**Auteur :** Haythame Benladoul (2026–2027)

## Contenu

- `presentation/` : présentation PowerPoint du module (`Presentation_Module_MLOps.pptx`).
- `tp01_a_tp08_fraude/` : codes sources des TP 1 à 8 (détection de fraude : MLflow, DVC, AutoML, Prefect, XAI, `MODEL_CARD.md`).
- `tp_synthese_medicaments/` : code source et comptes rendus du projet TP Synthèse (médicaments CNOPS).
- `tp10_api_rest_securisee/` : code source de l'API REST FastAPI sécurisée, tests et bilan (TP 10).
- `tp11_docker_clients/` : Dockerfile `fraude-api` et code source des applications clientes mobiles (TP 11).
- `projet_personnel/` : dossier facultatif pour ajouter un projet personnel.

## Exclusions

Les fichiers volumineux, générés ou sensibles (`.venv/`, `node_modules/`, datasets `.csv`/`.xlsx`, modèles `.pkl`, images `.tar`, bases `mlflow.db`, secrets `.env`) sont exclus via `.gitignore`.
