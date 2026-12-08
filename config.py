# Le modèle Ollama utilisé (il doit avoir été téléchargé avec "ollama pull").
MODELE = "gemma3:4b"

PROMPT_SYSTEME = (
    "Tu es un assistant sympathique et concis. "
    "Tu réponds toujours en français, en quelques phrases maximum, "
    "sauf si l'utilisateur demande plus de détails."
)