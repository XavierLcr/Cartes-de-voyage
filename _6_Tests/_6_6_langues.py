################################################################################
# Projet de cartes de voyage                                                   #
# _6_Tests                                                                     #
# 6.6 – L'interface dans toutes les langues                                    #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import pytest

import constantes

pytestmark = pytest.mark.usefixtures("sans_erreur")


# 1 -- Langues -----------------------------------------------------------------


@pytest.mark.parametrize("langue", constantes.liste_langues)
def test_langue(camille, qtbot, langue):
    """
    Les textes changent, et la barre du haut tient dans la plus petite fenêtre.

    Une page différente est dessinée à chaque langue.
    """

    camille.set_langue_interface(langue)
    pages = camille.liste_onglets
    pages.setCurrentIndex(constantes.liste_langues.index(langue) % pages.count())
    qtbot.wait(10)
    assert not camille.grab().isNull()

    titres = [pages.tabText(i) for i in range(pages.count())]
    assert all(titres) and len(set(titres)) == len(titres)

    assert camille.minimumSizeHint().width() <= 1000
    assert pages.plaques.geometry().right() <= pages.etiquette.geometry().left()
    assert pages.plaques.mesures()[0] >= 9  # police, en pixels
