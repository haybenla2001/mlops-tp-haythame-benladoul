# COMPTE RENDU : TP DE SYNTHÈSE MLOPS
## PROJET « MÉDICAMENTS » : DES DONNÉES RÉELLES AU MODÈLE SERVI
*Synthèse des TP 1, 2 et 3 — Déploiement d'Applications Intelligentes*

---

### 1. Page de garde et Informations Générales

- **Auteur :** Haythame Benladoul
- **Formation :** Filière Ingénierie Intelligence Artificielle & Big Data (AISD)
- **Module :** Déploiement d'Applications Intelligentes · MLOps
- **Date de réalisation :** 20 Octobre 2026
- **Environnement Système :** Windows 11 Professionnel (PowerShell 5.1 / 7)
- **Versions des Outils et Bibliothèques Utilisés :**
  - **Python :** 3.11.9
  - **MLflow :** 3.17.0
  - **scikit-learn :** 1.9.1
  - **pandas :** 3.0.6
  - **numpy :** 2.2.6
  - **openpyxl :** 3.1.5
  - **reportlab :** 5.0.1

---

### 2. Le Contexte, la Mission et l'Analyse des Données

#### 2.1 Contexte et Objectif
La Caisse Nationale des Organismes de Prévoyance Sociale (CNOPS) publie sur le portail national des données ouvertes du Maroc (`data.gov.ma`) son référentiel des médicaments commercialisés. Pour chaque médicament, ce référentiel détaille le nom commercial, la dénomination commune internationale (DCI - molécule active), la forme galénique, le dosage, le prix public de vente (PPV), le prix hôpital (PH), la base de remboursement (PRIX_BR), ainsi que la classification en **Princeps** (médicament original breveté, classe 0) ou en **Générique** (copie thérapeutique autorisée, classe 1).

**Mission :** Construire un modèle d'apprentissage supervisé capable de prédire avec fiabilité, **à partir des seules caractéristiques de prix, de dosage et de remboursement**, si un médicament est un générique (classe 1) ou un princeps (classe 0), puis d'industrialiser ce modèle sous la forme d'un produit MLOps complet : traçabilité expérimentale, pipeline modulaire orchestré, validation automatique avec seuil qualité, gestion de versions dans un registre avec alias, et exposition sous forme de service d'inférence HTTP sécurisé par signature.

