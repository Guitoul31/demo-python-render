"""
Application web Flask : demo locale, PythonAnywhere ou PaaS (Render, etc.).
Variables d'environnement optionnelles pour l'appel API vers votre PHP :
  OVH_API_BASE_URL  ex. https://votredomaine.fr/api/ (URL du script qui renvoie du JSON)
  OVH_API_TOKEN     token partage (header Authorization: Bearer ...) - a definir aussi cote PHP
"""

import os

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
    body { font-family: system-ui, sans-serif; max-width: 40rem; margin: 2rem auto; padding: 0 1rem; line-height: 1.5; }
    a { color: #2563eb; }
    code { background: #f1f5f9; padding: 0.15rem 0.35rem; border-radius: 4px; }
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
        body = r.text[:2000]  # limite d'affichage
        filtre = f"<p>Filtre equipe : <code>{equipe}</code></p>" if equipe else "<p>Aucun filtre equipe.</p>"
        contenu = f"{filtre}<p>HTTP {r.status_code}</p><pre>{body}</pre>"
    except requests.RequestException as e:
        contenu = f"<p>Erreur lors de l’appel à l’API : <code>{e!s}</code></p>"

    return render_template_string(PAGE, titre="Démo API → PHP", contenu=contenu)


# Point d'entree pour tests en local : python flask_app.py
if __name__ == "__main__":
    app.run(debug=True)
