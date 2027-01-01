################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires                                                               #
# 0.15 – Fonction en lien avec la date et le temps                             #
################################################################################


# 0 -- Introduction ------------------------------------------------------------


import time, math
from datetime import date, datetime, timezone
from functools import lru_cache

from PyQt6.QtCore import QDate, QLocale


# 1 -- Fonction de formatage de l'heure et de la date actuelles ----------------


def formater_temps_actuel(n: int = 0) -> str:
    """
    Retourne la date et l'heure locales actuelles selon le format demandé.

    Le format 0 affiche la date avec l'heure et les minutes, le format 1
    sépare les heures et les minutes par deux-points, et le format 2 affiche
    uniquement la date. Tout indice inconnu utilise le format 0.
    """
    formats = {
        0: "%d-%m-%Y %Hh%M",
        1: "%Y-%m-%d %H:%M",
        2: "%Y-%m-%d",
    }
    return time.strftime(formats.get(n, formats[0]), time.localtime())


# 2 -- Fonction faisant n pauses par minute ------------------------------------


def sleep_n_fois(n: float, time_ref: float | None):
    """
    Effectue une pause pour compléter l'intervalle de 60/n secondes.

    Le temps déjà écoulé depuis ``time_ref`` est déduit de l'attente. Si aucune
    référence n'est fournie, l'instant actuel est utilisé.
    """

    # Si pas de temps de référence, on prend l'instant actuel
    if time_ref is None:
        time_ref = time.time()

    # Attente, sans durée négative si l'intervalle est déjà écoulé.
    time.sleep(
        max(
            0,
            60 / n - (time.time() - time_ref),
        )
    )


# 3 -- Fonction de mise en forme selon les événements --------------------------


## 3.1 -- Thème lié à des événements type saison, nouvent an, Noël, ... --------


def periode_particuliere(periodes: dict) -> dict:
    """
    Retourne la configuration de la période particulière du jour.

    Un jour ordinaire, cette configuration est vide.
    """

    aujourdhui = date.today()
    mois_actuel = aujourdhui.month
    jour_actuel = aujourdhui.day

    # Parcourir les périodes pour trouver la bonne
    for details in periodes.values():
        if "dates" in details:
            for plage in details["dates"]:
                debut_jour = plage.get("debut", {}).get("jour", 1)
                debut_mois = plage.get("debut", {}).get("mois", 1)
                fin_jour = plage.get("fin", {}).get("jour", 31)
                fin_mois = plage.get("fin", {}).get("mois", 12)

                if (
                    # Vérification que la date est supérieure à celle de début
                    mois_actuel > debut_mois
                    or (mois_actuel == debut_mois and jour_actuel >= debut_jour)
                ) and (
                    # Vérification que la date est inférieure à celle de fin
                    mois_actuel < fin_mois
                    or (mois_actuel == fin_mois and jour_actuel <= fin_jour)
                ):

                    return details["config"]

    return {}


## 3.2 -- Vérifie si un jour est lié à l'armée ---------------------------------


def est_jour_militaire(date_jour: date | None = None) -> bool:
    """
    Indique si la date correspond à une journée militaire ou commémorative
    importante en France.

    Si aucune date n'est fournie, utilise la date du jour.
    """

    if date_jour is None:
        date_jour = date.today()

    jours_militaires = {
        (5, 8),  # 8 mai
        (6, 18),  # 18 juin
        (7, 14),  # 14 juillet
        (11, 11),  # 11 novembre
    }

    return (date_jour.month, date_jour.day) in jours_militaires


# 4 -- Position du soleil ------------------------------------------------------


# Lieu dont on suit le soleil, et son décalage avec UTC en heure d'hiver
LATITUDE_REFERENCE = 50.63
LONGITUDE_REFERENCE = 5.57
FUSEAU_REFERENCE = 1


