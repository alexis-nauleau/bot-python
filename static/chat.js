// =====================================================================
//  chat.js : le comportement du widget.
//  - ouvre / ferme la fenêtre
//  - envoie le message au serveur (/api/chat)
//  - affiche la réponse au fur et à mesure qu'elle arrive
// =====================================================================

// ----- On récupère les éléments de la page par leur id -----
const bulle = document.getElementById("bulle");
const fenetre = document.getElementById("fenetre");
const boutonFermer = document.getElementById("fermer");
const boutonReset = document.getElementById("reset");
const zoneMessages = document.getElementById("messages");
const formulaire = document.getElementById("formulaire");
const champ = document.getElementById("champ");
const boutonEnvoyer = document.getElementById("envoyer");

// Identifiant unique de cette conversation, créé à l'ouverture de la page.
// Le serveur s'en sert pour garder une mémoire séparée par visiteur.
const session = crypto.randomUUID();

// true pendant que le bot répond (pour bloquer un double envoi)
let enCours = false;

// ----- Ouvrir / fermer la fenêtre -----
function basculerFenetre() {
    fenetre.hidden = !fenetre.hidden; // inverse : caché ↔ visible
    if (!fenetre.hidden) {
        champ.focus(); // place le curseur dans le champ de saisie
        // Premier message d'accueil, seulement si la conversation est vide
        if (zoneMessages.children.length === 0) {
            ajouterMessage("bot", "Bonjour 👋 Je suis l'assistant. Comment puis-je t'aider ?");
        }
    }
}
bulle.addEventListener("click", basculerFenetre);
boutonFermer.addEventListener("click", basculerFenetre);

// ----- Ajouter une bulle de message dans la zone -----
// Renvoie l'élément créé, pour pouvoir le compléter ensuite (réponse en direct).
function ajouterMessage(auteur, texte) {
    const div = document.createElement("div");
    div.className = `message ${auteur}`; // "message utilisateur" ou "message bot"
    // textContent (et pas innerHTML) : le texte est affiché tel quel,
    // jamais interprété comme du HTML → protège contre l'injection de code.
    div.textContent = texte;
    zoneMessages.appendChild(div);
    defilerEnBas();
    return div;
}

// Bulle "le bot écrit…" avec trois points animés
function ajouterIndicateurEcriture() {
    const div = document.createElement("div");
    div.className = "message bot";
    div.innerHTML = '<span class="ecrit"><span></span><span></span><span></span></span>';
    zoneMessages.appendChild(div);
    defilerEnBas();
    return div;
}

// Fait défiler la zone tout en bas (pour voir le dernier message)
function defilerEnBas() {
    zoneMessages.scrollTop = zoneMessages.scrollHeight;
}

// ----- Envoyer un message -----
// "async" : la fonction peut attendre (await) la réponse du serveur sans bloquer la page.
async function envoyer(evenement) {
    evenement.preventDefault(); // empêche le formulaire de recharger la page

    const message = champ.value.trim();
    if (message === "" || enCours) return;

    // 1. Afficher le message de l'utilisateur et vider le champ
    ajouterMessage("utilisateur", message);
    champ.value = "";
    ajusterHauteurChamp();
    enCours = true;
    boutonEnvoyer.disabled = true;

    // 2. Afficher les trois petits points en attendant la réponse
    const bulleBot = ajouterIndicateurEcriture();

    try {
        // 3. Envoyer la question au serveur Flask
        const reponse = await fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ session, message }),
        });

        // 4. Lire la réponse morceau par morceau (streaming)
        const lecteur = reponse.body.getReader();
        const decodeur = new TextDecoder(); // transforme les octets reçus en texte
        let texte = "";

        while (true) {
            const { done, value } = await lecteur.read(); // attend le morceau suivant
            if (done) break; // plus rien à lire : la réponse est complète
            texte += decodeur.decode(value, { stream: true });
            bulleBot.textContent = texte; // remplace les 3 points par le texte reçu
            defilerEnBas();
        }

        if (texte === "") {
            bulleBot.textContent = "(réponse vide)";
        }
    } catch (erreur) {
        // Le serveur Flask lui-même ne répond pas (arrêté ?)
        bulleBot.textContent = "❌ Impossible de joindre le serveur. Est-ce que python serveur.py tourne ?";
    } finally {
        // "finally" s'exécute dans tous les cas, erreur ou pas
        enCours = false;
        boutonEnvoyer.disabled = false;
        champ.focus();
    }
}
formulaire.addEventListener("submit", envoyer);

// ----- Entrée = envoyer, Maj + Entrée = retour à la ligne -----
champ.addEventListener("keydown", (evenement) => {
    if (evenement.key === "Enter" && !evenement.shiftKey) {
        envoyer(evenement);
    }
});

// ----- Le champ grandit avec le texte (jusqu'à 120 px, voir style.css) -----
function ajusterHauteurChamp() {
    champ.style.height = "auto";
    champ.style.height = `${champ.scrollHeight}px`;
}
champ.addEventListener("input", ajusterHauteurChamp);

// ----- Nouvelle conversation -----
boutonReset.addEventListener("click", async () => {
    if (enCours) return;
    await fetch("/api/reset", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session }),
    });
    zoneMessages.innerHTML = ""; // vide l'affichage
    ajouterMessage("bot", "🧹 Nouvelle conversation. Que puis-je faire pour toi ?");
});