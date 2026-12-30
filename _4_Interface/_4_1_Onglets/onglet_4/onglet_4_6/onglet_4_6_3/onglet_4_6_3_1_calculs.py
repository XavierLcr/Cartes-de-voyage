################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_3                   #
# Onglet 4.6.3.1 – Jours voyagés par mois                                      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from datetime import datetime, timedelta

from _0_Utilitaires._0_07_fonctions_voyages import date_fin_effective


# 1 -- Mois et saisons ---------------------------------------------------------


# Initiales des mois, dans l'ordre calendaire (index 0 = janvier)
NOMS_MOIS_INITIALES = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]

# Les saisons sont prises en mois entiers : décembre ouvre l'hiver, mars le
# printemps, juin l'été et septembre l'automne
SAISONS = ("hiver", "printemps", "ete", "automne")


def saison_du_mois(mois: int) -> tuple[str, int]:
    """Donne la saison d'un mois et son rang dans cette saison, de 0 à 2."""

    return SAISONS[mois % 12 // 3], mois % 3


# 2 -- Jours voyagés par mois --------------------------------------------------


def jours_voyages_par_mois(
    data,
    n_mois: int = 12,
) -> tuple[list[int], list[int], int]:
    """
    Calcule le nombre de jours voyagés par mois sur les `n_mois` derniers
    mois (mois calendaire courant inclus), à partir de `date_debut` et
    `date_fin`.

    - Un voyage sans date de début, ou dont une date est mal formatée, est
      ignoré.
    - Un voyage en cours, sans date de fin, compte jusqu'à aujourd'hui.
    - Un voyage à cheval sur plusieurs mois voit ses jours répartis sur
      chacun des mois concernés.
    - Un jour couvert par plusieurs voyages qui se chevauchent n'est
      compté qu'une seule fois.

    Renvoie (valeurs, mois_numeros, total) :
    - valeurs       : liste de n_mois entiers, du plus ancien au plus
                      récent.
    - mois_numeros  : numéro du mois (1 = janvier ... 12 = décembre).
    - total         : somme des jours voyagés sur la période.
    """

    aujourd_hui = datetime.now()

    # 1. Bornes calendaires des n_mois derniers mois
    bornes_mois: list[tuple[datetime, datetime]] = []
    mois_numeros: list[int] = []

    for i in range(n_mois - 1, -1, -1):
        mois_index = aujourd_hui.month - 1 - i
        annee = aujourd_hui.year + mois_index // 12
        mois = mois_index % 12 + 1

        debut_mois = datetime(annee, mois, 1)

        if mois == 12:
            fin_mois = datetime(annee + 1, 1, 1) - timedelta(days=1)
        else:
            fin_mois = datetime(annee, mois + 1, 1) - timedelta(days=1)

        bornes_mois.append((debut_mois, fin_mois))
        mois_numeros.append(mois)

    # 2. Collecter les intervalles valides
    intervalles: list[tuple[datetime, datetime]] = []

    for voyage in data.values():
        date_deb_str = voyage.get("date_debut")
        date_fin_str = date_fin_effective(voyage)

        if date_deb_str is None or date_fin_str is None:
            continue

        try:
            date_deb = datetime.strptime(date_deb_str, "%Y-%m-%d")
            date_fin = datetime.strptime(date_fin_str, "%Y-%m-%d")
        except ValueError:
            continue

        if date_fin < date_deb:
            date_deb, date_fin = date_fin, date_deb

        intervalles.append((date_deb, date_fin))

    # 3. Compter les jours couverts
    valeurs = [0] * n_mois

    for i, (debut_mois, fin_mois) in enumerate(bornes_mois):
        nb_jours_mois = (fin_mois - debut_mois).days + 1

        for j in range(nb_jours_mois):
            jour = debut_mois + timedelta(days=j)

            if any(deb <= jour <= fin for deb, fin in intervalles):
                valeurs[i] += 1

    total = sum(valeurs)

    return valeurs, mois_numeros, total
