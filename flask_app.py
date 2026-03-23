"""
Application web Flask : demo locale, PythonAnywhere ou PaaS (Render, etc.).
Variables d'environnement optionnelles pour l'appel API vers votre PHP :
  OVH_API_BASE_URL  ex. https://votredomaine.fr/api/ (URL du script qui renvoie du JSON)
  OVH_API_TOKEN     token partage (header Authorization: Bearer ...) - a definir aussi cote PHP
"""

import os
from html import escape

import requests
from flask import Flask, render_template_string, request

app = Flask(__name__)

PAGE = """
<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{{ titre }}</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 70rem; margin: 2rem auto; padding: 0 1rem; line-height: 1.45; }
    a { color: #2563eb; }
    code { background: #f1f5f9; padding: 0.15rem 0.35rem; border-radius: 4px; }
    .card { background: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 1rem; margin: 1rem 0; }
    table { width: 100%; border-collapse: collapse; margin-top: 0.5rem; }
    th, td { border-bottom: 1px solid #e2e8f0; padding: 0.45rem 0.35rem; text-align: left; font-size: 0.95rem; }
    th { background: #f8fafc; position: sticky; top: 0; }
    .score { font-weight: 700; white-space: nowrap; }
    .small { color: #475569; font-size: 0.9rem; }
    .scroll { max-height: 65vh; overflow: auto; border: 1px solid #e2e8f0; border-radius: 8px; }
  </style>
</head>
<body>
  <h1>{{ titre }}</h1>
  {{ contenu | safe }}
  <p><a href="/">← Accueil</a> · <a href="/hello">Page démo</a></p>
</body>
</html>
"""


@app.route("/")
def accueil():
    return render_template_string(
        PAGE,
        titre="Mon site Python",
        contenu="<p>Bienvenue ! Cette page est servie par <strong>Flask</strong> sur PythonAnywhere.</p>",
    )


@app.route("/hello")
def hello():
    return render_template_string(
        PAGE,
        titre="Page démo",
        contenu="<p>Bravo : vous avez ouvert une <em>deuxième route</em> (<code>/hello</code>).</p>",
    )


@app.route("/sante")
def sante():
    """Utilise par les PaaS pour verifier que l'app repond (health check)."""
    return {"statut": "ok"}, 200


def _format_matchs_html(payload: dict, equipe: str) -> str:
    data = payload.get("data", [])
    if not isinstance(data, list):
        return "<p>Reponse API inattendue : <code>data</code> n'est pas une liste.</p>"

    rows = []
    for match in data:
        if not isinstance(match, dict):
            continue
        date = escape(str(match.get("date", "")))
        home = escape(str(match.get("home_team", "")))
        away = escape(str(match.get("away_team", "")))
        tournament = escape(str(match.get("tournament", "")))
        country = escape(str(match.get("country", "")))
        home_score = escape(str(match.get("home_score", "")))
        away_score = escape(str(match.get("away_score", "")))
        score = f"{home_score} - {away_score}" if home_score or away_score else "N/A"
        rows.append(
            "<tr>"
            f"<td>{date}</td>"
            f"<td>{home}</td>"
            f"<td>{away}</td>"
            f"<td class='score'>{score}</td>"
            f"<td>{tournament}</td>"
            f"<td>{country}</td>"
            "</tr>"
        )

    filtre = escape(equipe) if equipe else "Aucun"
    count = payload.get("count", len(rows))
    body_rows = "".join(rows) if rows else "<tr><td colspan='6'>Aucun match trouve.</td></tr>"
    return (
        "<div class='card'>"
        f"<p><strong>Filtre equipe :</strong> {filtre}</p>"
        f"<p class='small'><strong>Resultats :</strong> {escape(str(count))} match(s), tries du plus recent au plus ancien.</p>"
        "<div class='scroll'><table>"
        "<thead><tr>"
        "<th>Date</th><th>Domicile</th><th>Exterieur</th><th>Score</th><th>Competition</th><th>Pays</th>"
        "</tr></thead>"
        f"<tbody>{body_rows}</tbody>"
        "</table></div></div>"
    )


@app.route("/demo-api")
def demo_api():
    """Exemple : Python appelle votre API PHP (MySQL derriere), puis affiche le resultat."""
    base = os.environ.get("OVH_API_BASE_URL", "").rstrip("/")
    token = os.environ.get("OVH_API_TOKEN", "")
    equipe = request.args.get("equipe", "").strip()

    if not base:
        contenu = (
            "<p>Pour tester l’appel API, définissez <code>OVH_API_BASE_URL</code> "
            "(et <code>OVH_API_TOKEN</code>) sur le PaaS ou en local.</p>"
        )
        return render_template_string(PAGE, titre="Démo API", contenu=contenu)

    url = f"{base}/exemple-pronostics.php"  # meme fichier que dans dev php/
    headers = {}
    params = {}
    if equipe:
        params["equipe"] = equipe
    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        r = requests.get(url, headers=headers, params=params, timeout=10)
        r.raise_for_status()
        payload = r.json()
        if not isinstance(payload, dict):
            contenu = "<p>Reponse API inattendue (JSON non objet).</p>"
        elif payload.get("ok") is not True:
            err = escape(str(payload.get("error", "Erreur inconnue")))
            contenu = f"<p>L'API PHP a repondu avec une erreur : <code>{err}</code></p>"
        else:
            contenu = _format_matchs_html(payload, equipe)
    except requests.RequestException as e:
        contenu = f"<p>Erreur lors de l’appel à l’API : <code>{e!s}</code></p>"
    except ValueError:
        contenu = "<p>Erreur : la reponse de l'API PHP n'est pas un JSON valide.</p>"

    return render_template_string(PAGE, titre="Démo API → PHP", contenu=contenu)


# Point d'entree pour tests en local : python flask_app.py
if __name__ == "__main__":
    app.run(debug=True)
