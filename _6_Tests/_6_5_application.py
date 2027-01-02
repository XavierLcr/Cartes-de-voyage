################################################################################
# Projet de cartes de voyage                                                   #
# _6_Tests                                                                     #
# 6.5 – L'application, utilisée comme à la souris                              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import copy
from datetime import date, timedelta
from itertools import combinations

import numpy as np
import pytest
import yaml
from PyQt6.QtCore import QDate, QEvent, QPoint, QPointF, QRectF, Qt
from PyQt6.QtGui import QImage, QMouseEvent, QPainter, QPixmap
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QComboBox, QFileDialog

import constantes
from _0_Utilitaires._0_13_modele_local import LLMClient
from _0_Utilitaires._0_18_liste_deroulante import ROLE_MENTION
from _3_Calculs._3_6_coloriage import COLORIAGES
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_03_ajout_voyage import CreerVoyage
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_08_arbre_cartes import (
    ROLE_CONTENU,
    ROLE_IDENTIFIANT,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_01_dessin import couleurs_onglet
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_07_souvenir import NoteEtoiles
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_1_calculs import Trait
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_2_reco_par_pays import (
    CarteRecommandationPays,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_4_reco_simple import (
    CarteRecommandationSimple,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_1_calculs import Sejour
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_2_cadre import (
    Cadre,
    Images,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_6_sol import Panneau, Sol
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_nombre_voyages import (
    NombreVoyagesAnnu,
)
from _4_Interface._4_3_Dessins._4_3_8_Fetes._4_3_8_1_objets_pendus import (
    OBJETS,
    dessiner_objet_pendu,
)
from _4_Interface._4_1_Onglets.onglet_param_profil.onglet_param_profil import (
    LANGUES_APPROXIMATIVES,
)
from _5_Application._5_1_gestion_sauvegarde import lire_sauvegarde
from conftest import choisir_profil

# Aucun de ces tests ne doit noter ou montrer une erreur
pytestmark = pytest.mark.usefixtures("sans_erreur")

PAGES = (
    "onglet_cartes",
    "onglet_voyages",
    "onglet_statistiques",
    "onglet_param_profil",
    "onglet_informations",
)
STATISTIQUES = (
    "btn_tableau_de_bord",
    "btn_continents",
    "btn_top_pays",
    "btn_recommandations",
    "btn_pays_souvent_visites",
    "btn_calendrier",
    "btn_portrait_IA",
)


def cliquer(widget, position=None):
    """Clique avec le bouton gauche, au centre par défaut."""

    QTest.mouseClick(
        widget, Qt.MouseButton.LeftButton, pos=position or widget.rect().center()
    )


def survoler(widget, position: QPointF):
    """Passe la souris sur un point, sans cliquer."""

    aucun = Qt.MouseButton.NoButton
    QApplication.sendEvent(
        widget,
        QMouseEvent(
            QEvent.Type.MouseMove,
            position,
            widget.mapToGlobal(position),
            aucun,
            aucun,
            Qt.KeyboardModifier.NoModifier,
        ),
    )


def lire_disque(application) -> dict:
    """Profils réellement enregistrés dans le fichier."""

    return lire_sauvegarde(application.sauvegarde.chemin_fichier)


# 1 -- Ouverture ---------------------------------------------------------------


def test_ouverture(application, profils):
    """L'application s'ouvre sur les cartes, sans profil choisi."""

    noms = [
        application.nom_individu.itemText(i)
        for i in range(application.nom_individu.count())
    ]
    assert noms == sorted(profils)
    assert application.nom_individu.currentText() == ""
    assert application.liste_onglets.currentWidget() is application.onglet_cartes


def test_premiere_utilisation(ouvrir_application):
    """Sans aucun profil, l'application s'ouvre sur le mode d'emploi."""

    neuve = ouvrir_application({})
    pages = neuve.liste_onglets
    assert pages.currentWidget() is neuve.onglet_informations
    assert not pages.isTabVisible(pages.indexOf(neuve.onglet_statistiques))


# 2 -- Affichage ---------------------------------------------------------------


@pytest.mark.parametrize("apparence", ["clair", "sombre", "thème des cartes"])
@pytest.mark.parametrize("page", PAGES)
def test_pages(camille, qtbot, page, apparence):
    """Chaque page se dessine sans erreur, dans chaque apparence."""

    camille.onglet_cartes.utiliser_theme.setChecked(apparence.startswith("thème"))
    camille.set_style(theme_application=apparence != "sombre")
    camille.liste_onglets.setCurrentWidget(getattr(camille, page))
    qtbot.wait(60)

    image = camille.grab().toImage()
    points = {
        image.pixel(x, y)
        for x in range(0, image.width(), 25)
        for y in range(0, image.height(), 25)
    }
    assert len(points) > 5, "La page est vide"


@pytest.mark.parametrize("bouton", STATISTIQUES)
def test_statistiques(camille, qtbot, bouton):
    """Chaque page de statistiques s'ouvre avec son billet et se dessine."""

    camille.liste_onglets.setCurrentWidget(camille.onglet_statistiques)
    billet = getattr(camille.onglet_statistiques, bouton)
    cliquer(billet)
    assert billet.isChecked()
    qtbot.wait(150)
    assert not camille.grab().isNull()


def test_souvenir_du_jour(camille):
    """La boule à neige montre un voyage du profil, et suit la langue."""

    camille.liste_onglets.setCurrentWidget(camille.onglet_statistiques)
    cliquer(camille.onglet_statistiques.btn_tableau_de_bord)
    carte = camille.onglet_statistiques.tableau_de_bord.souvenir_du_jour
    noms = {voyage["nom"] for voyage in carte.voyages.values()}
    assert carte.souvenir.nom in noms
    assert "Maison de Nantes" not in noms  # un lieu de vie n'est pas un souvenir

    # La carte est seule modifiée, puis remise en état pour les autres tests.
    textes, voyages = carte.textes, carte.voyages
    carte.set_langue("japonais")
    assert carte.textes[0] != textes[0]
    carte.set_langue("français")
    assert carte.textes == textes

    # Sans voyage, l'ancien pays disparaît derrière la neige soulevée.
    for nouveaux, attendu in (({}, ""), (voyages, textes[0])):
        carte.set_voyages(nouveaux)
        carte._anim.setCurrentTime(carte._anim.duration())
        assert carte.textes[0] == attendu
        assert not carte.grab().isNull()


def test_listes_deroulantes(camille):
    """La police des listes est en points : en pixels, Windows 11 alerte."""

    listes = camille.findChildren(QComboBox)
    assert len(listes) > 5
    for liste in listes:
        liste.ensurePolished()
        assert liste.font().pointSizeF() > 0, liste.objectName() or type(liste)


def test_volets_par_la_tranche(qtbot):
    """Un volet qui bascule reste assez épais pour que Qt trace son texte."""

    carte = CarteRecommandationPays(lambda clef: clef, "Islande", "", ["Reykjavik"])
    qtbot.addWidget(carte)
    carte.resize(600, carte.height())
    for milliemes in range(480, 521, 2):
        carte._temps = milliemes / 1000 * carte.DUREE_BASCULE
        carte.grab()


@pytest.mark.parametrize("par_pays", (True, False))
def test_icones_des_suggestions(qtbot, par_pays):
    """Les icônes gardent leur place, s'allument ou laissent un vide."""

    def dessiner(*traits):
        if par_pays:
            carte = CarteRecommandationPays(
                lambda clef: clef, "Islande", "", [""], animer=False, traits=[traits]
            )
        else:
            carte = CarteRecommandationSimple(1, "Islande", "", "", traits=traits)
        qtbot.addWidget(carte)
        carte.resize(600 if par_pays else 210, carte.minimumHeight())
        image = carte.grab().toImage().convertToFormat(QImage.Format.Format_RGB32)
        octets = image.constBits().asstring(image.sizeInBytes())
        return np.frombuffer(octets, np.uint8).reshape(image.height(), -1, 4)

    vide, mer = Trait("climat", None, False), Trait("mer", True, True)
    fond = dessiner(vide, vide)
    allumee, eteinte = dessiner(vide, mer), dessiner(
        vide, mer._replace(en_couleurs=False)
    )
    ailleurs = dessiner(mer, vide)

    def colonnes(image):
        """Colonnes où l'image diffère de celle sans icône."""
        return set(np.flatnonzero((image != fond).any(axis=(0, 2))))

    assert colonnes(allumee) and colonnes(eteinte) <= colonnes(allumee)
    assert min(colonnes(allumee)) > max(colonnes(ailleurs))
    # L'icône éteinte est grise ou beige, sans le bleu de la mer
    place = sorted(colonnes(allumee))
    bleus = [
        (image[:, place, 0].astype(int) - image[:, place, 2]).max()
        for image in (allumee, eteinte)
    ]
    assert bleus[0] > bleus[1] + 40


def test_colonne_de_la_saison(qtbot):
    """Dans un tableau, la saison a sa colonne, entre la voie et les icônes."""

    mer, ete = Trait("mer", True, True), Trait("saison", "ete", True)

    def creer(*traits):
        carte = CarteRecommandationPays(
            lambda clef: clef, "Islande", "", [""], animer=False, traits=[traits]
        )
        qtbot.addWidget(carte)
        carte.resize(660, carte.height())
        return carte, carte._colonnes(QRectF(0, 0, 520, 30))

    carte, colonnes = creer(mer, ete)
    assert (carte.saisons, carte.traits) == ([[ete]], [[mer]])
    for gauche, droite in (("region", "voie"), ("voie", "quand"), ("quand", "traits")):
        assert colonnes[gauche].right() <= colonnes[droite].left()
    carte.grab()

    # Sans saison connue, la colonne disparaît
    assert creer(mer)[1]["quand"].isEmpty()


def test_noms_qui_defilent(qtbot):
    """Un nom trop long défile quand on voit le tableau ; les autres ne bougent pas."""

    regions = ["Rabat - Salé - Zemmour - Zaer et ses environs", "Oslo"]
    carte = CarteRecommandationPays(
        lambda clef: clef, "Maroc", "", regions, animer=False
    )
    qtbot.addWidget(carte)
    carte.resize(560, carte.height())
    assert carte._noms_trop_longs() == [0]

    def noms(temps):
        """Image de chaque nom de région à un moment du défilement."""
        carte._temps_noms = temps
        zones = (carte._colonnes(carte._rect_ligne(i))["region"] for i in (0, 1))
        return [carte.grab(zone.toAlignedRect()).toImage() for zone in zones]

    arret, avance = noms(0), noms(carte.PAUSE_NOM + 2_000)
    tour = (carte._longueur_nom(0) + carte.ESPACE_NOM) / carte.VITESSE_NOM
    assert noms(carte.PAUSE_NOM) == arret == noms(carte.PAUSE_NOM + tour + 10)
    assert avance[0] != arret[0] and avance[1] == arret[1]

    # La minuterie ne tourne que si le tableau est visible
    carte._minuterie_noms.stop()
    carte.show()
    qtbot.waitUntil(carte._minuterie_noms.isActive)
    carte.hide()
    qtbot.waitUntil(lambda: not carte._minuterie_noms.isActive())

    # Assez de place : plus rien ne défile
    carte.resize(1_200, carte.height())
    assert carte._noms_trop_longs() == []


def test_panneaux_qui_poussent(camille):
    """Un panneau de lieu de vie n'apparaît qu'une fois son texte traçable."""

    images = Images(
        camille.onglet_statistiques.tableau_de_bord.souvenir_du_jour._PALETTE
    )
    cadre = Cadre(QRectF(0, 0, 900, 427), 0, 365)
    image = QPixmap(900, 427)
    image.fill(Qt.GlobalColor.white)
    vide = image.toImage()
    sejour = Sejour(None, None, "Angers", 0)
    for centiemes in range(0, 21):
        painter = QPainter(image)
        panneau = Panneau(200, 150, 0, centiemes / 100)
        Sol.dessiner_panneaux(painter, cadre, images, {sejour: panneau})
        painter.end()
    assert image.toImage() != vide


def test_arrivee_des_panneaux(camille, qtbot):
    """Les panneaux du tableau de bord arrivent un par un ; un clic lance la suite."""

    def progressions() -> list[float]:
        return [panneau._progression for panneau in arrivee.panneaux]

    camille.liste_onglets.setCurrentWidget(camille.onglet_statistiques)
    page = camille.onglet_statistiques.tableau_de_bord
    arrivee = page.arrivee
    cliquer(camille.onglet_statistiques.btn_tableau_de_bord)
    debuts = progressions()
    assert arrivee.isVisible() and len(arrivee.suite) == 4

    qtbot.waitUntil(lambda: progressions()[0] > 0.1, timeout=5000)
    assert progressions()[1:] == debuts[1:]

    cliquer(page.n_jours_voyages)
    assert arrivee.suite == []
    qtbot.waitUntil(lambda: progressions() == [1.0] * 4, timeout=9000)
    qtbot.waitUntil(lambda: not arrivee.isVisible(), timeout=3000)


def test_decor_du_souvenir(camille):
    """Le décor de la boule à neige change avec la saison et avec l'heure."""

    carte = camille.onglet_statistiques.tableau_de_bord.souvenir_du_jour
    jour, palette = carte.jour, carte._PALETTE
    moments = dict.fromkeys(palette, 0.0)

    vues = []
    for mois, moment in ((1, "jour"), (4, "aube"), (7, "nuit"), (10, "crepuscule")):
        carte.jour = date(2026, mois, 15)
        carte._PALETTE = moments | {moment: 1.0}
        carte._images.clear()
        image = QPixmap(carte.size())
        carte.render(image)
        vues.append(image.toImage())
    carte.jour, carte._PALETTE = jour, palette
    carte._images.clear()

    assert not any(a == b for a, b in combinations(vues, 2))


@pytest.mark.parametrize(
    "reponses, contenu",
    [
        (["", " \n", "Vous aimez la mer."], ("portrait", "Vous aimez la mer.")),
        (["", "", ""], ("message", "probleme_label_4_7_vide")),
    ],
)
def test_portrait(camille, qtbot, monkeypatch, journal_vide, reponses, contenu):
    """Un modèle qui n'écrit rien est relancé, puis l'onglet le dit."""

    reponses = list(reponses)
    monkeypatch.setattr(LLMClient, "generate", lambda self: reponses.pop(0))
    onglet = camille.onglet_statistiques.portrait_IA
    monkeypatch.setattr(onglet, "fonction_traduction", lambda clef, **_: clef)

    onglet.creer_descriptif()
    qtbot.waitUntil(lambda: onglet.thread_profil is None, timeout=5000)

    assert onglet.scene._contenu[:2] == contenu
    assert reponses == []
    assert ("Portrait vide" in journal_vide()) == (contenu[0] == "message")


@pytest.mark.parametrize("fete", ("feu d'artifice", "père Noël"))
def test_port_les_jours_de_fete(qtbot, fete):
    """Le ciel du port, la nuit, s'anime au Nouvel An et à Noël."""

    port = NombreVoyagesAnnu(lambda clef, **_: clef, fete=fete)
    qtbot.addWidget(port)
    port.resize(484, 284)
    port._PALETTE |= {"nuit": 1.0, "aube": 0.0, "jour": 0.0, "crepuscule": 0.0}
    for _ in range(100):
        port._avancer_ciel(0.05)

    def photographier() -> QImage:
        image = QPixmap(port.size())
        port.render(image)
        return image.toImage()

    avec = photographier()
    port._feu = port._pere_noel = None
    assert avec != photographier()


def test_voyage_a_venir(camille, profils, monkeypatch):
    """Un voyage à venir se voit dans la liste, mais pas dans les statistiques."""

    liste = camille.onglet_voyages
    port = camille.onglet_statistiques.tableau_de_bord.n_voyages_histo

    def observer() -> tuple:
        pays = camille.onglet_cartes.pays_visites
        return list(port._cibles), list(pays), len(port._bagages.departs)

    def cartes(arbre) -> dict:
        return {
            arbre.topLevelItem(i).data(0, ROLE_IDENTIFIANT): arbre.topLevelItem(i)
            for i in range(arbre.topLevelItemCount())
        }

    voyages = profils["Camille"]["dictionnaire_voyages"]
    avant = observer()
    prevu = copy.deepcopy(voyages["voyage_0000000007"]) | {"nom": "Oslo"}
    prevu["granu_1"] = {"Norway": ["Oslo"], "Japan": ["Kyoto"]}
    prevu["date_debut"] = (date.today() + timedelta(days=12)).isoformat()
    prevu["date_fin"] = None

    # Sans enregistrer : le profil reste intact pour les autres tests.
    monkeypatch.setattr(camille, "chargement_en_cours", True)
    camille.set_dictionnaire_destinations(copy.deepcopy(voyages) | {"voyage_9": prevu})
    assert observer() == (*avant[:2], 1)
    assert not port.grab().isNull()

    billets, pays = cartes(liste.arbre_voyages), cartes(liste.arbre_destinations)
    billet = billets["voyage_9"].data(0, ROLE_CONTENU)
    assert billet["a_venir"] and billet["delai"] == "Dans 12 jours"
    assert not billets["voyage_0000000007"].data(0, ROLE_CONTENU)["a_venir"]

    # Un pays nouveau attend ; un pays déjà vu garde son compte, avec un détail.
    assert pays["Norway"].data(0, ROLE_CONTENU)["delai"] == "Dans 12 jours"
    japon = pays["Japan"]
    assert japon.data(0, ROLE_CONTENU)["delai"] == ""
    assert japon.data(0, ROLE_CONTENU)["visites"] == len(
        voyages["voyage_0000000003"]["granu_1"]["Japan"]
    )
    dernier = japon.child(japon.childCount() - 1).data(0, ROLE_CONTENU)
    assert (dernier["precision"], dernier["texte"]) == ("Oslo", "Kyoto")

    camille.set_dictionnaire_destinations(copy.deepcopy(voyages))
    assert observer() == avant


# 3 -- Barre du haut -----------------------------------------------------------


def dorure(plaques, index):
    """Écart entre le rouge et le bleu en haut d'une plaque : grand pour le laiton."""

    image = plaques.grab().toImage()
    echelle = image.devicePixelRatio()
    haut = plaques.tabRect(index).center().x(), 9
    couleur = image.pixelColor(*(round(valeur * echelle) for valeur in haut))
    return couleur.red() - couleur.blue()


def test_plaques_des_pages(camille, qtbot):
    """Un clic sur une plaque ouvre sa page, et la plaque se change en laiton."""

    pages = camille.liste_onglets
    for i in (3, 1, 4, 2, 0):
        cliquer(pages.plaques, pages.plaques.tabRect(i).center())
        assert pages.currentIndex() == i
    qtbot.waitUntil(
        lambda: [m.valeur for m in pages.plaques._ouvertures] == [1, 0, 0, 0, 0]
    )

    # Avec le thème des cartes, la plaque ouverte prendrait une couleur du thème.
    pages.set_couleurs(couleurs_onglet(style=1))
    assert dorure(pages.plaques, 0) > 60
    assert all(dorure(pages.plaques, i) < 20 for i in range(1, 5))


def test_clef_de_la_barre(camille, qtbot):
    """La clef pend entre les plaques et l'étiquette, et se balance un instant."""

    pages, clef = camille.liste_onglets, camille.liste_onglets.clef
    camille.resize(1280, 640)
    qtbot.waitUntil(clef.isVisible)
    assert clef.width() >= clef.LARGEUR_CROCHETS
    assert clef.geometry().left() > pages.plaques.geometry().right()
    assert clef.geometry().right() < pages.etiquette.geometry().left()

    qtbot.waitUntil(lambda: not clef.balancement.isActive())
    pages.setCurrentIndex((pages.currentIndex() + 1) % 2)
    qtbot.waitUntil(lambda: abs(clef.balancement.angle) > 2)
    qtbot.waitUntil(lambda: not clef.balancement.isActive())
    assert clef.balancement.angle == 0

    # Dans une fenêtre étroite, toute la place revient aux plaques.
    camille.resize(1000, 640)
    qtbot.waitUntil(lambda: not clef.isVisible())


@pytest.mark.parametrize("nuit", (0.0, 1.0))
def test_objets_de_fete(nuit):
    """Chaque objet se dessine sous son crochet, sans dépasser de la barre."""

    for nom in OBJETS:
        image = QImage(80, 60, QImage.Format.Format_ARGB32_Premultiplied)
        image.fill(0)
        painter = QPainter(image)
        dessiner_objet_pendu(painter, nom, QPointF(40, 10), 0, nuit)
        painter.end()
        peints = [
            (x, y)
            for x in range(image.width())
            for y in range(image.height())
            if image.pixelColor(x, y).alpha() > 128
        ]
        assert len(peints) > 100, nom
        assert min(x for x, _ in peints) >= 22 and max(x for x, _ in peints) <= 58, nom
        assert max(y for _, y in peints) <= 44, nom


def test_objet_pendu_a_cote_de_la_clef(camille, qtbot):
    """L'objet d'une fête se balance quand on change de page ou qu'on l'effleure."""

    pages, clef = camille.liste_onglets, camille.liste_onglets.clef
    objet_du_jour, clef.objet = clef.objet, "boule"
    camille.resize(1280, 640)
    qtbot.waitUntil(clef.isVisible)
    fete = clef.balancement_fete
    qtbot.waitUntil(lambda: not fete.isActive())

    pages.setCurrentIndex((pages.currentIndex() + 1) % 2)
    qtbot.waitUntil(lambda: abs(fete.angle) > 2)
    qtbot.waitUntil(lambda: not fete.isActive() and not clef.balancement.isActive())

    _, crochet, _ = clef._crochets()
    survoler(clef, QPointF(crochet + 3, clef.height() / 2))
    qtbot.waitUntil(lambda: abs(fete.angle) > 2)
    assert not clef.balancement.isActive()  # la clef, elle, reste immobile
    qtbot.waitUntil(lambda: not fete.isActive())
    clef.objet = objet_du_jour


def test_pages_au_clavier(camille):
    """Les flèches passent d'une page à l'autre."""

    pages = camille.liste_onglets
    pages.setCurrentIndex(0)
    QTest.keyClick(pages.plaques, Qt.Key.Key_Right)
    assert pages.currentIndex() == 1
    QTest.keyClick(pages.plaques, Qt.Key.Key_Left)
    assert pages.currentIndex() == 0


# 4 -- Informations ------------------------------------------------------------


def test_etapes_du_mode_d_emploi(camille, qtbot):
    """Chaque étape ouvre son onglet, et la route se trace jusqu'à celle survolée."""

    pages, informations = camille.liste_onglets, camille.onglet_informations
    onglets = {
        "voyages": camille.onglet_voyages,
        "cartes": camille.onglet_cartes,
        "statistiques": camille.onglet_statistiques,
    }
    for nom, onglet in onglets.items():
        pages.setCurrentWidget(informations)
        cliquer(informations.etapes[nom])
        assert pages.currentWidget() is onglet

    pages.setCurrentWidget(informations)
    itineraire = informations.itineraire
    informations.etapes["cartes"].survolee.emit(True)
    qtbot.waitUntil(lambda: itineraire._avancee.valeur == 3)
    informations.etapes["cartes"].survolee.emit(False)
    qtbot.waitUntil(lambda: itineraire._avancee.valeur == 0)


# 5 -- Profils -----------------------------------------------------------------


def test_changer_de_profil(application, profils):
    """Passer d'un profil à l'autre ne mélange rien."""

    choisir_profil(application, "Camille")
    assert len(application.voyages) == 7
    assert application.onglet_cartes.format_cartes.currentText() == "png"
    assert application.langue == "français"

    choisir_profil(application, "Dominique")
    assert application.langue == "anglais"
    assert len(application.voyages) == 3  # un voyage par pays de l'ancienne version

    choisir_profil(application, "Zoé")
    pages = application.liste_onglets
    assert application.voyages == {}
    assert not pages.isTabVisible(pages.indexOf(application.onglet_statistiques))

    choisir_profil(application, "Camille")
    assert pages.isTabVisible(pages.indexOf(application.onglet_statistiques))
    enregistres = lire_disque(application)["Camille"]["dictionnaire_voyages"]
    attendus = profils["Camille"]["dictionnaire_voyages"]
    assert {clef: v["granu_1"] for clef, v in enregistres.items()} == {
        clef: v["granu_1"] for clef, v in attendus.items()
    }


def test_creer_puis_supprimer_un_profil(application, fenetres):
    """Les boutons de l'étiquette et de la page du profil fonctionnent."""

    fenetres.texte = "Éloïse"
    cliquer(application.bouton_ajout)
    assert application.nom_individu.currentText() == "Éloïse"
    assert "Éloïse" in lire_disque(application)

    # Sans confirmation, rien n'est supprimé.
    application.onglet_param_profil.suppression_profil.click()
    assert "Éloïse" in lire_disque(application)

    fenetres.oui = True
    application.onglet_param_profil.suppression_profil.click()
    assert "Éloïse" not in lire_disque(application)
    assert application.nom_individu.findText("Éloïse") == -1
    assert set(lire_disque(application)) == {"Camille", "Dominique", "Zoé"}


def test_renommer_un_profil(ouvrir_application, profils, fenetres):
    """Un nouveau nom suit partout, et un nom déjà pris est refusé."""

    ouverte = ouvrir_application(profils)
    choisir_profil(ouverte, "Camille")
    bouton = ouverte.onglet_param_profil.renommer_profil

    # Fenêtre annulée, vide, même nom, puis nom d'un autre profil
    for texte in (None, "", "Camille", "Zoé"):
        fenetres.texte = texte
        bouton.click()
        assert ouverte.nom_individu.currentText() == ouverte.profil_actif == "Camille"
        assert set(lire_disque(ouverte)) == {"Camille", "Dominique", "Zoé"}
    assert fenetres.noms().count("PopupInfo") == 1

    place = ouverte.nom_individu.currentIndex()
    fenetres.texte = "Camille la voyageuse"
    bouton.click()
    assert ouverte.nom_individu.currentIndex() == place
    assert ouverte.nom_individu.currentText() == "Camille la voyageuse"

    # Les enregistrements suivants vont au nouveau nom, sans recréer l'ancien.
    ouverte.onglet_param_profil.set_email("nouvelle@exemple.fr")
    ouverte.enregistrer_si_modifie()
    enregistres = lire_disque(ouverte)
    assert set(enregistres) == {"Camille la voyageuse", "Dominique", "Zoé"}
    renomme = enregistres["Camille la voyageuse"]
    assert renomme["adresse_email"] == "nouvelle@exemple.fr"
    for clef, voyage in profils["Camille"]["dictionnaire_voyages"].items():
        assert voyage.items() <= renomme["dictionnaire_voyages"][clef].items()

    # Passer à un autre profil puis revenir retrouve tout.
    choisir_profil(ouverte, "Zoé")
    choisir_profil(ouverte, "Camille la voyageuse")
    assert len(ouverte.voyages) == len(profils["Camille"]["dictionnaire_voyages"])


def test_boutons_du_profil(application):
    """Sans profil choisi, il n'y a rien à renommer ni à supprimer."""

    boutons = application.onglet_param_profil.actions_profil
    cliquer(application.reinit_parametres)
    assert boutons.isHidden()
    choisir_profil(application, "Camille")
    assert not boutons.isHidden()


def test_langues_approximatives(camille):
    """Les langues mal assurées sont signalées, et restent utilisables."""

    page = camille.onglet_param_profil
    liste = page.langues_dispos
    noms = constantes.dict_langues_dispo
    signalees = {
        liste.itemText(i)
        for i in range(liste.count())
        if liste.itemData(i, ROLE_MENTION)
    }
    assert signalees == {noms[langue] for langue in LANGUES_APPROXIMATIVES}

    for langue in ("latin", "anglais"):
        liste.setCurrentIndex(liste.findText(noms[langue]))
        assert page.langue == langue
        mention = constantes.phrases_interface["langue_approximative"]
        attendue = constantes.outil_differentes_langues[mention][langue]
        i = liste.findText(noms["corse"])
        assert liste.itemData(i, ROLE_MENTION) == attendue
        assert liste.toolTip() == (attendue if langue == "latin" else "")


def test_bouton_de_reinitialisation(camille):
    """Le balai vide l'interface, mais ne touche pas aux profils."""

    avant = lire_disque(camille)["Camille"]["dictionnaire_voyages"]
    cliquer(camille.reinit_parametres)
    assert camille.nom_individu.currentText() == ""
    assert camille.voyages == {}
    assert lire_disque(camille)["Camille"]["dictionnaire_voyages"].keys() == (
        avant.keys()
    )


# 6 -- Voyages et enregistrement automatique -----------------------------------


def test_ajouter_modifier_supprimer_un_voyage(camille, fenetres, monkeypatch):
    """Un voyage passe de la fenêtre d'ajout au fichier, sans autre bouton."""

    onglet = camille.onglet_voyages
    gestes = {}
    monkeypatch.setattr(
        CreerVoyage, "exec", lambda self: gestes["a_faire"](self) or self.result()
    )

    def voyages():
        return lire_disque(camille)["Camille"]["dictionnaire_voyages"]

    # -- Ajout -----------------------------------------------------------------
    def remplir(fenetre):
        fenetre.nom_voyage.setText("Week-end à Oslo")
        fenetre.liste_des_pays.setCurrentIndex(
            fenetre.liste_des_pays.findData("Norway")
        )
        fenetre.changer_lieu("Norway", "granu_1", "Oslo", True)
        fenetre.valider()

    copies = len(camille.sauvegarde.copies.lister())
    gestes["a_faire"] = remplir
    onglet.creer_voyage_ui(clef=None)
    clef = max(voyages())
    assert len(voyages()) == 8
    assert voyages()[clef]["nom"] == "Week-end à Oslo"
    assert voyages()[clef]["granu_1"] == {"Norway": ["Oslo"]}
    assert voyages()[clef]["reference"]["distance"] > 1_000
    assert len(camille.sauvegarde.copies.lister()) == copies + 1

    # -- Fenêtre refermée sans valider -----------------------------------------
    gestes["a_faire"] = lambda fenetre: fenetre.nom_voyage.setText("Autre nom")
    onglet.creer_voyage_ui(clef=clef)
    assert voyages()[clef]["nom"] == "Week-end à Oslo"

    # -- Modification ----------------------------------------------------------
    def renommer(fenetre):
        fenetre.nom_voyage.setText("Oslo sous la neige")
        fenetre.valider()

    gestes["a_faire"] = renommer
    onglet.creer_voyage_ui(clef=clef)
    assert voyages()[clef]["nom"] == "Oslo sous la neige"

    # -- Suppression, refusée puis confirmée -----------------------------------
    gestes["a_faire"] = lambda fenetre: fenetre.supprimer_voyage()
    onglet.creer_voyage_ui(clef=clef)
    assert clef in voyages()
    fenetres.oui = True
    onglet.creer_voyage_ui(clef=clef)
    assert clef not in voyages() and len(voyages()) == 7


def test_importer_un_ancien_fichier(camille, tmp_path, monkeypatch, fenetres):
    """Un fichier où les lieux sont dans region et dep donne les mêmes voyages."""

    avant = copy.deepcopy(camille.voyages)
    ancien = {
        "voyage_0000000001": {
            "nom": "Fjords",
            "date_debut": "2019-06-01",
            "date_fin": "2019-06-09",
            "region": {"Norway": ["Oslo"]},
            "dep": {"France": ["Morbihan"]},
        }
    }
    chemin = tmp_path / "anciens voyages.yaml"
    chemin.write_text(yaml.safe_dump(ancien, allow_unicode=True), encoding="utf-8")
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *args: (str(chemin), ""))

    camille.onglet_voyages.charger_yaml()
    (clef,) = set(camille.voyages) - set(avant)
    enregistre = lire_disque(camille)["Camille"]["dictionnaire_voyages"][clef]
    assert enregistre["granu_1"] == {"Norway": ["Oslo"]}
    assert enregistre["granu_2"] == {"France": ["Morbihan"]}
    assert "region" not in enregistre and enregistre["reference"]["distance"] > 0
    assert camille.grab().isNull() is False

    camille.modifier_voyages(avant)


def test_importer_un_profil(ouvrir_application, profils, tmp_path, monkeypatch):
    """Un profil vide reprend tout ; un profil rempli ne change pas."""

    camille = profils["Camille"]
    importe = camille | {"langue": "anglais", "dossier_stockage": "Z:/absent"}
    chemin = tmp_path / "Camille – Mes Voyages.yaml"
    chemin.write_text(yaml.safe_dump(importe, allow_unicode=True), encoding="utf-8")
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *args: (str(chemin), ""))

    vide = {"nom": "Alix", "langue": "français", "dictionnaire_voyages": {}}
    autre = ouvrir_application({"Alix": vide, "Camille": camille})

    choisir_profil(autre, "Alix")
    autre.onglet_voyages.charger_yaml()
    alix = lire_disque(autre)["Alix"]
    assert alix["nom"] == "Alix" and alix["dossier_stockage"] is None
    assert autre.langue == "anglais"
    for clef in ("langue", "couleur", "theme", "format", "qualite", "adresse_email"):
        assert alix[clef] == importe[clef], clef
    assert [v["nom"] for v in alix["dictionnaire_voyages"].values()] == [
        v["nom"] for v in camille["dictionnaire_voyages"].values()
    ]

    choisir_profil(autre, "Camille")
    autre.onglet_voyages.charger_yaml()
    assert autre.langue == "français"
    assert list(autre.voyages) == list(camille["dictionnaire_voyages"])


def test_note_et_commentaire(camille, monkeypatch):
    """Note et commentaire vont de la fenêtre au fichier, puis sur le billet."""

    onglet = camille.onglet_voyages
    clef = "voyage_0000000003"
    gestes = {}
    monkeypatch.setattr(
        CreerVoyage, "exec", lambda self: gestes["a_faire"](self) or self.result()
    )

    def ouvrir(geste) -> dict:
        gestes["a_faire"] = geste
        onglet.creer_voyage_ui(clef=clef)
        return lire_disque(camille)["Camille"]["dictionnaire_voyages"][clef]

    def clic_etoile(fenetre, numero):
        note = fenetre.note
        x = note.MARGE + note.TAILLE * (0.5 + 1.18 * (numero - 1))
        cliquer(note, QPoint(round(x), note.height() // 2))

    # -- Quatre étoiles et deux lignes -----------------------------------------
    def remplir(fenetre):
        assert fenetre.note.note == 0 and not fenetre.note.isHidden()
        hauteur = fenetre.commentaire.height()
        clic_etoile(fenetre, 2)
        clic_etoile(fenetre, 4)
        fenetre.commentaire.setPlainText("  Des cerisiers partout.\nÀ refaire 🌸 !\n")
        assert fenetre.commentaire.height() > hauteur
        fenetre.valider()

    voyage = ouvrir(remplir)
    assert voyage["note"] == 4
    assert voyage["commentaire"] == "Des cerisiers partout.\nÀ refaire 🌸 !"

    arbre = onglet.arbre_voyages
    billet = next(
        arbre.topLevelItem(i)
        for i in range(arbre.topLevelItemCount())
        if arbre.topLevelItem(i).data(0, ROLE_IDENTIFIANT) == clef
    )
    assert billet.data(0, ROLE_CONTENU)["note"] == 4
    assert billet.child(0).data(0, ROLE_CONTENU)["texte"] == voyage["commentaire"]

    # -- Un second clic retire la note -----------------------------------------
    def retirer(fenetre):
        assert fenetre.note.note == 4
        assert fenetre.commentaire.obtenir_texte() == voyage["commentaire"]
        clic_etoile(fenetre, 4)
        fenetre.valider()

    assert ouvrir(retirer)["note"] is None

    # -- Un voyage à venir ne se note pas encore -------------------------------
    def reporter(fenetre):
        clic_etoile(fenetre, 5)
        fenetre.debut_voyage.setDate(QDate.currentDate().addDays(20))
        assert fenetre.note.isHidden() and not fenetre.commentaire.isHidden()
        fenetre.valider()

    voyage = ouvrir(reporter)
    assert voyage["note"] is None and voyage["commentaire"]


def test_note_au_clavier(qtbot):
    """Les flèches et les chiffres changent la note, sans en sortir."""

    etoiles = NoteEtoiles(couleurs_onglet(style=1), note=4)
    qtbot.addWidget(etoiles)
    for touche, attendu in (
        (Qt.Key.Key_Right, 5),
        (Qt.Key.Key_Right, 5),
        (Qt.Key.Key_2, 2),
        (Qt.Key.Key_Left, 1),
        (Qt.Key.Key_0, 0),
        (Qt.Key.Key_Left, 0),
        (Qt.Key.Key_6, 0),
    ):
        QTest.keyClick(etoiles, touche)
        assert etoiles.note == attendu


def test_reglage_enregistre_tout_seul(camille, qtbot):
    """Un réglage changé est écrit au bout de deux secondes."""

    case = camille.onglet_cartes.utiliser_theme
    case.setChecked(False)
    couleurs = camille.onglet_cartes.color_combo
    avant = lire_disque(camille)["Camille"]["couleur"]
    couleurs.setCurrentIndex((couleurs.currentIndex() + 1) % couleurs.count())
    qtbot.waitUntil(
        lambda: lire_disque(camille)["Camille"]["couleur"] != avant, timeout=4000
    )


@pytest.mark.parametrize("langue", ["français", "japonais"])
def test_ordre_des_teintes(camille, langue):
    """Les teintes spéciales viennent en tête, suivies d'une séparation."""

    onglet = camille.onglet_cartes
    onglet.set_langue(langue)
    noms = constantes.parametres_traduits["teintes_couleurs"][langue]
    liste = onglet.color_combo
    textes = [liste.itemText(i) for i in range(liste.count())]
    n = len(COLORIAGES)
    assert textes[:n] == [noms[clef] for clef in COLORIAGES]
    assert not liste.model().item(n).isEnabled()  # séparation, impossible à choisir
    assert sorted(textes[:n] + textes[n + 1 :]) == sorted(noms.values())

    # Le choix du profil est retrouvé ; sans choix, ce n'est pas une teinte spéciale
    for choix in ("Montagne", COLORIAGES[2]):
        onglet.restaurer_listes(couleur=choix)
        assert liste.currentText() == noms[choix]
    onglet.restaurer_listes(couleur=None)
    assert liste.currentText() == textes[n + 1] != ""


def test_rien_ecrit_sans_changement(camille, qtbot):
    """Regarder ses pages ne réécrit pas la sauvegarde."""

    camille.enregistrer_si_modifie()
    avant = copy.deepcopy(lire_disque(camille))
    copies = camille.sauvegarde.copies.lister()
    for i in range(camille.liste_onglets.count()):
        camille.liste_onglets.setCurrentIndex(i)
        qtbot.wait(20)
    camille.enregistrer_si_modifie()
    assert lire_disque(camille) == avant
    assert camille.sauvegarde.copies.lister() == copies


def test_fermeture(ouvrir_application, profils):
    """Un réglage changé juste avant de fermer est enregistré."""

    autre = ouvrir_application(profils)
    choisir_profil(autre, "Camille")
    case = autre.onglet_cartes.creer_dict_parametres()["format"]
    assert case == "png"
    autre.onglet_cartes.format_cartes.setCurrentText("pdf")
    autre.close()
    assert lire_disque(autre)["Camille"]["format"] == "pdf"
