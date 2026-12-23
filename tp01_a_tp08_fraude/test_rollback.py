import os, joblib, pandas as pd
import mlflow
from mlflow import MlflowClient

mlflow.set_tracking_uri('http://127.0.0.1:5000')
c = MlflowClient()
X = pd.DataFrame([{'montant': 8500, 'anciennete': 3, 'freq_24h': 9, 'nuit': 1}])

def charger_modele_alias(alias):
    v = c.get_model_version_by_alias('fraude', alias)
    # Nettoyage de l'URI sous Windows
    src = v.source.replace('file:///', '').replace('file:', '').replace('/', '\\')
    pkl_path = os.path.join(src, 'model.pkl')
    return joblib.load(pkl_path), v.version

# 1. Promotion de la version 2 en production
c.set_registered_model_alias('fraude', 'production', 2)
m2, v_num2 = charger_modele_alias('production')
print(f'servi (v{v_num2}) :', m2.predict(X))

# 2. Retour arri?re vers la version 1
c.set_registered_model_alias('fraude', 'production', 1)
m1, v_num1 = charger_modele_alias('production')
print(f'servi (v{v_num1}) :', m1.predict(X))