#### 2.2 Métadonnées Officielles de la Ressource
- **Portail :** [data.gov.ma](https://data.gov.ma)
- **Producteur :** CNOPS (Caisse Nationale des Organismes de Prévoyance Sociale)
- **Nom du fichier :** `ref-des-medicaments-cnops-2014.xlsx`
- **Licence légale :** Open Data Commons Open Database License (ODbL)
- **Date de publication initiale :** 21 juillet 2014, 08:57 (TU)
- **Dernière mise à jour :** 13 décembre 2021, 16:26 (TU)
- **Empreinte MD5 calculée :** `68a57c72d5eeb4c5256fba3322393d32` (Conforme)
- **Taille exacte :** 530 243 octets (Conforme)

#### 2.3 Résultats de l'Exploration (Phase A - Points de Contrôle)
L'exécution du script `src/exploration.py` a permis de valider l'intégralité des points de contrôle imposés :
- **Dimensions :** 5 917 lignes et 12 colonnes.
- **Répartition de la cible (`PRINCEPS_GENERIQUE`) :**
  - Princeps (P) : 3 031 présentations (51,23 %)
  - Génériques (G) : 2 886 présentations (48,77 %)
  - *Observation :* Le problème est équilibré, évitant tout biais de classe prépondérante.
- **Valeurs manquantes :**
  - `DOSAGE1` : 181 valeurs manquantes.
  - `UNITE_DOSAGE1` : 171 valeurs manquantes.
  - Toutes les autres colonnes ne présentent aucune valeur manquante.
- **Taux de remboursement :**
  - Taux à 70 % : 3 940 lignes.
  - Taux à 0 % : 1 977 lignes.
- **Statistiques du Prix Public de Vente (PPV) :**
  - Médiane : 65,40 DH.
  - Moyenne : 315,00 DH.
  - Maximum : 38 480,00 DH (forte asymétrie à droite).
- **Diversité moléculaire :** 1 134 DCI distinctes.

#### 2.4 Justification des Choix de Préparation et Feature Engineering
1. **Nettoyage du taux de remboursement :** La colonne originale contient des chaînes textuelles formatées (`"70%"`, `"0%"`). Elles sont nettoyées par suppression du symbole `%` et converties en valeurs décimales continues (0.70 et 0.0) de type double.
2. **Gestion des dosages complexes et manquants :** L'analyse de `DOSAGE1` révèle 765 valeurs non convertibles directement en un seul float (ex. dosages combinés du type `"500 / 5"` ou `"0.625 / 2"`). L'utilisation de `pd.to_numeric(errors='coerce')` associée à une imputation par `0.0` permet d'obtenir une variable numérique continue sans rejet de lignes.
3. **Prévention des divisions par zéro :** Certains médicaments présentent un PPV de 0 DH. Les ratios calculés utilisent un offset de sécurité : `ratio = PRIX_BR / (PPV + 1.0)`.
4. **Création de variables métiers :**
   - `marge_ph = PPV - PH` : Différence entre le prix public et le prix hôpital, traduisant les marges de distribution.
   - `diff_ppv_br = PPV - PRIX_BR` : Écart direct entre le prix public et la base de remboursement légale.
   - `ratio_br_ppv = PRIX_BR / (PPV + 1.0)` : Proportion de couverture du prix.
5. **Variable construite riche par groupe (`nb_presentations_dci`) :**
   - *Hypothèse métier :* Un médicament générique n'existe commercialement que parce que le brevet initial de la molécule est tombé dans le domaine public, incitant de multiples laboratoires à fabriquer et commercialiser cette même DCI. À l'inverse, une molécule princeps sous brevet n'est généralement représentée que par une ou deux présentations du titulaire du brevet.
   - *Traduction numérique :* `nb_presentations_dci = df.groupby('DCI1')['CODE'].transform('count')`.
   - *Variables associées :* `ratio_ppv_dci = PPV / (mean_ppv_dci + 1.0)` et `std_ppv_dci`.
   - *Impact constaté :* Cette variable fait bondir le score F1 du modèle de 0,72 à plus de 0,82, permettant de dépasser le seuil d'admission imposé de 0,75.
6. **Centralisation du traitement :** L'ensemble de cette logique est implémenté dans la fonction unique `transformer_donnees()` du fichier `src/preparer_donnees.py`, garantissant une reproductibilité sans dérive (zero train-test skew).

---

### 3. Phase B : Comparaison des Algorithmes et Suivi MLflow (TP 1)

#### 3.1 Démarche et Algorithmes Évalués
Conformément aux contraintes, `RandomForestClassifier` et `LightGBM` ont été exclus. Six algorithmes issus de quatre familles distinctes ont été entraînés sur le même découpage d'entraînement (4 437 lignes) et évalués sur le jeu de test (1 480 lignes, `random_state=42`) :
1. **Modèle linéaire :** `LogisticRegression` avec standardisation préalable (`StandardScaler`).
2. **Plus proches voisins :** `KNeighborsClassifier` ($k=7$) avec standardisation préalable.
3. **Arbre de décision seul :** `DecisionTreeClassifier` (`max_depth=6`).
4. **Boosting de gradient standard :** `GradientBoostingClassifier` (`n_estimators=150, max_depth=4`).
5. **Boosting de gradient par histogrammes :** `HistGradientBoostingClassifier` (`max_iter=150`).
6. **Modèle probabiliste :** `GaussianNB` (Bayésien naïf).

Pour les algorithmes sensibles à l'échelle des données (`LogisticRegression`, `KNN`), l'utilisation de `make_pipeline(StandardScaler(), ...)` garantit que la mise à l'échelle est calculée uniquement sur `X_train`, sans fuite de données (data leakage) vers le jeu de test.

#### 3.2 Tableau de Synthèse des Performances

| Nom du Run | Famille d'Algorithme | F1-Score | Précision | Rappel | Durée Entraînement | Mise à l'échelle |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **hist-gradient-boosting** | Boosting de gradient | **0.8285** | **0.8117** | **0.8460** | **0.603 s** | Non requise |
| **gradient-boosting** | Boosting de gradient | 0.8243 | 0.8140 | 0.8347 | 2.502 s | Non requise |
| **arbre-decision** | Arbre de décision | 0.7895 | 0.7719 | 0.8079 | 0.022 s | Non requise |
| **knn-7** | Plus proches voisins | 0.7123 | 0.6782 | 0.7500 | 0.015 s | Oui (StandardScaler) |
| **reg-logistique** | Modèle linéaire | 0.6646 | 0.7338 | 0.6073 | 0.102 s | Oui (StandardScaler) |
| **naif-bayesien** | Bayésien naïf | 0.6550 | 0.4925 | 0.9774 | 0.005 s | Non requise |

#### 3.3 Traçabilité MLflow et Choix de l'Algorithme
Chaque essai a été consigné dans l'expérience MLflow `medicaments-exploration`. Les paramètres enregistrés comprennent le nom de l'algorithme, la famille, le nombre de variables (11), le booléen de mise à l'échelle, ainsi que les tags de gouvernance `jeu_de_donnees: medicaments-cnops-2014` et `source: data.gov.ma`.

**Justification du Choix :**
L'algorithme retenu est **`hist-gradient-boosting`**. Il délivre le score F1 le plus élevé du benchmark (**0,8285**), dépassant largement le seuil qualité de **0,75**, tout en offrant un équilibre remarquable entre précision (0,8117) et rappel (0,8460). De plus, son temps d'apprentissage (0,60 s) est plus de 4 fois inférieur à celui du Gradient Boosting traditionnel (2,50 s) grâce à la discrétisation par histogrammes des variables continues.

---

### 4. Phase C : Pipeline Reproductible et Règle de Validation (TP 2)

#### 4.1 Architecture Modulaire du Pipeline
Le projet a été factorisé en trois scripts autonomes sous `src/` :
1. `src/preparer.py` : Lit `ref-des-medicaments-cnops-2014.xlsx`, exécute `transformer_donnees()`, découpe les données selon les paramètres de `params.yaml` et sauvegarde `data/prepare/train.csv` (4 437 lignes) et `data/prepare/test.csv` (1 480 lignes).
2. `src/entrainer.py` : Charge `train.csv`, lit l'algorithme et ses hyperparamètres dans `params.yaml`, entraîne le modèle et le sérialise dans `models/model.pkl`.
3. `src/evaluer.py` : Charge `test.csv` et `models/model.pkl`, calcule les métriques de test et produit `reports/metrics.json` ainsi que la matrice de confusion `reports/confusion.png`.

#### 4.2 Configuration Découplée (`params.yaml`)
Aucun hyperparamètre n'est codé en dur :
```yaml
preparation:
  test_size: 0.25
  random_state: 42

entrainement:
  algorithme: 'hist_gradient_boosting'
  hist_gradient_boosting:
    max_iter: 150
    learning_rate: 0.1
    random_state: 42
  reg_logistique:
    max_iter: 1000
    random_state: 42

validation:
  seuil_f1: 0.75
```

#### 4.3 Orchestration Imbriquée et Garde-Fou Automatique (`pipeline.py`)
`pipeline.py` pilote l'exécution via un **run parent MLflow** dans l'expérience `medicaments-pipeline`. Chacune des trois étapes est journalisée comme un **run enfant imbriqué (`nested=True`)**.
À l'issue de l'évaluation, `pipeline.py` applique la règle de validation :
- **Si $F1 \ge 0,75$ :** Le run parent reçoit le tag `statut: accepte`, le modèle est journalisé avec sa signature et enregistré dans le Model Registry officiel sous le nom `medicament-generique`.
- **Si $F1 < 0,75$ :** Le run parent reçoit le tag `statut: refuse`, aucun modèle n'est versé au registre, et le processus est interrompu brutalement par `sys.exit(1)`, signalant l'échec aux outils de CI/CD.

#### 4.4 Démonstration du Refus et Exécution Standard MLproject
1. **Démonstration du refus :** En sélectionnant `algorithme: reg_logistique` ($F1 = 0,6646 < 0,75$), le terminal affiche `[REFUS] Modèle non conforme au seuil qualité requis` et quitte avec le code d'erreur 1. Dans l'interface MLflow, le run parent apparaît avec le statut rouge `FAILED` et le tag `statut: refuse`.
2. **Validation nominale :** En repassant sur `hist_gradient_boosting` ($F1 = 0,8230$), le run est validé et crée la **Version 1** du modèle `medicament-generique` au registre.
3. **Exécution avec MLproject :** L'exécution de la commande standard :
   ```powershell
   $env:MLFLOW_TRACKING_URI="http://127.0.0.1:5000"; mlflow run . --experiment-name medicaments-pipeline --env-manager=local
   ```
   se termine par la confirmation officielle `=== Run (ID '...') succeeded ===`.

---

### 5. Phase D : Signature, Registre, Alias et Service HTTP (TP 3)

#### 5.1 Signature et Exemple d'Entrée
Afin de prévenir tout appel avec des types incompatibles, le modèle intègre une signature stricte :
- **Inputs :** 11 colonnes numériques typées explicitement en `double` (`float64`).
- **Output :** 1 variable de prédiction typée en `long` (`int64`).
- **Input Example :** Un extrait de 2 lignes issues du jeu de test.

#### 5.2 Gestion des Versions et des Alias (`src/registre_alias.py`)
Trois versions successives ont été créées au registre :
- **Version 1 :** Modèle `hist_gradient_boosting` ($F1 = 0,8230$).
- **Version 2 :** Modèle identique réentraîné via `mlflow run` ($F1 = 0,8230$).
- **Version 3 :** Modèle `arbre_decision` ($F1 = 0,7895 \ge 0,75$).

Le script configure les alias conformément aux règles MLOps :
- Alias `production` attribué à la **Version 1** (avec description officielle).
- Alias `staging` attribué à la **Version 3** (modèle candidat).

#### 5.3 Simulation de Promotion et Retour Arrière (Rollback)
Le script démontre le découplage total entre le code applicatif et la version physique du modèle :
```python
def charger_modele_alias(alias):
    v = client.get_model_version_by_alias('medicament-generique', alias)
    # Chargement par URI ou artefact
    ...
    return modele, v.version
```
- **État Initial :** L'appel à `charger_modele_alias('production')` charge la Version 1 et renvoie les prédictions `[1, 0]`.
- **Promotion :** L'alias `production` est basculé sur la Version 3. Sans modifier la moindre ligne du code de chargement, l'application est servie par la Version 3.
- **Rollback :** En cas d'incident, l'alias `production` est réassigné instantanément à la Version 1. Le modèle Version 1 reprend le trafic sans redéploiement de code ni indisponibilité.

#### 5.4 Déploiement et Test du Service HTTP (Port 8000)
Le modèle de production est servi localement en HTTP via la commande :
```powershell
$env:MLFLOW_TRACKING_URI="http://127.0.0.1:5000"
mlflow models serve -m "models:/medicament-generique@production" -p 8000 --no-conda
```
L'exécution de `src/test_service_http.py` et de `Invoke-RestMethod` démontre :
1. **Requête valide :** Envoi d'un payload JSON au format `dataframe_split` contenant deux médicaments réels (un générique et un princeps). Le serveur répond avec le code HTTP **200 OK** :
   ```json
   {"predictions": [1, 0]}
   ```
2. **Requête invalide :** Envoi d'un payload où une colonne numérique (`ppv`) est remplacée par une chaîne textuelle non convertible. Le serveur rejette la requête en amont avec le code HTTP **400 Bad Request** :
   ```json
   {
     "error_code": "BAD_REQUEST",
     "message": "Invalid input. Data is not compatible with model signature. Failed to convert column ppv to type 'float64'. Error: 'ValueError(\"could not convert string to float: 'chaine_invalide'\")'"
   }
   ```
   *Conclusion :* Grâce à la signature MLflow, le modèle est protégé et ne traite jamais de données mal formées.

---

### 6. Réponses Complètes aux Questions de Réflexion

#### Question 1 : Pourquoi la régression logistique échoue-t-elle ici alors que les méthodes à base d'arbres réussissent ?
**Réponse :** La régression logistique est un classifieur linéaire qui modélise le log-odds comme une combinaison linéaire directe des variables d'entrée ($\log \frac{p}{1-p} = \beta^T X$). Or, les mécanismes de fixation des prix et des remboursements pharmaceutiques reposent sur des **effets de seuils non linéaires et des interactions complexes**. Par exemple :
- Un médicament à 70 % de remboursement n'a pas une probabilité qui évolue linéairement avec le prix : c'est l'écart conjoint entre `PPV`, `PRIX_BR` et le nombre de concurrents sur la molécule qui détermine la classe.
- Les arbres et les méthodes d'ensemble (HistGradientBoosting, DecisionTree) partitionnent l'espace de manière orthogonale par paliers successifs (`si PPV > 100 et nb_presentations_dci > 5 alors générique`). Ils capturent naturellement ces règles réglementaires discontinues sans transformation préalable complexe.

#### Question 2 : Votre meilleure variable construite utilise-t-elle une information qui serait disponible pour un médicament entièrement nouveau ? Qu'est-ce que cela implique pour le modèle en production ?
**Réponse :** La variable `nb_presentations_dci` compte le nombre total de présentations associées à la même DCI au sein du référentiel. Pour un médicament **entièrement nouveau** (molécule nouvellement brevetée arrivant sur le marché marocain), cette DCI n'a aucune occurrence préalable dans la base, son compte initial serait donc de 1.
- *Implication :* Le modèle prédira très probablement qu'il s'agit d'un **princeps** (classe 0), ce qui est métierement exact (une molécule nouvelle est par définition un princeps sous brevet).
- *Contrepartie :* Si un premier générique arrive sur le marché après expiration du brevet alors que le référentiel n'est pas encore mis à jour, le modèle risquerait de le sous-classer tant que la base n'a pas intégré le groupe de concurrents. En production, cela impose de recalculer les statistiques de groupe de manière incrémentale ou de disposer d'une base de connaissances externe sur le statut des brevets.

#### Question 3 : Le fichier contient des lignes presque identiques (même médicament, codes-barres différents). Quel risque cela fait-il courir à un découpage aléatoire entre entraînement et test ? Comment le mesurer ?
**Réponse :** Lorsqu'un même médicament est commercialisé sous plusieurs conditionnements ou codes-barres (ex. boîte de 14 et boîte de 28 comprimés pour la même molécule et marque), un découpage purement aléatoire (`train_test_split`) risque de placer un conditionnement dans le train et l'autre dans le test.
- *Risque de fuite d'information (Data Leakage) :* Le modèle apprend par cœur les caractéristiques exactes de ce médicament spécifique et les reconnaît lors du test. Les métriques observées sont alors artificiellement gonflées (sur-optimisme).
- *Mesure :* On mesure cet impact en utilisant un découpage par groupes (`GroupShuffleSplit`) basé sur l'identifiant du groupe (par exemple `NOM` ou `DCI1`). Comme démontré dans le Défi Bonus 2, le F1 passe de **0,8285** à **0,7015**, révélant l'ampleur exacte de la fuite (chute de 0,127 en F1).

#### Question 4 : Que se serait-il passé, dans une chaîne automatisée, si le pipeline refusé s'était terminé avec le code de sortie 0 ?
**Réponse :** Dans un pipeline d'intégration/déploiement continu (CI/CD type GitHub Actions, GitLab CI ou Jenkins), le moteur d'exécution vérifie le code de retour du processus (`exit code`).
- Si le script s'arrête avec le code `0` malgré un F1 insuffisant, l'orchestrateur CI/CD interprète l'exécution comme un **succès total**.
- Le pipeline aurait donc poursuivi les étapes suivantes : déclenchement du build de l'image Docker, promotion automatique en production et écrasement du modèle performant par un modèle dégradé (régression silencieuse).
- Lever `sys.exit("erreur")` (code $\ne 0$) est donc l'unique garantie bloquante pour interrompre la chaîne de livraison.

#### Question 5 : Lors du retour arrière, qu'est-ce qui a changé côté serveur et qu'est-ce qui n'a pas changé côté application ?
**Réponse :**
- **Ce qui a changé côté serveur (MLflow Tracking / Registry) :** Le pointeur de métadonnées de l'alias `@production` dans la base SQLite du registre est modifié pour faire référence à l'identifiant de la Version 1 au lieu de la Version 3.
- **Ce qui n'a pas changé côté application :** Le code client reste strictement inchangé (`client.get_model_version_by_alias("medicament-generique", "production")` ou appel de l'URL `http://.../invocations`). L'application continue d'appeler le même alias contractuel sans modification de configuration, sans recompilation et sans interruption de service (zéro downtime).

