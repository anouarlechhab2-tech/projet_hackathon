# Decision Lab — Atelier Rivage

Prototype Streamlit de simulation de décisions commerciales, avec une interface alignée sur les écrans Figma : tableau de bord, import des ventes, parcours guidé en cinq étapes et résultats Monte Carlo.

## Démarrer

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Ouvrir ensuite `http://localhost:8501`. Le jeu de démonstration `data/ventes_juin_2025.csv` contient 312 transactions synthétiques, 486 articles, 18 références et 18 642 € de chiffre d’affaires. Les chiffres sont des données de démonstration, pas des ventes réelles.

## Parcours de l’application

- **Tableau de bord** : chiffre d’affaires, quantités, prix moyen, ventes quotidiennes et historique de simulations de la session.
- **Import CSV** : lecture des colonnes françaises et anglaises (date, produit, référence, quantité, prix), aperçu, validation et activation des données importées.
- **Nouvelle simulation** : choix du produit, description de la hausse de prix et consultation de la période de référence.
- **Hypothèses IA** : édition du prix, des ventes, de l’évolution supposée de la demande, de l’incertitude et du coût unitaire.
- **Résultats** : revenu moyen, percentiles favorables/défavorables, distribution Monte Carlo, probabilité de hausse du revenu, analyse des facteurs de marge, rapport Markdown et export CSV.

Le parseur OpenAI est facultatif. Sans `OPENAI_API_KEY`, le mode démo local fonctionne et identifie les valeurs estimées. La simulation utilise `Q1 = Q0 × (P1/P0)^élasticité`. Les scénarios ne modélisent pas les stocks, la saisonnalité, la concurrence ni les coûts fixes. Le coût unitaire du jeu démo est une estimation à vérifier.

## Code

- `app.py` : interface et navigation Streamlit.
- `src/csv_loader.py` : normalisation et validation des CSV français/anglais.
- `src/simulation.py` : moteur Monte Carlo et métriques de marge/revenu.
- `src/parser.py` : extraction des décisions avec mode démo et API facultative.
- `src/schemas.py`, `src/explanation.py` : validation et explication des scénarios.
- `tests/` : tests unitaires.

Lancer les tests avec `pytest -q`.
