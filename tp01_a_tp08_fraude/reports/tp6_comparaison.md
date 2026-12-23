# TP 6 — Rapport de Comparaison et Synthèse AutoML

## 1. Tableau Comparatif Multi-Axes

| Critère | Manuel (TP 3) | H2O AutoML | FLAML |
| :--- | :--- | :--- | :--- |
| **F1 sur le jeu test** | **0.8669** | 0.8623 | 0.8359 |
| **Modèle retenu** | Forêt aléatoire (300 arbres) | Stacked Ensemble (`StackedEnsemble_AllModels`) | LightGBM (`lgbm`) |
| **Latence médiane** | ~6.5 ms | **289.3 ms** | **9.6 ms** |
| **Latence p95** | ~10.0 ms | **379.0 ms** | **10.5 ms** |
| **Taille du modèle** | 16.8 Mo (`model.pkl`) | ~5.1 Mo (dossier MLflow) | **44 Ko** (`model_flaml.pkl`) |
| **Dépendances en prod** | Python (`scikit-learn`) | Python + JVM Java 17 + Serveur H2O actif | Python (`lightgbm`, `joblib`) |
| **Explicabilité** | Moyenne (importances Gini / SHAP sur arbres) | **Très faible** (méta-modèle combinant 10 modèles hétérogènes) | **Bonne** (feature importance native LightGBM) |

---

## 2. Sorties d'Exécution et Tests Réels

### 2.1 Modèle H2O (`http://127.0.0.1:8100/invocations`)
```json
reponse : 200 {'predictions': [{'predict': 1, 'p0': 9.54e-07, 'p1': 0.999999}]}
mediane 289.3 ms
p95     379.0 ms
```

### 2.2 Modèle FLAML (`http://127.0.0.1:8101/invocations`)
```json
reponse : 200 {'predictions': [1]}
mediane 9.6 ms
p95     10.5 ms
```

### 2.3 Étape 7 — Panne Contrôlée (Crash et redémarrage d'H2O)
Appel sur le port `8100` après redémarrage du serveur Java H2O :
```json
reponse : 400 {'error_code': 'BAD_REQUEST', 'message': 'Encountered an unexpected error while evaluating the model. ... H2OKeyNotFoundArgumentException: Error: Object StackedEnsemble_AllModels_1_AutoML_1_20261028_175147 not found in function: predict for argument: model'}
```
Appel simultané sur le port `8101` (FLAML) :
```json
reponse : 200 {'predictions': [1]}
mediane 9.6 ms
```
*Constat :* Le service FLAML ne subit aucune interruption car son artefact est stocké localement en mémoire Python (`.pkl`), tandis que le service MLflow H2O n'a qu'un pointeur mémoire vers un objet de la JVM H2O qui a disparu lors du crash.

---

## 3. Réponses aux Questions du Compte-Rendu

### Question 1 : Le modèle retenu par H2O est un Stacked Ensemble. Qu'est-ce que c'est, et qu'est-ce que cela change pour expliquer une décision à un client dont la carte a été bloquée ?
- **Définition :** Un *Stacked Ensemble* (ou empilement) est une méthode d'apprentissage qui entraîne un méta-modèle (généralement un GLM / régression logistique régularisée) dont les variables d'entrée sont les prédictions générées par une dizaine de modèles de base hétérogènes (GBM, XGBoost, Random Forest, GLM).
- **Impact sur l'explicabilité :** Pour justifier un blocage de carte à un client, il faut pouvoir isoler les facteurs prépondérants (ex. montant inhabituel, localisation nocturne). Avec un Stacked Ensemble, c'est une "boîte noire au carré" : il est quasi impossible de tracer directement la cause sans recourir à des méthodes d'approximation lourdes (SHAP/LIME), rendant la conformité réglementaire (RGPD / droit à l'explication) très difficile.

### Question 2 : Pourquoi avoir fixé `max_models`, `seed` et exclu le Deep Learning ? Qu'aurait-on perdu avec `max_runtime_secs=60` ?
- **Reproductibilité MLOps :**
  - Le `DeepLearning` dans H2O sur CPU repose sur du parallélisme multi-thread asynchrone non reproductible par défaut.
  - La graine aléatoire `seed=42` et le nombre fixe de modèles (`max_models=10`) garantissent que deux exécutions sur des machines différentes donneront exactement le même classement et les mêmes hyperparamètres.