def position_soleil(
    instant: datetime | None = None,
    latitude: float | None = None,
    longitude: float | None = None,
) -> tuple[float, float]:
    """
    Retourne la hauteur du soleil et son angle horaire, en degrés.

    La hauteur est négative quand le soleil est couché. L'angle horaire vaut 0
    à midi solaire : il est négatif le matin et positif l'après-midi.

    Sans longitude, le lieu de référence est décalé selon le fuseau horaire de
    l'ordinateur : en voyage, il fait donc jour à midi où que l'on soit.
    """

    if instant is None:
        instant = datetime.now()
    if latitude is None:
        latitude = LATITUDE_REFERENCE
    if longitude is None:
        fuseau = -time.timezone / 3600
        longitude = LONGITUDE_REFERENCE + 15 * (fuseau - FUSEAU_REFERENCE)

    # Le passage par UTC gère l'heure d'été et l'heure d'hiver
    instant = instant.astimezone(timezone.utc)
    minutes = instant.hour * 60 + instant.minute + instant.second / 60

    # Position dans l'année, en radians
    jours = instant.timetuple().tm_yday - 1 + (minutes / 60 - 12) / 24
    gamma = 2 * math.pi / 365 * jours

    # Écart entre l'heure solaire et l'heure des montres, en minutes
    equation_temps = 229.18 * (
        0.000075
        + 0.001868 * math.cos(gamma)
        - 0.032077 * math.sin(gamma)
        - 0.014615 * math.cos(2 * gamma)
        - 0.040849 * math.sin(2 * gamma)
    )

    # Déclinaison : c'est elle qui fait les saisons
    declinaison = (
        0.006918
        - 0.399912 * math.cos(gamma)
        + 0.070257 * math.sin(gamma)
        - 0.006758 * math.cos(2 * gamma)
        + 0.000907 * math.sin(2 * gamma)
        - 0.002697 * math.cos(3 * gamma)
        + 0.001480 * math.sin(3 * gamma)
    )

    minutes_solaires = minutes + equation_temps + 4 * longitude
    angle_horaire = (minutes_solaires / 4) % 360 - 180

    latitude = math.radians(latitude)
    sinus_hauteur = math.sin(latitude) * math.sin(declinaison) + math.cos(
        latitude
    ) * math.cos(declinaison) * math.cos(math.radians(angle_horaire))

    return math.degrees(math.asin(max(-1, min(1, sinus_hauteur)))), angle_horaire


# 5 -- Moments de la journée ---------------------------------------------------


## 5.1 -- Transition douce entre deux bornes -----------------------------------


def _lisser(debut: float, fin: float, x: float) -> float:
    """Passe en douceur de 0 à 1 quand x va de debut à fin."""

    t = max(0.0, min(1.0, (x - debut) / (fin - debut)))
    return t * t * (3 - 2 * t)


## 5.2 -- Répartition entre nuit, aube, jour et crépuscule ---------------------


def poids_moments(
    instant: datetime | None = None,
    latitude: float | None = None,
    longitude: float | None = None,
) -> dict:
    """
    Retourne la part de chaque moment de la journée (0-1, somme = 1).

    Clés : 'nuit', 'aube', 'jour' et 'crepuscule'. Les parts suivent la hauteur
    du soleil, et changent donc sans à-coup au fil des minutes :
        - sous -8°    : nuit complète ;
        - vers -1°    : soleil à l'horizon, aube ou crépuscule ;
        - au-delà de 6° : plein jour.

    Près des pôles, le soleil peut rester bas ou couché toute la journée :
    l'aube se fond alors dans le crépuscule autour de midi et de minuit.
    """

    hauteur, angle_horaire = position_soleil(
        instant=instant, latitude=latitude, longitude=longitude
    )

    clarte = _lisser(-8, -1, hauteur)
    jour = _lisser(-1, 6, hauteur)
    horizon = clarte - jour

    # Part du matin : 1 avant midi, 0 après, mélange pendant deux heures
    matin = _lisser(-0.26, 0.26, -math.sin(math.radians(angle_horaire)))

    return {
        "nuit": 1 - clarte,
        "aube": horizon * matin,
        "jour": jour,
        "crepuscule": horizon * (1 - matin),
    }


# 6 -- Dates dans la langue de l'application -----------------------------------


# Langues que Qt n'écrit pas comme l'application
CODES_LANGUES = {
    "indonésien": "id",
    "kurde": "ku",
    "mandarin standard": "zh",
    "mongol": "mn",
    "norvégien": "nb",
    "ouzbek": "uz",
    "serbo-croate": "sr_Latn",
    "tibétain": "bo",
    "turkmène": "tk",
}


@lru_cache(maxsize=1)
def _langues_connues() -> dict[str, QLocale]:
    """Langues dont Qt connaît les noms de mois, rangées par nom natif."""

    langues = {}
    for locale in QLocale.matchingLocales(
        QLocale.Language.AnyLanguage,
        QLocale.Script.AnyScript,
        QLocale.Country.AnyCountry,
    ):
        langues.setdefault(locale.nativeLanguageName().casefold(), locale)
    return langues


def _locale_de_la_langue(langue: str, nom_natif: str) -> QLocale | None:
    """
    Donne les règles d'écriture d'une langue, ou None si Qt ne la connaît pas.

    langue : nom français de la langue ; nom_natif : son nom dans cette langue.
    """

    if langue in CODES_LANGUES:
        return QLocale(CODES_LANGUES[langue])
    if langue == "français":
        return QLocale("fr")
    return _langues_connues().get(nom_natif.casefold())


