import random
import unicodedata

import streamlit as st


# --------------------------------------------------
# 1. CONFIGURATION DE LA PAGE
# --------------------------------------------------

st.set_page_config(
    page_title="Undercover Entrepreunarial",
    page_icon="🕵️",
    layout="centered",
)


# --------------------------------------------------
# 2. BANQUE DE MOTS
# Chaque paire contient deux mots proches.
# Tu peux ajouter tes propres paires ici.
# --------------------------------------------------

PAIRES = [
    ("Actionnaire", "Associé"),
    ("Réunion", "Réunion qui aurait pu être un mail"),
    ("Stagiaire", "Esclave"),
    ("Ami", "Futur Associé"),
    ("Papa", "Love Money"),
    ("Avocat", "Psychologue"),
    ("Optimisation fiscale", "Fraude fiscale"),
    ("Paradis fiscal", "Club Med"),
    ("Pitch", "One Man Show"),
    ("Deadline", "Hier"),
    ("Client", "Roi"),
    ("Feedback", "Critique"),
    ("Mug 'Boss'", "Ego"),
]


# --------------------------------------------------
# 3. FONCTIONS
# --------------------------------------------------

def normaliser(texte):
    """Ignore la casse, les accents et les espaces superflus."""
    texte = unicodedata.normalize("NFD", texte.strip().lower())
    texte = "".join(
        lettre
        for lettre in texte
        if unicodedata.category(lettre) != "Mn"
    )
    return " ".join(texte.split())


def changer_etape(etape):
    st.session_state.etape = etape
    st.rerun()


def verifier_victoire():
    """Renvoie le nom du camp gagnant, sinon None."""
    vivants = [
        joueur
        for joueur in st.session_state.joueurs
        if joueur["vivant"]
    ]

    civils = sum(
        joueur["role"] == "Civil"
        for joueur in vivants
    )
    intrus = len(vivants) - civils

    if intrus == 0:
        return "Les civils"

    if civils <= 1:
        return "Les intrus"

    return None


def continuer_partie():
    gagnant = verifier_victoire()

    if gagnant:
        st.session_state.gagnant = gagnant
        changer_etape("fin")
    else:
        st.session_state.manche += 1
        changer_etape("discussion")


def nouvelle_partie():
    """Efface la partie et revient à la configuration."""
    for cle in list(st.session_state.keys()):
        del st.session_state[cle]
    st.rerun()


# --------------------------------------------------
# 4. MÉMOIRE DE LA PARTIE
# --------------------------------------------------

if "etape" not in st.session_state:
    st.session_state.etape = "configuration"

st.title("🕵️ Undercover Entrepreunarial")
st.caption("Créé par le pôle événementiel de l’association Sorbonne Entrepreneur")


# --------------------------------------------------
# 5. CONFIGURATION DES JOUEURS
# --------------------------------------------------

