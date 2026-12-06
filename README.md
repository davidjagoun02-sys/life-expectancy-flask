# Flask — estimation de l’espérance de vie

Application Flask autonome, préparée pour un déploiement public sur Render. Le modèle est entraîné au démarrage à partir du jeu de données public Life Expectancy Data.

## Déploiement sur Render

1. Publier le contenu de ce dossier dans un dépôt GitHub public.
2. Dans Render, choisir **New > Blueprint** et connecter ce dépôt.
3. Render détecte `render.yaml`, installe les dépendances et démarre l’application.
4. Ouvrir l’URL `https://life-expectancy-flask.onrender.com` affichée dans le tableau de bord Render.

L’instance gratuite peut se mettre en veille après une période d’inactivité; le premier chargement suivant peut donc prendre un peu de temps.

## Test local

Avec Python 3.12 :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Ouvrir <http://127.0.0.1:5000/>. La route `/health` renvoie l’état de l’application.

## Source et limites

Source des données : [Data-Visualization](https://github.com/datasciencescoop/Data-Visualization), fichier `Life Expectancy Data.csv`.

Les résultats sont des estimations issues d’un modèle statistique et ne constituent pas des conseils médicaux.
