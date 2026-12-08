# =====================================================================
#  cerveau.py : le "cerveau" du chatbot.
#  Il parle à l'IA (Ollama) et se souvient de la conversation.
#  Il ne sait RIEN de l'affichage : terminal, page web, voix ou Discord
#  pourront tous l'utiliser sans le modifier.
# =====================================================================

from collections.abc import Iterator  # type d'une fonction qui "produit" des valeurs une à une

import ollama  # la bibliothèque officielle pour parler au serveur Ollama

from config import MODELE, PROMPT_SYSTEME


class Cerveau:
    """Un chatbot avec mémoire de la conversation."""

    def __init__(self, modele: str = MODELE, prompt_systeme: str = PROMPT_SYSTEME) -> None:
        # __init__ s'exécute à la création : Cerveau()
        self.modele = modele
        self.prompt_systeme = prompt_systeme
        self.historique: list[dict[str, str]] = []  # la mémoire, remplie par reinitialiser()
        self.reinitialiser()

    def reinitialiser(self) -> None:
        """Efface la mémoire : la conversation repart de zéro."""
        # Le 1er message est toujours le prompt système (rôle "system").
        self.historique = [{"role": "system", "content": self.prompt_systeme}]

    def repondre(self, message: str) -> Iterator[str]:
        """Envoie un message à l'IA et renvoie sa réponse morceau par morceau.

        "yield" fait de cette fonction un générateur : chaque morceau de texte
        est transmis dès qu'il arrive, sans attendre la fin de la réponse.
        C'est ce qui donne l'effet "l'IA tape en direct".
        """
        # 1. On ajoute la question de l'utilisateur à la mémoire.
        self.historique.append({"role": "user", "content": message})

        # 2. On envoie TOUTE la mémoire à l'IA : c'est comme ça qu'elle
        #    "se souvient" de ce qui a été dit avant (elle n'a pas de mémoire propre).
        flux = ollama.chat(model=self.modele, messages=self.historique, stream=True)

        # 3. On transmet chaque morceau et on reconstitue la réponse complète.
        reponse_complete = ""
        for morceau in flux:
            texte = morceau["message"]["content"]
            reponse_complete += texte
            yield texte

        # 4. La réponse entière rejoint la mémoire (rôle "assistant").
        self.historique.append({"role": "assistant", "content": reponse_complete})