if st.session_state.etape == "configuration":

    with st.expander("📖 Comment jouer ?"):
        st.write(
            "Chaque joueur découvre secrètement son mot. "
            "À chaque manche, chacun donne un indice à voix haute "
            "sans prononcer son mot. Vous débattez, puis vous votez "
            "pour éliminer un joueur."
        )
        st.write(
            "Les civils ont le même mot. Les Undercover ont un mot "
            "proche. Mr White n'a aucun mot et doit improviser."
        )
        st.write(
            "Les civils gagnent en éliminant tous les intrus. "
            "Les intrus gagnent dès qu'ils sont au moins aussi "
            "nombreux que les civils. Mr White éliminé peut gagner "
            "seul en devinant le mot des civils."
        )

    with st.form("configuration"):
        prenoms = st.text_area(
            "Prénoms des joueurs : un par ligne",
            value="Elianor\nEmma\nLucas\nSarah\nAdam",
            height=180,
        )

        nombre_undercover = st.number_input(
            "Nombre d'Undercover",
            min_value=0,
            max_value=10,
            value=1,
            step=1,
        )

        nombre_white = st.number_input(
            "Nombre de Mr White",
            min_value=0,
            max_value=1,
            value=0,
            step=1,
        )

        lancer = st.form_submit_button("🎲 Lancer la partie")

    if lancer:
        noms = [
            nom.strip()
            for nom in prenoms.splitlines()
            if nom.strip()
        ]

        noms_normalises = [normaliser(nom) for nom in noms]
        nombre_intrus = nombre_undercover + nombre_white
        nombre_civils = len(noms) - nombre_intrus

        if len(noms) < 3:
            st.error("Il faut au moins 3 joueurs.")

        elif len(set(noms_normalises)) != len(noms):
            st.error(
                "Chaque joueur doit avoir un prénom différent. "
                "Tu peux ajouter une initiale."
            )

        elif nombre_intrus == 0:
            st.error("Ajoute au moins un Undercover ou un Mr White.")

        elif nombre_civils <= nombre_intrus:
            st.error(
                "Il faut plus de civils que d'intrus au départ. "
                "Ajoute des joueurs ou réduis le nombre d'intrus."
            )

        else:
            # Choix d'une paire et de son sens.
            paire = random.choice(PAIRES)
            mot_civil, mot_undercover = random.sample(paire, 2)

            roles = (
                ["Civil"] * nombre_civils
                + ["Undercover"] * nombre_undercover
                + ["Mr White"] * nombre_white
            )
            random.shuffle(roles)

            joueurs = []

            for nom, role in zip(noms, roles):
                if role == "Civil":
                    mot = mot_civil
                elif role == "Undercover":
                    mot = mot_undercover
                else:
                    mot = None

                joueurs.append({
                    "nom": nom,
                    "role": role,
                    "mot": mot,
                    "vivant": True,
                })

            st.session_state.joueurs = joueurs
            st.session_state.mot_civil = mot_civil
            st.session_state.mot_undercover = mot_undercover
            st.session_state.index_joueur = 0
            st.session_state.mot_visible = False
            st.session_state.manche = 1
            st.session_state.historique = []

            # Mr White ne commence pas la première manche.
            premiers = [
                joueur["nom"]
                for joueur in joueurs
                if joueur["role"] != "Mr White"
            ]
            st.session_state.premier = random.choice(premiers)

            changer_etape("distribution")


# --------------------------------------------------
# 6. DISTRIBUTION SECRÈTE DES MOTS
# --------------------------------------------------

elif st.session_state.etape == "distribution":
    index = st.session_state.index_joueur
    joueurs = st.session_state.joueurs
    joueur = joueurs[index]

    st.caption(f"Joueur {index + 1} sur {len(joueurs)}")
    st.header(f"À toi, {joueur['nom']} !")

    if not st.session_state.mot_visible:
        st.info(
            "Prends l'appareil et assure-toi que les autres "
            "ne regardent pas l'écran."
        )

        if st.button("👀 Voir mon mot"):
            st.session_state.mot_visible = True
            st.rerun()

    else:
        if joueur["role"] == "Mr White":
            st.warning("🤍 Tu es Mr White. Tu n'as aucun mot !")
            st.write(
                "Écoute les indices et essaie de te fondre "
                "parmi les autres."
            )
        else:
            st.caption("Ton mot secret")
            st.header(joueur["mot"])
            st.write(
                "Mémorise-le ! Tu ne sais pas si tu es "
                "Civil ou Undercover."
            )

        if st.button("🙈 Masquer et passer l'appareil"):
            st.session_state.mot_visible = False
            st.session_state.index_joueur += 1

            if st.session_state.index_joueur == len(joueurs):
                changer_etape("discussion")
            else:
                st.rerun()


# --------------------------------------------------
# 7. DISCUSSION ET VOTE
# --------------------------------------------------

