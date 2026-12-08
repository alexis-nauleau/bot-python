
#  Lancement :  python serveur.py   puis ouvrir http://127.0.0.1:5000

from collections.abc import Iterator

import httpx
import ollama
from flask import Flask, Response, request

from cerveau import Cerveau

# static_folder : dossier des fichiers envoyés tels quels (HTML, CSS, JS)
# static_url_path="" : ils sont accessibles à la racine (ex. /style.css)
app = Flask(__name__, static_folder="static", static_url_path="")

# Un cerveau (donc une mémoire) PAR conversation.
# La clé est un identifiant créé par le navigateur à l'ouverture de la page :
# deux onglets = deux conversations indépendantes.
cerveaux: dict[str, Cerveau] = {}


def cerveau_de(session: str) -> Cerveau:
    """Renvoie le cerveau de cette conversation (le crée s'il n'existe pas)."""
    if session not in cerveaux:
        cerveaux[session] = Cerveau()
    return cerveaux[session]


@app.get("/")
def accueil() -> Response:
    """Page d'accueil : on envoie static/index.html."""
    return app.send_static_file("index.html")


@app.post("/api/chat")
def chat() -> Response:
    """Reçoit {"session": "...", "message": "..."} et renvoie la réponse en flux."""
    donnees = request.get_json(silent=True) or {}  # le JSON envoyé par chat.js
    session = str(donnees.get("session", ""))
    message = str(donnees.get("message", "")).strip()

    if not session or not message:
        # 400 = "requête incorrecte"
        return Response("Message vide.", status=400)

    cerveau = cerveau_de(session)

    def flux() -> Iterator[str]:
        """Transmet les morceaux du cerveau, en gérant les erreurs d'Ollama."""
        try:
            yield from cerveau.repondre(message)  # = for morceau in ...: yield morceau
        except (ConnectionError, httpx.ConnectError):
            cerveau.historique.pop()  # retire la question restée sans réponse
            yield "❌ Ollama ne répond pas. Lance l'application Ollama puis réessaie."
        except ollama.ResponseError as erreur:
            cerveau.historique.pop()
            yield f"❌ Erreur Ollama : {erreur.error}"

    # Response(générateur) : Flask envoie chaque morceau dès qu'il est produit.
    return Response(flux(), mimetype="text/plain; charset=utf-8")


@app.post("/api/reset")
def reset() -> Response:
    """Efface la mémoire de la conversation (bouton 🧹 du widget)."""
    donnees = request.get_json(silent=True) or {}
    session = str(donnees.get("session", ""))
    if session in cerveaux:
        cerveaux[session].reinitialiser()
    return Response(status=204)  # 204 = "OK, rien à renvoyer"


if __name__ == "__main__":
    # debug=True : le serveur redémarre tout seul quand tu modifies un fichier .py
    app.run(debug=True)