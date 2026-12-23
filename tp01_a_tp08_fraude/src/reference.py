import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score

# 1. Chargement des transactions du TP
df = pd.read_csv('data/transactions.csv')
X, y = df.drop(columns='fraude'), df['fraude']

# 2. Découpage standard 75% train / 25% test
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)

# 3. Entraînement du modèle de référence
m = LogisticRegression(max_iter=1000).fit(Xtr, ytr)

# 4. Évaluation sur le test
f1 = round(f1_score(yte, m.predict(Xte)), 4)
print('reference F1 =', f1)