def nom_du_mois(
    mois: int, langue: str, nom_natif: str = "", abrege: bool = False
) -> str:
    """
    Donne le nom d'un mois dans une langue, avec sa majuscule.

    mois : de 1 à 12 ; langue : nom français de la langue ; nom_natif : nom de
    la langue dans cette langue ; abrege : pour son nom court. Un mois dont le
    nom n'est pas connu, en latin par exemple, est donné par son numéro.
    """

    forme = QLocale.FormatType.ShortFormat if abrege else QLocale.FormatType.LongFormat
    locale = _locale_de_la_langue(langue, nom_natif)
    nom = locale.standaloneMonthName(mois, forme) if locale else ""
    return nom[:1].title() + nom[1:] if nom else f"{mois:02d}"


def date_en_lettres(jour: date, langue: str, nom_natif: str = "") -> str:
    """
    Écrit une date dans une langue, avec le jour de la semaine et le mois.

    langue et nom_natif : comme pour ``nom_du_mois``. Dans une langue inconnue, la
    date est écrite en chiffres.
    """

    locale = _locale_de_la_langue(langue, nom_natif)
    if locale is None:
        return f"{jour:%d/%m/%Y}"
    return locale.toString(
        QDate(jour.year, jour.month, jour.day), QLocale.FormatType.LongFormat
    )


# 7 -- Périodes et durées ------------------------------------------------------


# Les fonctions de cette partie reçoivent l'écriture des dates de la langue, tirée de
# ``constantes.ecriture_des_dates``.


def periode_en_lettres(
    debut: date, fin: date, ecriture: dict, langue: str, nom_natif: str = ""
) -> str:
    """
    Écrit une période sans répéter ce qui ne change pas : « 3–12 mars 2021 ».

    langue et nom_natif : comme pour ``nom_du_mois``. Dans une langue inconnue, les
    dates sont écrites en chiffres.
    """

    locale = _locale_de_la_langue(langue, nom_natif)
    if locale is None or "periode" not in ecriture:
        dates = [f"{jour:%d/%m/%Y}" for jour in (debut, fin)]
        return dates[0] if debut == fin else " – ".join(dates)

    if debut == fin:
        formats = [ecriture["jour"]]
    elif debut.year != fin.year:
        formats = ecriture["periode"]["annee"]
    elif debut.month != fin.month:
        formats = ecriture["periode"]["mois"]
    else:
        formats = ecriture["periode"]["jour"]

    return "".join(
        locale.toString(QDate(jour.year, jour.month, jour.day), modele)
        for jour, modele in zip((debut, fin), formats)
    )


def duree_ecoulee(debut: date, jour: date) -> tuple[str, int]:
    """
    Compte le temps passé depuis une date : années entières, sinon mois, sinon jours.

    Renvoie l'unité (« annees », « mois » ou « jours ») et le nombre.
    """

    mois = 12 * (jour.year - debut.year) + jour.month - debut.month
    mois -= jour.day < debut.day

    if mois >= 12:
        return "annees", mois // 12
    if mois >= 1:
        return "mois", mois
    return "jours", (jour - debut).days


def _ecrire_duree(
    debut: date, fin: date, formules: dict, langue: str, nom_natif: str
) -> str:
    """Écrit la durée entre deux dates, selon les formules de la langue."""

    unite, nombre = duree_ecoulee(debut, fin)
    formules = formules.get(unite)
    if formules is None:
        return ""

    formule = formules["autres"]
    for exception, nombres in formules.get("exceptions", {}).items():
        if nombre in nombres:
            formule = exception

    # Certaines langues ont leurs propres chiffres
    locale = _locale_de_la_langue(langue, nom_natif)
    texte = formule.format(n=locale.toString(nombre) if locale else nombre)
    return texte[:1].title() + texte[1:]


def il_y_a(
    debut: date, jour: date, ecriture: dict, langue: str, nom_natif: str = ""
) -> str:
    """Écrit le temps passé depuis une date : « Il y a 2 ans »."""

    formules = ecriture.get("il_y_a", {})
    return _ecrire_duree(debut, jour, formules, langue, nom_natif) or str(debut.year)


def dans(
    debut: date, jour: date, ecriture: dict, langue: str, nom_natif: str = ""
) -> str:
    """Écrit le temps qui reste avant une date : « Dans 12 jours »."""

    formules = ecriture.get("dans", {})
    return _ecrire_duree(jour, debut, formules, langue, nom_natif) or str(debut.year)
