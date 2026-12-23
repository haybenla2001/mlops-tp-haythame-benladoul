# Fiche mod?le : D?tection de Fraude (For?t Al?atoire du TP 3)

## Usage pr?vu
Signaler les transactions bancaires suspectes pour r?vision humaine. Chaque blocage fournit ? l'op?rateur une explication SHAP et un contrefactuel actionnable.

## Usages exclus
Blocage unilat?ral et irr?vocable sans possibilit? de recours humain (Loi 09-08 art. 11 / RGPD art. 22). Octroi automatique de pr?t bancaire ou scoring de solvabilit?.

## Donn?es
transactions.csv, 5 000 transactions financi?res, 11,4% de cas frauduleux, trac? par versioning DVC (TP 4).

## Performances (Sur le jeu test de 1 250 transactions)
F1-score : 0.8636 | Pr?cision : 0.8769 | Rappel : 0.8507.

## Explicabilit?
Explications locales fournies par TreeSHAP (valeurs exactes additives). Profils globaux v?rifi?s via PDP/ICE, Beeswarm et Permutation.
Variables dominantes : `montant`, `anciennete`, `nuit`, `freq_24h`.

## ?quit? (?valuation Fairlearn sur groupe synth?tique A/B)
Taux de fausses alertes : Groupe A = 1.08% vs Groupe B = 2.13%. 
Variable proxy responsable : l'anciennet? du compte.

## Alternatives interpr?tables mesur?es
- R?gression logistique standardis?e + log(montant) : F1 = 0.8593
- Explainable Boosting Machine (EBM) : F1 = 0.8538

## Limites connues
Sensibilit? accrue aux faux positifs sur les nouveaux comptes (< 24 mois). Perte de fid?lit? locale de LIME selon les graines de simulation. D?pendance du format s?rialis? ? la version de scikit-learn.

## Revue
Auteurs : ?quipe MLOps / EMSI Agdal. Prochaine revue semestrielle d'audit programm?e.
