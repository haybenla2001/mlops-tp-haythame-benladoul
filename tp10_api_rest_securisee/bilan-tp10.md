# TP 10 - Bilan (exécution locale Windows)

Modele : foret aleatoire `models/model.pkl` (scikit-learn 1.9.1). Mme Benali : probabilite **0.9033**
(le sujet annonce 0.8899 avec un autre jeu d'entrainement).
Machine : Windows 10 (AMD64), Python 3.11.9, fastapi 0.142.2, uvicorn 0.54.0, pandas 3.0.6.

## Tests fonctionnels (`tests/test_api.py`)
- `test_health` : PASS (HTTP 200, `modele_charge: true`)
- `test_prediction_benali` : PASS (HTTP 200, probabilite `0.9033`, version `1.0.0`)
- `test_montant_negatif` : PASS (HTTP 422)
- `test_champ_manquant` : PASS (HTTP 422)
- `test_champ_inconnu` : PASS (HTTP 422)
- Resultat : **5/5**

## Mesures locales (etapes 6 et 7 — Uvicorn sur `127.0.0.1`)
| Mesure                                   | req/s | mediane  | p95      |
|------------------------------------------|-------|----------|----------|
| Modele charge une seule fois (1 client)  |    22 |  41.1 ms |  65.4 ms |
| Modele recharge a chaque appel (1 client)|     7 | 150.9 ms | 205.0 ms |
| 1 processus, 20 clients                  |    21 | 950.5 ms | 1173.9 ms|
| 2 processus, 20 clients                  |    37 | 512.6 ms | 723.8 ms |

Rapport des medianes (recharge / une fois) : **3.7** (`150.9 / 41.1`).
Gain de debit avec 2 processus : **x1.8** (`37 / 21`).

*(Echantillon local : 50 requetes pour les tests 1 client, 100 requetes pour les tests 20 clients.)*

## Securite — verifications locales (`api.main_securisee:app`, cle ephemere)
| Verification                        | Resultat local                    |
|-------------------------------------|-----------------------------------|
| Sans en-tete `X-API-Key`            | HTTP 401                          |
| Cle `'admin'`                       | HTTP 401                          |
| `montant='abc'`                     | HTTP 422 (aucune trace)           |
| `montant=-5`                        | HTTP 422                          |
| `nuit=7`                            | HTTP 422                          |
| Champ inconnu `role='admin'`        | HTTP 422                          |
| Rafale 100 requetes (limite 60/min) | 60 x 200 puis 40 x 429            |

*Note : Docker n'etant pas installe dans cet environnement, les etapes conteneurs (`docker build` / `docker history` / `USER app`) et HTTPS TLS n'ont pas ete reexecutees ici.*
