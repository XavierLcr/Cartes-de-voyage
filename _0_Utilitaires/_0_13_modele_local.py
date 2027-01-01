################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires                                                               #
# 0.13 – Modèle de langage appelé en local                                     #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import json
import requests


# 1 -- Classe permettant d'appeler un petit LLM --------------------------------


class LLMClient:
    """
    Client générique pour communiquer avec un LLM local via Ollama.

    Exemple :
        llm = LLMClient(model="qwen3:4b")

        llm.set_data({
            "voyages": voyages
        })

        llm.set_prompt(
            "Décris le profil de voyageur à partir des données."
        )

        resultat = llm.generate()
    """

    def __init__(
        self,
        model="qwen3:4b",
        url="http://localhost:11434/api/generate",
        timeout=300,
        temperature=0.7,
        contexte=8192,
        longueur_max=None,
    ):
        """
        Configure le modèle, l'endpoint HTTP et les paramètres de génération.

        longueur_max : nombre de jetons après lequel la réponse est coupée. Sans
        elle, un petit modèle qui se répète écrit pendant des heures.
        """
        self.model = model
        self.url = url
        self.timeout = timeout
        self.langue = "français"
        self.temperature = temperature
        self.contexte = contexte
        self.longueur_max = longueur_max

        self.data = None
        self.prompt = None

    # 1.1 -- Configuration -----------------------------------------------------

    def set_data(self, data):
        """
        Définit les données envoyées au modèle.

        Peut être :
        - dict
        - liste
        - texte
        """
        self.data = data

    def set_prompt(self, prompt):
        """
        Définit l'instruction donnée au modèle.
        """
        self.prompt = prompt

    def set_langue(self, langue):
        """
        Change la langue utilisée.
        """
        self.langue = langue

    # 1.2 -- Génération --------------------------------------------------------

    def creer_prompt_profil(self):
        """Complète le prompt courant avec la langue et les données disponibles."""

        contenu = self.prompt

        # Ajout de la langue
        contenu += (
            "\n\n"
            f"Langue de production du texte : {self.langue}. "
            "Utilise l'anglais si tu ne connais pas celle-ci."
        )

        if self.data is not None:
            # Un texte est transmis tel quel : le JSON écrirait ses sauts de ligne
            # en toutes lettres.
            donnees = (
                self.data
                if isinstance(self.data, str)
                else json.dumps(self.data, ensure_ascii=False, indent=2)
            )
            contenu += (
                "\n\n"
                "Voici les données du voyageur à analyser :\n"
                "----- DÉBUT DES DONNÉES -----\n"
                f"{donnees}\n"
                "----- FIN DES DONNÉES -----\n\n"
                "Base ton analyse du profil du voyageur uniquement sur ces données."
            )

        # Le prompt complété est réaffecté pour être utilisé par generate().
        self.prompt = contenu

    def generate(self, reflexion=False):
        """
        Génère une réponse du LLM.

        Retourne :
            str : texte généré

        Lève :
            RuntimeError en cas d'erreur.
        """

        if self.prompt is None:
            raise RuntimeError("Aucun prompt défini.")

        options = {"num_ctx": self.contexte, "temperature": self.temperature}
        if self.longueur_max is not None:
            options["num_predict"] = self.longueur_max

        payload = {
            "model": self.model,
            "prompt": self.prompt,
            "stream": False,
            "think": reflexion,
            "options": options,
        }

        try:
            response = requests.post(self.url, json=payload, timeout=self.timeout)

        except requests.exceptions.ConnectionError:
            raise RuntimeError(
                "Impossible de contacter Ollama. " "Vérifiez qu'il est lancé."
            )

        except requests.exceptions.Timeout:
            raise RuntimeError("Le modèle a mis trop de temps à répondre.")

        if response.status_code != 200:
            raise RuntimeError(f"Erreur Ollama : {response.text}")

        resultat = response.json()

        return resultat.get("response", "")


# 2 -- Fonction de tests des disponibilités d'Ollama ---------------------------


def tester_ollama(url="http://localhost:11434"):
    """
    Teste la présence d'Ollama et récupère les modèles disponibles.

    Retourne :
        {
            "disponible": True/False,
            "modeles": [...],
            "erreur": "..."
        }
    """

    resultat = {"disponible": False, "modeles": [], "erreur": None}

    try:
        # Test du serveur Ollama
        reponse = requests.get(f"{url}/api/tags", timeout=3)

        if reponse.status_code != 200:
            resultat["erreur"] = f"Ollama répond avec le code {reponse.status_code}"
            return resultat

        donnees = reponse.json()

        resultat["disponible"] = True

        # Extraction des modèles
        resultat["modeles"] = [modele["name"] for modele in donnees.get("models", [])]

    except requests.exceptions.ConnectionError:
        resultat["erreur"] = "Ollama n'est pas lancé"

    except requests.exceptions.Timeout:
        resultat["erreur"] = "Ollama ne répond pas"

    except Exception as e:
        resultat["erreur"] = str(e)

    return resultat
