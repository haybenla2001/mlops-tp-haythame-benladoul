# Synth?se Comparative : Orchestration et Automatisation MLOps

| Crit?re | Prefect | Node-RED | CI/CD (GitHub Actions / GitLab CI) |
|---|---|---|---|
| **D?clencheur** | Planifi? (cron), API HTTP, code Python | ?v?nementiel (timer p?riodique, bouton/inject, webhook, erreur) | ?v?nement Git (push, pull request, tag) |
| **Profil utilisateur** | Data Engineers, MLOps, D?veloppeurs Python | Profils m?tier, op?rateurs support, int?grateurs (low-code) | D?veloppeurs, DevOps, Ing?nieurs Plateforme |
| **Gestion d'?chec** | R?essais programm?s (`retries`), seuils d'arr?t stricts sur m?triques | Branchement visuel d'erreurs (`catch`), journalisation d'alertes | Blocage imm?diat du build/pipeline, notification d'?chec de PR |
| **Versioning** | Fichiers de code source `.py` sous Git | Fichiers d'export structur?s `.json` sous Git | Fichiers d?claratifs `.yaml` sous Git |
| **Usage cible** | Orchestration de pipelines de donn?es lourds et r?entra?nement ML | Surveillance r?active, passerelles d'API et interfaces de d?clenchement rapide | Int?gration continue, tests unitaires, construction d'images et d?ploiement |

---

## R?ponses aux Questions du Compte-Rendu

### 1. R?les compar?s des trois approches
- **Prefect** orchestre des s?quences de calculs complexes en Python avec gestion fine des d?pendances, de l'?tat des t?ches et des m?triques[cite: 15].
- **Node-RED** connecte visuellement des syst?mes h?t?rog?nes pour r?agir ? des ?v?nements en temps r?el (d?clenchement par un bouton, monitoring actif, routage d'alertes) sans ?crire de code[cite: 9, 15].
- **CI/CD** assure l'assurance qualit? logicielle en ex?cutant automatiquement les tests et la validation du code ? chaque modification du d?p?t Git[cite: 15].

### 2. ?chec du workflow planifi? le lundi ? 6 h
- **Information de l'?quipe :** L'?chec est trac? dans le tableau de bord Prefect avec l'?tat `Failed` sur la t?che incrimin?e et la pile d'erreur compl?te dans les logs[cite: 11, 15].
- **Constats :** L'?quipe y trouve la m?trique insuffisante (ex: `F1 < 0.82`) et le refus de promotion du mod?le[cite: 11].
- **Apport de Node-RED :** Node-RED peut capter un webhook d'?chec ?mis par Prefect et diffuser instantan?ment une notification enrichie sur un canal d'astreinte (Slack, Teams ou email)[cite: 15].

### 3. Justification des r?essais sur le pipeline vs la validation
- `rejouer_pipeline` d?pend de ressources syst?me et I/O (acc?s disque, verrouillage DVC) qui peuvent subir des micro-coupures transitoires justifiant 2 tentatives automatiques[cite: 10, 15].
- `valider` est un contr?le logique purement d?terministe sur un fichier fig? (`metrics.json`) : si la performance du mod?le est sous le seuil requis, relancer l'?valuation sans changer les donn?es donnera obligatoirement le m?me ?chec[cite: 11, 15].

### 4. Risques du d?clenchement manuel libre et protections
- **Risques :** Saturation des ressources de calcul par des clics multiples non ma?tris?s (d?ni de service local), conflits d'?critures concurrentes dans le cache DVC et pollution du registre de mod?les[cite: 15].
- **Protections :** Ajouter une authentification pr?alable sur le endpoint de l'inject, instaurer une limitation de d?bit (*rate limiting*) et configurer une file d'attente ? ex?cution unique (*concurrency limits*) dans Prefect[cite: 15].

### 5. Enseignement de l'incident de la r?gle `otherwise`
Lors de la coupure du service, la charge utile retourn?e contenait une cha?ne d'erreur r?seau et non un format de pr?diction standard[cite: 15]. Achemin?e vers la branche fourre-tout `otherwise`, cette panne critique a ?t? interpr?t?e comme une ? transaction normale ?, r?duisant ? n?ant la surveillance[cite: 15]. **Le?on :** Tout syst?me d'alerte doit reposer sur des v?rifications positives explicites et traiter tout ?tat inconnu ou malform? comme une anomalie prioritaire[cite: 15].

### 6. Configuration graphique vs d?clarative
- **Avantages :** Prototypage visuel imm?diat, accessibilit? pour les profils non-techniciens et vue d'ensemble du flux de donn?es[cite: 9, 15].
- **Risques :** L'export JSON est difficile ? auditer via un simple `git diff`, favorise les r?gressions silencieuses lors des fusions et ne garantit pas la gestion des d?pendances syst?me sous-jacentes[cite: 15]. L'export JSON r?sout la persistance dans Git, mais pas la complexit? des revues de code collaboratives[cite: 15].

### 7. D?clencheurs alternatifs au calendrier et au clic
Un r?entra?nement peut ?tre d?clench? automatiquement par la d?tection d'une d?rive de donn?es (*data drift*) ou d?rive de concept (*concept drift*), ou d?s que le volume de nouvelles transactions annot?es atteint un seuil d?fini[cite: 15]. Cela se d?tecte par un calcul p?riodique de divergence statistique (ex: test de Kolmogorov-Smirnov ou distance de Wasserstein) qui appelle l'API de Prefect d?s d?passement d'un seuil critique[cite: 13, 15].