- **Risque de `max_runtime_secs=60` :** Un budget temporel dépend des capacités de calcul instantanées (charge CPU, arrière-plans). Selon la puissance du processeur, le nombre de modèles explorés varie d'un essai à l'autre, ce qui brise le principe fondamental de reproductibilité ("deux exécutions, deux scores").

### Question 3 : La latence du modèle H2O est environ 30 à 50 fois celle du modèle FLAML pour la même décision. D'où vient cet écart ? Quel modèle choisiriez-vous pour autoriser un paiement en temps réel ?
- **Origine de la latence :**
  - **H2O :** À chaque appel HTTP entrant sur MLflow Serving, les données sont sérialisées, transférées via un socket TCP local au serveur JVM Java H2O, converties en structure `H2OFrame`, évaluées par le méta-modèle et ses 10 sous-modèles, puis renvoyées en JSON. Cette surcharge de communication inter-processus et la complexité de l'ensemble expliquent les ~290 ms.
  - **FLAML (LightGBM) :** Le modèle tourne in-process directement en mémoire C++/Python (`uvicorn`). L'inférence est quasi instantanée (~10 ms).
- **Choix pour le temps réel :** Pour une autorisation de paiement par carte bancaire où le SLA strict impose une réponse sous 50 à 100 ms, **FLAML est le seul choix viable en production**.

### Question 4 : À l'étape 7, que révèle le message « Object ... not found » sur l'architecture du service H2O ? Comment détecterait-on automatiquement cette panne (TP 7) ?
- **Architecture sous-jacente :** Le point de terminaison MLflow ne contient pas le modèle en dur ; il agit comme un proxy / passerelle qui conserve un identifiant (`model_id`) pointant vers une zone mémoire du serveur H2O. Au redémarrage de la JVM Java, la mémoire volatile est purgée et la clé est perdue.
- **Détection automatique :**
  - Mise en place d'un **Healthcheck / Probe de vivacité** (Liveness & Readiness probe dans Kubernetes ou via Prometheus/Alertmanager) qui envoie périodiquement une requête test factice sur `/invocations` ou `/ping`.
  - Surveillance du code statut HTTP : dès que le taux d'erreurs 4xx/5xx dépasse un seuil (SLO violation), une alerte est levée et un redémarrage orchestré du conteneur MLflow est déclenché pour recharger le modèle dans H2O.

### Question 5 : Le réglage manuel du TP 3 a le meilleur F1 (0.8669). Quel modèle déploieriez-vous en production, et sur quels critères autres que le F1 ?
- **Choix de déploiement :** **FLAML (LightGBM)**.
- **Critères décisionnels hors F1 :**
  1. **Latence critique :** ~10 ms pour FLAML contre ~290 ms pour H2O (vital pour l'expérience client et le throughput).
  2. **Empreinte mémoire et coût d'infrastructure :** FLAML pèse seulement 44 Ko contre 16.8 Mo pour le RandomForest du TP 3 et 5 Mo (+ 2 Go de RAM JVM) pour H2O.
  3. **Simplicité opérationnelle :** Pas de serveur Java tiers à maintenir, monitorer, sécuriser et redémarrer en cluster.
  4. **Stabilité :** Aucun risque de perte de clé mémoire en cas de redémarrage d'un serveur tiers.
  L'écart de 0.03 sur le F1 est largement compensé par le gain de performance opérationnelle et de robustesse.

### Question 6 : Que faut-il conserver pour pouvoir reconstruire à l'identique le modèle H2O dans deux ans ?
1. Le code source exact d'entraînement ([src/h2o_automl.py](file:///c:/Users/haybe/Desktop/tp-mlops/src/h2o_automl.py)).
2. Les données brutes et leur split, tracés et verrouillés par **Git & DVC** (`dvc.lock` et commit Git associé).
3. Les paramètres de reproductibilité fixés (`seed=42`, `max_models=10`, `exclude_algos=['DeepLearning']`).
4. La version exacte de l'environnement : version de Python (`3.11.9`), version d'H2O Python (`3.46.0.12`), et version de la JVM Java (`Temurin 17.0.12`).