elif st.session_state.etape == "discussion":
    st.header(f"💬 Manche {st.session_state.manche}")

    vivants = [
        joueur
        for joueur in st.session_state.joueurs
        if joueur["vivant"]
    ]

    st.subheader("Joueurs encore en jeu")
    st.write(" · ".join(joueur["nom"] for joueur in vivants))

    if st.session_state.manche == 1:
        st.info(
            f"{st.session_state.premier} commence. "
            "Continuez ensuite dans le sens des aiguilles "
            "d'une montre."
        )
    else:
        st.info(
            "Le joueur encore en jeu à gauche de la personne "
            "éliminée commence cette manche."
        )

    st.write(
        "Chacun donne un indice à voix haute, sans dire son mot. "
        "Discutez ensuite et votez à main levée."
    )

    with st.form(f"vote_{st.session_state.manche}"):
        choix = st.selectbox(
            "Qui a reçu le plus de votes ?",
            ["— Choisir —"] + [
                joueur["nom"] for joueur in vivants
            ],
        )

        confirmer = st.checkbox(
            "Le vote est terminé et ce choix est confirmé."
        )

        eliminer = st.form_submit_button("🗳️ Éliminer ce joueur")

    if eliminer:
        if choix == "— Choisir —":
            st.error("Sélectionne un joueur.")
        elif not confirmer:
            st.error("Confirme le résultat du vote.")
        else:
            for joueur in st.session_state.joueurs:
                if joueur["nom"] == choix:
                    joueur["vivant"] = False
                    st.session_state.elimine = joueur.copy()
                    st.session_state.historique.append(
                        f"Manche {st.session_state.manche} : "
                        f"{choix} — {joueur['role']}"
                    )
                    break

            changer_etape("elimination")

    if st.session_state.historique:
        with st.expander("📜 Éliminations précédentes"):
            for ligne in st.session_state.historique:
                st.write(ligne)


# --------------------------------------------------
# 8. ANNONCE DE L'ÉLIMINATION
# --------------------------------------------------

elif st.session_state.etape == "elimination":
    joueur = st.session_state.elimine

    st.header(f"🚪 {joueur['nom']} est éliminé·e")
    st.subheader(f"Son rôle : {joueur['role']}")

    if joueur["role"] == "Mr White":
        st.write(
            "Dernière chance ! Mr White doit deviner le mot "
            "exact des civils, sans aide des autres."
        )

        with st.form("devinette_white"):
            proposition = st.text_input(
                "Quel était le mot des civils ?"
            )
            verifier = st.form_submit_button(
                "Vérifier ma réponse"
            )

        if verifier:
            if not proposition.strip():
                st.error("Écris un mot avant de valider.")
            elif normaliser(proposition) == normaliser(
                st.session_state.mot_civil
            ):
                st.session_state.gagnant = (
                    f"Mr White ({joueur['nom']})"
                )
                changer_etape("fin")
            else:
                changer_etape("white_rate")

    else:
        if st.button("Continuer"):
            continuer_partie()


elif st.session_state.etape == "white_rate":
    st.warning("Ce n'était pas le bon mot. Mr White est éliminé.")

    if st.button("Continuer la partie"):
        continuer_partie()


# --------------------------------------------------
# 9. FIN DE PARTIE
# --------------------------------------------------

elif st.session_state.etape == "fin":
    st.header(f"🏆 {st.session_state.gagnant} gagnent !")

    st.subheader("Les mots secrets")
    st.write(f"**Civils :** {st.session_state.mot_civil}")
    st.write(f"**Undercover :** {st.session_state.mot_undercover}")

    st.subheader("Les rôles")

    bilan = []

    for joueur in st.session_state.joueurs:
        bilan.append({
            "Joueur": joueur["nom"],
            "Rôle": joueur["role"],
            "Mot": joueur["mot"] or "Aucun",
            "Statut": (
                "Encore en jeu"
                if joueur["vivant"]
                else "Éliminé"
            ),
        })

    st.table(bilan)

    if st.button("🔄 Nouvelle partie"):
        nouvelle_partie()

