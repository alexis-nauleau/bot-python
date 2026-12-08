# =====================================================================
#  main.py : interface TERMINAL du chatbot.
#  Lancement :  python main.py
#  Elle ne fait que lire ce que tu tapes et afficher ce que le cerveau répond.
# =====================================================================

import httpx  # la bibliothèque réseau utilisée en coulisse par ollama
import ollama

from cerveau import Cerveau
from config import MODELE


def main() -> None:
    cerveau = Cerveau()

    print(f"🤖 Chatbot prêt (modèle : {MODELE})")
    print("   Commandes : /reset = nouvelle conversation, /quitter = sortir\n")

    # Boucle infinie : on discute jusqu'à ce que l'utilisateur tape /quitter.
    while True:
        message = input("Toi : ").strip()  # strip() retire les espaces en trop

        if message == "":
            continue  # message vide : on redemande sans rien envoyer

        if message == "/quitter":
            print("À bientôt 👋")
            break  # sort de la boucle → fin du programme

        if message == "/reset":
            cerveau.reinitialiser()
            print("🧹 Mémoire effacée, nouvelle conversation.\n")
            continue

        print("Bot : ", end="", flush=True)
        try:
            # On affiche chaque morceau dès qu'il arrive.
            # end="" : pas de retour à la ligne ; flush=True : affichage immédiat.
            for morceau in cerveau.repondre(message):
                print(morceau, end="", flush=True)
            print("\n")
        except (ConnectionError, httpx.ConnectError):
            # Le serveur Ollama ne répond pas (application fermée).
            # Selon le cas, ollama signale l'erreur sous l'un de ces deux noms.
            print("\n❌ Ollama ne répond pas. Lance l'application Ollama puis réessaie.\n")
            cerveau.historique.pop()  # retire la question restée sans réponse
        except ollama.ResponseError as erreur:
            # Ollama répond, mais refuse (ex. : modèle pas téléchargé).
            print(f"\n❌ Erreur Ollama : {erreur.error}")
            print(f"   As-tu fait : ollama pull {MODELE} ?\n")
            cerveau.historique.pop()


# Ce bloc ne s'exécute que si on lance CE fichier directement (python main.py),
# pas si un autre fichier fait "import main".
if __name__ == "__main__":
    main()