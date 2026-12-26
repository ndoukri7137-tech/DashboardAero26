# DashboardAero26

## Description
Dashboard aéronautique interactif réalisé avec Streamlit, Pandas et Plotly.
Il analyse 600 vols (6 compagnies, 6 types d'avions, 8 aéroports) du 01/01/2025 au 07/09/2025.

- Page de connexion
- Filtres : période, compagnies, types d'avion, aéroports de départ
- 6 indicateurs clés (KPI)
- Onglets : vue d'ensemble, routes et compagnies, flotte, carburant et CO₂, carte des flux, données

## Fichiers
| Fichier | Rôle |
|---|---|
| `app.py` | l'application |
| `flights_aero.csv` | les données |
| `requirements.txt` | les bibliothèques à installer |

## Installation (Windows, Python 3.12)
Ouvrez un terminal dans le dossier du projet, puis :

```
py -3.12 -m pip install -r requirements.txt
```

## Lancement
```
py -3.12 -m streamlit run app.py
```
L'application s'ouvre sur http://localhost:8501. Les identifiants sont définis en haut de `app.py`
(constantes `USERNAME` et `PASSWORD`).

## Déploiement sur Streamlit Community Cloud
1. Importez les 4 fichiers à la racine d'un dépôt GitHub.
2. Sur https://share.streamlit.io, créez une application à partir de ce dépôt.
3. Fichier principal : `app.py`. Dans « Advanced settings », choisissez Python 3.12.

> Sécurité : ce login est pédagogique. Dans un dépôt public, le mot de passe est visible par tous.
