################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_2                   #
# Onglet 4.6.2.1 – Voyages des dernières années                                #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from datetime import date


# 1 -- Voyages rangés par année ------------------------------------------------


def voyages_par_annee(voyages: dict, n_annees: int) -> dict[int, list[str]]:
    """
    Noms des voyages commencés lors de chacune des n dernières années.

    Les années sans voyage gardent une liste vide. Les voyages sans date de
    début, ou dont la date est mal écrite, sont ignorés.
    """

    annee_actuelle = date.today().year
    resultat = {
        annee: [] for annee in range(annee_actuelle - n_annees + 1, annee_actuelle + 1)
    }
    dates = []

    for voyage in voyages.values():
        try:
            debut = date.fromisoformat(str(voyage.get("date_debut"))[:10])
        except ValueError:
            continue
        if debut.year in resultat:
            dates.append((debut, str(voyage.get("nom") or "")))

    for debut, nom in sorted(dates):
        resultat[debut.year].append(nom)

    return resultat
