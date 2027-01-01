################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_5                                #
# Onglet 4.5.6 – Sol : lieux de vie et poutre du temps réunis                  #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from PyQt6.QtCore import QPointF, QRectF
from PyQt6.QtGui import QPainter

from _0_Utilitaires._0_21_mouvement import ECRASEMENT_MIN
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_1_calculs import Sejour
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_2_cadre import (
    Cadre,
    Images,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_4_champs import (
    dessiner_haie,
    dessiner_parcelle,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_5_bois import (
    dessiner_graduations,
    dessiner_panneau,
    dessiner_poutre,
    largeur_panneau,
)


# 1 -- Panneau d'une parcelle --------------------------------------------------


@dataclass(frozen=True, slots=True)
class Panneau:
    """
    Panneau d'un lieu de vie.

    x : place du poteau ; largeur : celle de la planche ; etage : 1 s'il est plus haut
    que son voisin ; pousse : 0 s'il n'est pas là, 1 s'il a toute sa taille.
    """

    x: float
    largeur: float
    etage: float
    pousse: float


# 2 -- Sol ---------------------------------------------------------------------


class Sol:
    """
    Champs, haies et panneaux des lieux de vie, au-dessus de la poutre du temps.

    Chaque lieu de vie a sa parcelle, qui dure ce qu'il a duré : une haie et un
    panneau marquent le jour du déménagement.
    """

    LARGEUR_MAX_PANNEAU = 190

    def __init__(self) -> None:
        self._sejours: list[Sejour] = []

    def set_sejours(self, sejours: list[Sejour]) -> None:
        """Change les lieux de vie."""

        self._sejours = sejours

    # 2.1 -- Places ------------------------------------------------------------

    def parcelles(self, cadre: Cadre) -> list[tuple[Sejour, float, float]]:
        """Lieux de vie visibles, avec leurs limites à l'avant des champs."""

        rect, resultat = cadre.rect, []
        for sejour in self._sejours:
            gauche, droite = rect.left(), rect.right()
            if sejour.debut is not None:
                gauche = max(gauche, cadre.x(sejour.debut.toordinal()))
            if sejour.fin is not None:
                droite = min(droite, cadre.x(sejour.fin.toordinal() + 1))
            if droite > gauche:
                resultat.append((sejour, gauche, droite))
        return resultat

    def panneaux(self, cadre: Cadre) -> dict[Sejour, Panneau]:
        """Place les panneaux, l'un au-dessus de l'autre s'ils se touchent."""

        u, resultat = cadre.u, {}
        libre = [cadre.rect.left()] * 2
        for sejour, gauche, droite in self.parcelles(cadre):
            if sejour.nom is None:
                continue
            place = droite - gauche
            x = gauche + (15 if gauche > cadre.rect.left() else 22) * u
            largeur = largeur_panneau(
                sejour.nom,
                min(droite - x - 9 * u, self.LARGEUR_MAX_PANNEAU * u),
                u,
            )
            etage = int(x - 5 * u < libre[0] + 2 * u)
            libre[etage] = x - 5 * u + largeur
            # Au bord de la scène, une parcelle à peine visible n'a pas de panneau
            pousse = 1.0
            if gauche <= cadre.rect.left() or droite >= cadre.rect.right():
                pousse = min(1.0, max(0.0, (place / u - 20) / 16))
            resultat[sejour] = Panneau(x, largeur, etage, pousse)
        return resultat

    def sejour_sous(self, cadre: Cadre, point: QPointF) -> Sejour | None:
        """Lieu de vie connu dont la parcelle ou le panneau est sous la souris."""

        if not cadre.y_horizon - 6 * cadre.u < point.y() < cadre.y_sol:
            return None
        for sejour, gauche, droite in self.parcelles(cadre):
            if gauche <= point.x() < droite:
                return sejour if sejour.nom is not None else None
        return None

    # 2.2 -- Dessin ------------------------------------------------------------

    def dessiner(
        self,
        painter: QPainter,
        cadre: Cadre,
        images: Images,
        ratio: float,
        noms_mois: Callable[[int, bool], str],
        panneaux: dict[Sejour, Panneau],
    ) -> None:
        """Dessine les champs, leurs haies et la poutre du temps."""

        parcelles = self.parcelles(cadre)
        for sejour, gauche, droite in parcelles:
            panneau = panneaux.get(sejour)
            dessiner_parcelle(
                painter,
                cadre,
                images,
                ratio,
                gauche,
                droite,
                sejour.rang,
                panneau.x + panneau.largeur if panneau else gauche,
            )
        for _, gauche, _ in parcelles:
            if gauche > cadre.rect.left():
                dessiner_haie(painter, cadre, images, ratio, gauche)

        # La poutre ne dépend pas de la période
        poutre, marge = cadre.poutre, 8 * cadre.u
        zone = QRectF(poutre).adjusted(0, -marge, 0, 0)

        def dessin(p: QPainter) -> None:
            p.translate(-zone.topLeft())
            dessiner_poutre(p, cadre, images)

        painter.drawPixmap(
            zone.topLeft(), images.image(("poutre",), zone.size(), ratio, dessin)
        )
        dessiner_graduations(painter, cadre, images, noms_mois)

    @staticmethod
    def dessiner_panneaux(
        painter: QPainter,
        cadre: Cadre,
        images: Images,
        panneaux: dict[Sejour, Panneau],
    ) -> None:
        """Dessine les panneaux, les plus hauts derrière les autres."""

        for sejour, panneau in sorted(panneaux.items(), key=lambda e: -e[1].etage):
            if panneau.pousse < ECRASEMENT_MIN:
                continue
            painter.save()
            if panneau.pousse < 1:
                painter.translate(panneau.x, cadre.y_sol)
                painter.scale(panneau.pousse, panneau.pousse)
                painter.translate(-panneau.x, -cadre.y_sol)
            dessiner_panneau(
                painter,
                cadre,
                images,
                panneau.x,
                panneau.largeur,
                sejour.nom,
                panneau.etage,
            )
            painter.restore()


def melanger_panneaux(
    anciens: dict[Sejour, Panneau],
    nouveaux: dict[Sejour, Panneau],
    actuels: dict[Sejour, Panneau],
    part: float,
) -> dict[Sejour, Panneau]:
    """
    Panneaux pendant un changement de période : leur taille change en douceur.

    actuels : panneaux de la période intermédiaire, qui donnent leur place.
    """

    absent = Panneau(0, 0, 0, 0)
    resultat = {}
    for sejour, actuel in actuels.items():
        avant, apres = anciens.get(sejour, absent), nouveaux.get(sejour, absent)
        largeurs = avant.largeur or apres.largeur, apres.largeur or avant.largeur
        resultat[sejour] = Panneau(
            x=actuel.x,
            largeur=(largeurs[0] + (largeurs[1] - largeurs[0]) * part)
            or actuel.largeur,
            etage=avant.etage + (apres.etage - avant.etage) * part,
            pousse=min(
                actuel.pousse, avant.pousse + (apres.pousse - avant.pousse) * part
            ),
        )
    return resultat
