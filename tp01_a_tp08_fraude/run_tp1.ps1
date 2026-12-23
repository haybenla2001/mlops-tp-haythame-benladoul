# Script d'automatisation du TP1 (Windows PowerShell)

Write-Host "=== 1. Génération des données ===" -ForegroundColor Green
.venv\Scripts\python.exe donnees.py

Write-Host "=== 2. Série d'entraînements et journalisation MLflow ===" -ForegroundColor Green
$params = @("100 4", "200 8", "300 12", "500 16", "600 24")

foreach ($p in $params) {
    $a = $p.Split()
    $n = $a[0]
    $d = $a[1]
    Write-Host "Entraînement avec n_estimators=$n, max_depth=$d..." -ForegroundColor Yellow
    .venv\Scripts\python.exe src/train.py $n $d
}

Write-Host "=== TP1 terminé avec succès ! ===" -ForegroundColor Green
Write-Host "Consultez MLflow à l'adresse : http://127.0.0.1:5000" -ForegroundColor Cyan