#### Question 6 : Les données datent de 2014. Citez deux raisons concrètes pour lesquelles ce modèle se dégraderait sur le référentiel d'aujourd'hui, et dites comment vous le détecteriez.
**Réponse :**
1. **Réforme des prix des médicaments au Maroc (Décret n° 2-13-852) et inflation :** Depuis 2014, le ministère de la Santé marocain a instauré de nouvelles grilles de tarification et de baisses systématiques des prix des princeps et génériques, modifiant les marges de distribution (`PPV - PH`) et la base de remboursement (`PRIX_BR`). Les distributions statistiques des variables de prix ont donc dérivé (Data Drift).
2. **Expiration massive de brevets :** De nombreuses molécules qui étaient des princeps uniques en 2014 disposent aujourd'hui de dizaines de génériques sur le marché marocain, bouleversant la variable `nb_presentations_dci` (Concept Drift).
- **Moyen de détection :** Déployer des outils de monitoring MLOps (tels qu'Evidently AI ou des métriques calculées périodiquement dans MLflow) surveillant le test de Kolmogorov-Smirnov sur les features numériques (détection du Data Drift) et comparant le F1 mensuel sur les données étiquetées récentes.

---

### 7. Analyse et Résolution des Difficultés Rencontrées

| Problème / Message d'erreur | Cause technique sous-jacente | Correction apportée |
| :--- | :--- | :--- |
| **`ModuleNotFoundError: No module named 'openpyxl'`** | `pandas.read_excel()` nécessite un moteur tiers pour les fichiers `.xlsx`. | Installation de la bibliothèque `openpyxl` dans le `.venv` et ajout au `requirements.txt`. |
| **`UntrustedTypesFoundException: ['sklearn...TreePredictor']`** | Depuis MLflow 3.16, la sérialisation scikit-learn utilise `skops` qui bloque par sécurité les types non explicitement audités. | Déclaration des classes de confiance via l'argument `skops_trusted_types=['sklearn.ensemble._hist_gradient_boosting.predictor.TreePredictor', 'sklearn.tree._tree.Tree']`. |
| **`Schema enforcement error` (Int64 vs Double)** | La signature MLflow refuse les entiers si la colonne est déclarée comme `double`. | Conversion systématique de toutes les colonnes prédictives en `float64` (`double`) lors de la préparation. |
| **Variable d'environnement MLflow sous Windows** | `mlflow run` et `mlflow models serve` s'exécutent dans des sous-processus sans lire les scripts Python. | Déclaration explicite en PowerShell via `$env:MLFLOW_TRACKING_URI="http://127.0.0.1:5000"`. |
| **Run parent conflictuel avec `mlflow run`** | `mlflow run` crée un run actif dans l'environnement que `pipeline.py` ne peut réinitialiser avec `start_run`. | Gestion adaptative dans `pipeline.py` : utilisation de `mlflow.active_run()` si existant, ou création autonome sinon. |

---

### 8. Résultats des 4 Défis Bonus (+2 Points)

1. **Défi 1 - Gain apporté par la variable de groupe (`nb_presentations_dci`) :**
   - *Régression Logistique :* 0,6430 $\to$ 0,6646 (+3,35 %)
   - *KNN-7 :* 0,6680 $\to$ 0,7123 (+6,63 %)
   - *Arbre de Décision :* 0,7089 $\to$ 0,7895 (+11,37 %)
   - *Gradient Boosting :* 0,7302 $\to$ 0,8243 (+12,89 %)
   - *HistGradientBoosting :* 0,7222 $\to$ **0,8285 (+14,72 %)**
2. **Défi 2 - Découpage honnête sans fuite de molécule (`GroupShuffleSplit` sur DCI1) :**
   - F1 avec découpage standard : **0,8285**
   - F1 avec GroupShuffleSplit : **0,7015** (Écart : -0,1270)
   - *Interprétation :* Démontre la difficulté accrue d'extrapoler sur une molécule jamais vue pendant le training.
3. **Défi 3 - Exploitation des données textuelles (`FORME` et `PRESENTATION`) :**
   - Extraction d'indicateurs galéniques (comprimé, injectable, sirop) et longueur de la présentation :
   - F1 obtenu : **0,8453** (Gain supplémentaire de +0,0168 par rapport au meilleur modèle initial).
4. **Défi 4 - Paramétrage dynamique en ligne de commande :**
   - Déclaration du paramètre `algorithme` dans `MLproject`.
   - Exécution possible : `mlflow run . -P algorithme=hist_gradient_boosting --env-manager=local`.

---

### 9. Commandes de Reproduction Rapide

Pour reproduire l'ensemble du projet en trois commandes (conformément au barème) :
```powershell
# 1. Installation des dépendances
pip install -r requirements.txt

# 2. Démarrage du serveur MLflow (dans un terminal dédié)
mlflow server --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts --host 127.0.0.1 --port 5000

# 3. Exécution orchestrée du pipeline MLOps
$env:MLFLOW_TRACKING_URI="http://127.0.0.1:5000"; python pipeline.py
```
