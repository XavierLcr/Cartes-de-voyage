################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_5_Gares                                       #
# 4.3.5.4 – Gare moderne                                                       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from datetime import datetime

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QPolygonF

from _0_Utilitaires._0_02_couleurs import (
    assombrir,
    avec_alpha,
    degrade_gauche_droite,
    degrade_haut_bas,
    eclaircir,
    melanger,
)
from _4_Interface._4_3_Dessins._4_3_0_outils import bloc, disque, facette, halo, trait
from _4_Interface._4_3_Dessins._4_3_5_Gares._4_3_5_0_outils import (
    MILIEU,
    Y_AVANT,
    Y_NEZ,
    Y_PIED,
    ajuster_texte,
    colonne,
    ecrire,
    Gare,
    pan,
)


# 1 -- Éléments du décor -------------------------------------------------------


BLANC = "#F3F6F7"
BOIS = "#DDAF74"
CORAIL = "#F26B4E"
ARDOISE = "#2C3944"


def _dessiner_dalles(
    painter: QPainter, rng: random.Random, x1: float, x2: float, y1: float, y2: float
) -> None:
    """Dessine un sol de granito clair en grandes dalles, vu en perspective."""
    y_fuite = -150.0
    bloc(
        painter,
        x1,
        y1,
        x2,
        y2,
        degrade_haut_bas(y1, y2, (0.0, "#C6CED2"), (1.0, "#E4E8E9")),
    )

    # Éclats de marbre, de plus en plus gros vers l'avant
    painter.setPen(Qt.PenStyle.NoPen)
    for teinte in ("#AEB9BE", "#F7F9F9", "#E3B79C", "#8FA3AC"):
        eclats = QPainterPath()
        for _ in range(round((x2 - x1) * (y2 - y1) / 420)):
            y = rng.uniform(y1, y2)
            t = 0.7 + 0.9 * (y - y1) / max(1.0, y2 - y1)
            eclats.addEllipse(QPointF(rng.uniform(x1, x2), y), 1.5 * t, 0.7 * t)
        painter.setBrush(QColor(teinte))
        painter.drawPath(eclats)

    joints = QPainterPath()
    t2 = (y2 - y_fuite) / (y1 - y_fuite)
    for k in range(-14, 15):
        joints.moveTo(MILIEU + k * 74, y1)
        joints.lineTo(MILIEU + k * 74 * t2, y2)
    loin = 1 / (y1 - y_fuite)
    pas, k = loin - 1 / (y1 - y_fuite + 24), 1
    while loin - k * pas > 0.0015:
        y = y_fuite + 1 / (loin - k * pas)
        if y > y2:
            break
        joints.moveTo(x1, y)
        joints.lineTo(x2, y)
        k += 1
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor("#A9B5BB"), 1.1))
    painter.drawPath(joints)


def _dessiner_feuilles(
    painter: QPainter,
    rng: random.Random,
    x: float,
    y: float,
    taille: float,
    nombre: int,
) -> None:
    """Bouquet de grandes feuilles, qui part du point donné."""
    teintes = ("#2E6E4C", "#3C8659", "#57A56B", "#7DBF7A")
    for k in range(nombre):
        angle = math.radians(-90 + rng.uniform(-68, 68))
        long = taille * rng.uniform(0.62, 1.0)
        bout_x, bout_y = x + long * math.cos(angle), y + long * math.sin(angle)
        teinte = teintes[min(3, 4 * k // nombre)]
        trait(painter, assombrir(teinte, 0.2), taille * 0.026, (x, y), (bout_x, bout_y))

        # Feuille en amande, inclinée vers l'extérieur
        a = angle + (0.5 if math.cos(angle) > 0 else -0.5)
        demi = taille * rng.uniform(0.17, 0.23)
        ux, uy = math.cos(a), math.sin(a)
        feuille = QPainterPath(QPointF(bout_x - demi * ux, bout_y - demi * uy))
        for cote in (1, -1):
            sens = cote
            feuille.quadTo(
                bout_x - cote * uy * demi * 0.95,
                bout_y + cote * ux * demi * 0.95,
                bout_x + sens * demi * ux * 1.25,
                bout_y + sens * demi * uy * 1.25,
            )
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(teinte))
        painter.drawPath(feuille)
        trait(
            painter,
            eclaircir(teinte, 0.30),
            taille * 0.014,
            (bout_x - demi * ux, bout_y - demi * uy),
            (bout_x + demi * ux, bout_y + demi * uy),
        )


def _dessiner_jardiniere(
    painter: QPainter,
    rng: random.Random,
    x: float,
    y: float,
    large: float,
    taille: float,
) -> None:
    """Bac blanc à socle de bois, planté de feuillages."""
    haut = taille * 0.34
    disque(painter, QColor(30, 42, 50, 60), x + large / 2, y, large * 0.56, 3)
    for k in range(max(1, round(large / (taille * 0.40)))):
        pas = large / max(1, round(large / (taille * 0.40)))
        _dessiner_feuilles(
            painter, rng, x + pas * (k + 0.5), y - haut, taille * 0.72, 11
        )
    bloc(painter, x, y - haut, x + large, y - 3, pan(y - haut, y, BLANC), 3)
    bloc(painter, x, y - haut, x + large, y - haut + 3.4, "#FFFFFF", 1.6)
    bloc(
        painter,
        x + 3,
        y - 4,
        x + large - 3,
        y,
        pan(y - 4, y, assombrir(BOIS, 0.15)),
        0.8,
    )


def _dessiner_banc(painter: QPainter, x: float, y: float, large: float) -> None:
    """Banc à lattes claires, sur un socle blanc éclairé dessous."""
    disque(painter, QColor(30, 42, 50, 70), x + large / 2, y, large * 0.54, 2.6)
    bloc(
        painter,
        x + 8,
        y - 3,
        x + large - 8,
        y,
        degrade_haut_bas(y - 3, y, (0.0, "#FFE9B8"), (1.0, "#C9D0D3")),
        1,
    )
    bloc(painter, x + 4, y - 12, x + large - 4, y - 3, pan(y - 12, y - 3, BLANC), 3)
    for k in range(3):
        bloc(
            painter,
            x,
            y - 18 + 2.4 * k,
            x + large,
            y - 16 + 2.4 * k,
            eclaircir(BOIS, 0.12 - 0.08 * k),
            1,
        )
    for k in range(3):
        bloc(
            painter,
            x + 6,
            y - 36 + 5 * k,
            x + large - 6,
            y - 32.4 + 5 * k,
            pan(y - 36 + 5 * k, y - 32 + 5 * k, BOIS),
            1.4,
        )
    for xp in (x + 16, x + large - 16):
        bloc(painter, xp - 1.4, y - 34, xp + 1.4, y - 16, "#B8C2C7")


def _dessiner_voyageuse(
    painter: QPainter, x: float, y: float, echelle: float, manteau: str = CORAIL
) -> None:
    """Voyageuse en manteau, qui tire une valise à roulettes."""
    painter.save()
    painter.translate(x, y)
    painter.scale(echelle, echelle)
    peau = "#8D5B3E"

    disque(painter, QColor(30, 42, 50, 70), -6, 0, 26, 2.8)
    for (xa, ya), (xb, yb), (xc, yc) in (
        ((-1, -24), (-6, -13), (-11, -3)),
        ((1, -24), (4, -13), (6, -2)),
    ):
        trait(painter, "#33475A", 4.8, (xa, ya), (xb, yb), (xc, yc))
        trait(painter, "#FFFFFF", 3.2, (xc, yc + 0.6), (xc + 4.4, yc + 0.8))
    facette(
        painter,
        pan(-45, -17, manteau),
        (-6.6, -42),
        (-3, -45),
        (3, -45),
        (6.6, -42),
        (7.6, -17),
        (-7.6, -17),
    )
    trait(painter, assombrir(manteau, 0.22), 0.9, (0.6, -42), (0.6, -17.6))
    trait(painter, "#F8E3C2", 3.4, (-3.4, -44.6), (3.4, -44))

    # Bras en arrière et valise
    trait(painter, eclaircir(manteau, 0.14), 3.6, (-5.4, -41), (-9.6, -33), (-13, -27))
    trait(painter, "#6B7780", 1.4, (-13.4, -26.6), (-21, -10))
    bloc(painter, -32, -26, -16, -3, colonne(-32, -16, "#3FA7A0"), 2.6)
    for dx in (-28, -24, -20):
        trait(painter, assombrir("#3FA7A0", 0.22), 0.9, (dx, -24.6), (dx, -4.6))
    for dx in (-29, -19):
        disque(painter, ARDOISE, dx, -1.8, 1.9)
    trait(painter, eclaircir(manteau, 0.14), 3.6, (5.6, -41), (9.4, -34), (6, -38))
    disque(painter, peau, -13.2, -26.8, 1.8)

    # Tête au chignon haut
    bloc(painter, -1.6, -48, 1.6, -44, assombrir(peau, 0.15))
    disque(painter, "#2A1C18", -1, -59, 3.4)
    disque(painter, "#2A1C18", -0.8, -52.4, 5.2, 5.4)
    disque(painter, peau, 1, -50.8, 4.1, 4.8)
    disque(painter, "#F5C64B", -2.6, -48.6, 1.1)
    painter.restore()


def _dessiner_voyageur(
    painter: QPainter, x: float, y: float, echelle: float, pull: str = "#3E78B2"
) -> None:
    """Voyageur au sac à dos, le téléphone à la main."""
    painter.save()
    painter.translate(x, y)
    painter.scale(echelle, echelle)
    peau = "#EBC09C"

    disque(painter, QColor(30, 42, 50, 70), 0, 0, 14, 2.6)
    for dx in (-3.2, 3.2):
        bloc(painter, dx - 2.6, -24, dx + 2.6, -1.6, "#4B5560", 0.6)
        bloc(painter, dx - 3, -3, dx + 4, 0, "#F5C64B", 1.2)
    bloc(painter, -13, -44, -4, -22, colonne(-13, -4, "#4F9A6B"), 3.4)
    bloc(painter, -13.6, -33, -9, -24, assombrir("#4F9A6B", 0.2), 1.6)
    facette(
        painter,
        pan(-46, -21, pull),
        (-7, -42.6),
        (-3.4, -45.6),
        (3.4, -45.6),
        (7, -42.6),
        (7, -21),
        (-7, -21),
    )
    trait(painter, assombrir("#4F9A6B", 0.3), 1.8, (-3.4, -45), (-4, -30))
    trait(painter, eclaircir(pull, 0.14), 3.8, (6, -41), (9, -32), (12.6, -36.6))
    bloc(painter, 11.8, -42.6, 15.4, -36, ARDOISE, 0.8)
    bloc(painter, 12.4, -41.8, 14.8, -37, "#A8E0F0", 0.4)
    disque(painter, peau, 12.8, -36.2, 1.8)
    bloc(painter, -1.7, -48.6, 1.7, -44.6, assombrir(peau, 0.12))
    disque(painter, "#B5652F", -0.6, -53, 5, 5)
    disque(painter, peau, 0.8, -51.2, 4.2, 4.9)
    trait(painter, "#B5652F", 2.6, (-3, -55.4), (1, -56.6), (4.6, -55))
    # Casque audio
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor(ARDOISE), 1.2))
    painter.drawArc(QRectF(-5.8, -58.6, 11.6, 12.4), 10 * 16, 160 * 16)
    bloc(painter, -2.4, -53.4, 0.8, -48.8, ARDOISE, 1.2)
    painter.restore()


def _dessiner_enfant(painter: QPainter, x: float, y: float, echelle: float) -> None:
    """Enfant au bonnet jaune, un ballon rouge au bout du fil."""
    painter.save()
    painter.translate(x, y)
    painter.scale(echelle, echelle)
    peau = "#EBC09C"

    disque(painter, QColor(30, 42, 50, 70), 0, 0, 10, 2)
    for dx in (-2.4, 2.4):
        bloc(painter, dx - 1.9, -14, dx + 1.9, -1.4, "#4B5560", 0.6)
        bloc(painter, dx - 2.2, -2.4, dx + 3, 0, CORAIL, 1)
    bloc(painter, -5.4, -28, 5.4, -12, pan(-28, -12, "#6FB7D9"), 2.4)
    trait(painter, "#8FCBE6", 3, (4.6, -25.6), (8.4, -31))
    trait(painter, "#8FCBE6", 3, (-4.6, -25.6), (-7, -18))
    disque(painter, peau, 8.8, -32, 1.6)
    disque(painter, peau, 0, -32.4, 4.6, 4.9)
    bonnet = QPainterPath(QPointF(-5, -33.4))
    bonnet.cubicTo(-5, -41, 5, -41, 5, -33.4)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#F5C64B"))
    painter.drawPath(bonnet)
    bloc(painter, -5.4, -35, 5.4, -32.8, "#FFDD7A", 1)
    disque(painter, "#FFFFFF", 0, -40.4, 1.8)

    fil = QPainterPath(QPointF(8.8, -32))
    fil.cubicTo(12, -40, 7, -48, 11, -56)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor("#8996A0"), 0.7))
    painter.drawPath(fil)
    facette(painter, "#D9402F", (9.6, -55), (12.4, -55), (11, -58))
    disque(painter, "#E5503C", 11, -65, 7, 8)
    disque(painter, avec_alpha("#FFFFFF", 130), 8.6, -68.4, 1.8, 2.6)
    painter.restore()


# 2 -- Halle et mezzanine ------------------------------------------------------


class HalleModerne:
    """
    Halle lumineuse : poteaux en forme d'arbres et résille de bois.

    Une mezzanine commerçante traverse la gare ; un escalier mécanique, à
    gauche, et un ascenseur de verre, à droite, y conduisent.
    """

    ARBRES = (124.4, 373.1, 621.9, 870.6)
    ECART = 248.75
    Y_DALLE = -190.0  # sol de la mezzanine
    Y_LINTEAU = -290.0  # haut des boutiques de l'étage

    def __init__(
        self,
        couleur_structure: QColor | str = BLANC,
        couleur_bois: QColor | str = BOIS,
        couleur_accent: QColor | str = CORAIL,
        couleur_verre: QColor | str = "#BFE0EC",
    ):
        self.couleur_structure = QColor(couleur_structure)
        self.couleur_bois = QColor(couleur_bois)
        self.couleur_accent = QColor(couleur_accent)
        self.couleur_verre = QColor(couleur_verre)

    # 2.1 -- Ciel et toit ------------------------------------------------------

    def ciel(self, painter: QPainter, x1: float, x2: float, haut: float) -> None:
        """Ciel clair, vu à travers les grandes parois de verre."""
        bloc(
            painter,
            x1,
            haut,
            x2,
            Y_PIED,
            degrade_haut_bas(
                haut, Y_PIED, (0.0, "#8CCBEA"), (0.55, "#D4EDF5"), (1.0, "#F3F8F7")
            ),
        )
        for x, y, r in (
            (0.20, 0.50, 30),
            (0.24, 0.45, 40),
            (0.29, 0.51, 28),
            (0.62, 0.36, 26),
            (0.66, 0.31, 36),
            (0.71, 0.37, 24),
        ):
            disque(
                painter,
                avec_alpha("#FFFFFF", 210),
                x1 + (x2 - x1) * x,
                haut * (1 - y * 0.55),
                r,
                r * 0.55,
            )

        # Montants des parois vitrées
        for k in range(-9, 10):
            x = MILIEU + k * self.ECART / 4
            if x1 < x < x2:
                bloc(painter, x - 1, haut, x + 1, Y_PIED, avec_alpha("#8FA9B5", 150))
        for y in range(round(self.Y_LINTEAU) - 44, round(haut), -44):
            bloc(painter, x1, y - 0.8, x2, y + 0.8, avec_alpha("#8FA9B5", 150))

    def _bord_toit(self, x: float, y_toit: float) -> float:
        """Rive ondulée du toit : il s'abaisse au-dessus de chaque arbre."""
        phase = 2 * math.pi * (x - self.ARBRES[0]) / self.ECART
        return y_toit + 15 * math.cos(phase)

    def toit(
        self, painter: QPainter, x1: float, x2: float, haut: float, y_toit: float
    ) -> None:
        """Résille de bois en losanges, posée sur les arbres."""
        bois = self.couleur_bois
        points = [(x1 + (x2 - x1) * k / 80) for k in range(81)]
        rive = [(x, self._bord_toit(x, y_toit)) for x in points]
        contour = QPolygonF(
            [
                QPointF(x1, haut - 4),
                *(QPointF(x, y) for x, y in rive),
                QPointF(x2, haut - 4),
            ]
        )

        painter.save()
        chemin = QPainterPath()
        chemin.addPolygon(contour)
        painter.setClipPath(chemin, Qt.ClipOperation.IntersectClip)
        bloc(
            painter,
            x1,
            haut - 4,
            x2,
            y_toit + 20,
            degrade_haut_bas(haut, y_toit + 16, (0.0, "#A9DAF0"), (1.0, "#E9F6FA")),
        )
        pas = self.ECART / 8
        for decalage, teinte, large in (
            (1.4, assombrir(bois, 0.34), 5.0),
            (0.0, eclaircir(bois, 0.10), 3.6),
        ):
            lattes = QPainterPath()
            etendue = y_toit + 20 - haut
            for k in range(-60, 60):
                x = MILIEU + k * pas
                for sens in (-1, 1):
                    lattes.moveTo(x, haut - 4 + decalage)
                    lattes.lineTo(x + sens * etendue * 0.72, y_toit + 16 + decalage)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(teinte), large))
            painter.drawPath(lattes)
        painter.restore()

        for dy, teinte, large in (
            (2.0, assombrir(bois, 0.30), 8.0),
            (0.0, eclaircir(bois, 0.12), 6.0),
        ):
            trait(painter, teinte, large, *((x, y + dy) for x, y in rive))

    def arbre(self, painter: QPainter, x: float, y_toit: float, bas: float) -> None:
        """Poteau blanc dont les branches s'ouvrent sous le toit."""
        blanc = self.couleur_structure
        y_fourche = y_toit + max(56.0, min(118.0, (self.Y_LINTEAU - y_toit) * 0.9 + 60))

        for ecart, large in ((-112, 5), (112, 5), (-72, 6), (72, 6), (-30, 7), (30, 7)):
            y_bout = self._bord_toit(x + ecart, y_toit) + 3
            for dx, teinte, k in ((1.6, "#AEBCC4", 1.0), (0.0, blanc, 0.78)):
                branche = QPainterPath(QPointF(x + dx, y_fourche + 26))
                branche.cubicTo(
                    x + dx + ecart * 0.06,
                    y_fourche - 12,
                    x + dx + ecart * 0.62,
                    (y_fourche + y_bout) / 2,
                    x + dx + ecart,
                    y_bout,
                )
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.setPen(
                    QPen(
                        QColor(teinte),
                        large * k + 1,
                        Qt.PenStyle.SolidLine,
                        Qt.PenCapStyle.RoundCap,
                    )
                )
                painter.drawPath(branche)

        tronc = degrade_gauche_droite(
            x - 9, x + 9, (0.0, "#D5DDE1"), (0.3, "#FFFFFF"), (1.0, "#A4B3BB")
        )
        facette(
            painter,
            tronc,
            (x - 5.6, y_fourche - 6),
            (x + 5.6, y_fourche - 6),
            (x + 6.6, y_fourche + 60),
            (x + 9.4, bas),
            (x - 9.4, bas),
            (x - 6.6, y_fourche + 60),
        )
        bloc(painter, x - 12, bas - 5, x + 12, bas, pan(bas - 5, bas, "#B8C2C7"), 1.6)

    # 2.2 -- Mezzanine ---------------------------------------------------------

    def _boutique(
        self, painter: QPainter, rng: random.Random, x1: float, x2: float, metier: str
    ) -> None:
        """Boutique de l'étage, derrière sa vitrine éclairée."""
        haut, sol = self.Y_LINTEAU + 24, self.Y_DALLE
        fond, accent = {
            "cafe": ("#F6D9A8", "#7A4B2C"),
            "librairie": ("#F3E3C4", "#2F6F82"),
            "fleuriste": ("#E3EFD2", "#4C8B57"),
        }[metier]

        bloc(
            painter,
            x1,
            haut,
            x2,
            sol,
            degrade_haut_bas(
                haut, sol, (0.0, eclaircir(fond, 0.35)), (1.0, assombrir(fond, 0.10))
            ),
        )
        if metier == "cafe":
            bloc(
                painter, x1 + 10, sol - 34, x1 + 70, sol, pan(sol - 34, sol, accent), 1
            )
            bloc(painter, x1 + 7, sol - 37, x1 + 73, sol - 33, eclaircir(BOIS, 0.15), 1)
            bloc(
                painter,
                x1 + 14,
                sol - 52,
                x1 + 34,
                sol - 37,
                pan(sol - 52, sol - 37, "#98A5AC"),
                1.4,
            )
            for k in range(3):
                bloc(
                    painter,
                    x1 + 42 + 9 * k,
                    sol - 43,
                    x1 + 47 + 9 * k,
                    sol - 37,
                    "#FFFFFF",
                    1,
                )
            for k in range(3):
                x = x1 + 22 + 24 * k
                trait(painter, ARDOISE, 0.8, (x, haut), (x, haut + 12))
                halo(painter, "#FFD27A", x, haut + 15, 14, 170)
                facette(
                    painter,
                    accent,
                    (x - 5, haut + 17),
                    (x - 2, haut + 11),
                    (x + 2, haut + 11),
                    (x + 5, haut + 17),
                )
            for x in (x1 + 98, x1 + 132):
                trait(painter, ARDOISE, 1.4, (x, sol), (x, sol - 22))
                disque(painter, "#FFFFFF", x, sol - 22, 11, 2)
                for dx in (-14, 14):
                    bloc(
                        painter,
                        x + dx - 4,
                        sol - 13,
                        x + dx + 4,
                        sol - 11,
                        self.couleur_accent,
                        0.8,
                    )
                    trait(painter, ARDOISE, 1, (x + dx, sol - 11), (x + dx, sol))
        elif metier == "librairie":
            for rang in range(3):
                y = haut + 18 + 19 * rang
                bloc(painter, x1 + 6, y, x2 - 6, y + 2, assombrir(BOIS, 0.12))
                x = x1 + 9
                while x < x2 - 12:
                    large, long = rng.uniform(2.6, 4.6), rng.uniform(10, 14.5)
                    teinte = rng.choice(
                        (
                            "#D9563F",
                            "#2F6F82",
                            "#F0B73F",
                            "#5D8A56",
                            "#7C5A8C",
                            "#F4EAD2",
                        )
                    )
                    if rng.random() < 0.9:
                        bloc(painter, x, y - long, x + large, y, teinte, 0.4)
                    x += large + 0.5
        else:
            for k in range(6):
                x = x1 + 16 + (x2 - x1 - 32) * k / 5
                bloc(
                    painter,
                    x - 7,
                    sol - 15,
                    x + 7,
                    sol,
                    colonne(x - 7, x + 7, "#8FA5AE"),
                    1.4,
                )
                for _ in range(9):
                    fx, fy = x + rng.uniform(-10, 10), sol - rng.uniform(18, 34)
                    trait(painter, "#4C8B57", 0.9, (x, sol - 14), (fx, fy))
                    disque(
                        painter,
                        rng.choice(
                            ("#E5503C", "#F5C64B", "#F7F0E0", "#D77FA1", "#8C78C2")
                        ),
                        fx,
                        fy,
                        2.9,
                    )

        # Enseigne ronde, vitrine et reflets
        xe, ye = x1 + 26, self.Y_LINTEAU + 12
        for x in range(round(x1) + 34, round(x2) - 6, 44):
            bloc(painter, x - 0.8, haut, x + 0.8, sol, "#F7FAFB")
        reflet = avec_alpha("#FFFFFF", 60)
        for k in (0.18, 0.62):
            x = x1 + (x2 - x1) * k
            facette(
                painter, reflet, (x, sol), (x + 34, haut), (x + 50, haut), (x + 16, sol)
            )
        disque(painter, "#FFFFFF", xe, ye, 13)
        disque(painter, accent, xe, ye, 11.6)
        if metier == "cafe":
            bloc(painter, xe - 5, ye - 3, xe + 3.4, ye + 5, "#FFFFFF", 2)
            disque(painter, "#FFFFFF", xe + 4.2, ye + 0.4, 2.8)
            disque(painter, accent, xe + 4.2, ye + 0.4, 1.4)
            for dx in (-3, 0.6):
                trait(
                    painter,
                    "#FFFFFF",
                    1,
                    (xe + dx, ye - 5),
                    (xe + dx + 1, ye - 6.6),
                    (xe + dx, ye - 8),
                )
        elif metier == "librairie":
            facette(
                painter,
                "#FFFFFF",
                (xe - 7, ye - 5),
                (xe - 0.6, ye - 3),
                (xe - 0.6, ye + 6),
                (xe - 7, ye + 4),
            )
            facette(
                painter,
                "#DDE8EC",
                (xe + 7, ye - 5),
                (xe + 0.6, ye - 3),
                (xe + 0.6, ye + 6),
                (xe + 7, ye + 4),
            )
        else:
            for k in range(5):
                a = k * 2 * math.pi / 5 - math.pi / 2
                disque(
                    painter,
                    "#FFFFFF",
                    xe + 4.4 * math.cos(a),
                    ye + 4.4 * math.sin(a),
                    3,
                )
            disque(painter, "#F5C64B", xe, ye, 2.6)

    def etage(
        self, painter: QPainter, rng: random.Random, x1: float, x2: float
    ) -> None:
        """Boutiques de la mezzanine, sous un bandeau de bois."""
        gauche, droite = 268.0, 860.0
        haut, sol = self.Y_LINTEAU, self.Y_DALLE
        bloc(painter, gauche, haut, droite, sol, pan(haut, sol, "#DDE4E7"))
        for k, metier in enumerate(("cafe", "librairie", "fleuriste")):
            large = (droite - gauche) / 3
            self._boutique(
                painter,
                rng,
                gauche + large * k + 10,
                gauche + large * (k + 1) - 10,
                metier,
            )
        bloc(
            painter,
            gauche - 12,
            haut - 9,
            droite + 12,
            haut,
            pan(haut - 9, haut, self.couleur_bois),
            1,
        )
        bloc(
            painter,
            gauche - 12,
            haut,
            droite + 12,
            haut + 2.4,
            assombrir(self.couleur_bois, 0.35),
        )

        # Passants, puis dalle blanche et garde-corps de verre
        for x, dessin, habit in (
            (236, _dessiner_voyageuse, "#5B6FA8"),
            (440, _dessiner_voyageur, "#D9903D"),
            (652, _dessiner_voyageuse, "#4F9A8A"),
            (832, _dessiner_voyageur, "#B5534A"),
        ):
            dessin(painter, x, sol, 0.92, habit)

        bloc(painter, x1, sol, x2, sol + 11, pan(sol, sol + 11, self.couleur_structure))
        bloc(painter, x1, sol + 11, x2, sol + 14, self.couleur_accent)
        bloc(
            painter,
            x1,
            sol + 14,
            x2,
            sol + 30,
            degrade_haut_bas(
                sol + 14,
                sol + 30,
                (0.0, QColor(30, 42, 50, 90)),
                (1.0, QColor(30, 42, 50, 0)),
            ),
        )
        bloc(painter, x1, sol - 31, x2, sol, avec_alpha(self.couleur_verre, 95))
        x = MILIEU + math.floor((x1 - MILIEU) / 41.5) * 41.5
        while x < x2:
            bloc(painter, x - 0.8, sol - 31, x + 0.8, sol, "#9FB0B8")
            facette(
                painter,
                avec_alpha("#FFFFFF", 70),
                (x + 8, sol),
                (x + 20, sol - 31),
                (x + 27, sol - 31),
                (x + 15, sol),
            )
            x += 41.5
        bloc(
            painter,
            x1,
            sol - 34,
            x2,
            sol - 30.6,
            pan(sol - 34, sol - 30, self.couleur_bois),
            1,
        )

    # 2.3 -- Rez-de-chaussée ---------------------------------------------------

    def rez_de_chaussee(
        self, painter: QPainter, rng: random.Random, x1: float, x2: float
    ) -> None:
        """Façade vitrée, murs végétaux et billetterie, derrière le quai."""
        haut = self.Y_DALLE + 14
        bloc(
            painter,
            x1,
            haut,
            x2,
            Y_PIED,
            degrade_haut_bas(haut, Y_PIED, (0.0, "#C9DDE4"), (1.0, "#EAF2F3")),
        )

        # Travées de verre éclairées de l'intérieur
        for a, b in ((258, 352), (394, 602), (643, 742)):
            bloc(
                painter,
                a,
                haut,
                b,
                Y_PIED,
                degrade_haut_bas(haut, Y_PIED, (0.0, "#FFEFC9"), (1.0, "#F2D3A2")),
            )
            x = a
            while x < b - 10:
                bloc(painter, x, haut, x + 1.8, Y_PIED, BLANC)
                x += (b - a) / max(1, round((b - a) / 48))
            bloc(painter, b - 1.8, haut, b, Y_PIED, BLANC)
        for x in (300, 440, 560, 690):  # distributeurs de billets
            bloc(
                painter,
                x - 13,
                -104,
                x + 13,
                Y_PIED,
                colonne(x - 13, x + 13, self.couleur_accent),
                2.4,
            )
            bloc(painter, x - 9, -99, x + 9, -82, ARDOISE, 1.2)
            bloc(painter, x - 7.4, -97.4, x + 7.4, -83.6, "#A8E0F0", 0.6)
            bloc(
                painter,
                x - 7,
                -76,
                x + 7,
                -73,
                assombrir(self.couleur_accent, 0.35),
                0.8,
            )

        # Murs végétaux
        for a, b in ((354, 392), (604, 641), (744, 852)):
            bloc(painter, a, haut, b, Y_PIED, "#2F6B4A")
            for teinte, rayon in (
                ("#2A5E41", 6.4),
                ("#3C8659", 5.4),
                ("#57A56B", 4.4),
                ("#86C47F", 2.8),
            ):
                feuillage = QPainterPath()
                feuillage.setFillRule(Qt.FillRule.WindingFill)
                for _ in range(round((b - a) * (Y_PIED - haut) / 90)):
                    r = rayon * rng.uniform(0.7, 1.1)
                    feuillage.addEllipse(
                        QPointF(
                            rng.uniform(a + r, b - r), rng.uniform(haut + r, Y_PIED - r)
                        ),
                        r,
                        r * 0.8,
                    )
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor(teinte))
                painter.drawPath(feuillage)
            bloc(painter, a - 2, haut, a, Y_PIED, self.couleur_bois)
            bloc(painter, b, haut, b + 2, Y_PIED, self.couleur_bois)

    def escalator(self, painter: QPainter) -> None:
        """Escalier mécanique, du quai de gauche jusqu'à la mezzanine."""
        xa, ya, xb, yb = 34.0, Y_PIED + 2, 236.0, self.Y_DALLE
        facette(
            painter,
            avec_alpha("#5E7480", 60),
            (xa + 26, ya),
            (xb + 14, yb + 16),
            (xb + 14, ya),
        )
        facette(
            painter,
            pan(yb, ya, "#C3CDD2"),
            (xa - 22, ya),
            (xa + 4, ya),
            (xb, yb + 14),
            (xb + 30, yb + 14),
            (xb + 30, yb),
            (xb - 6, yb),
            (xa - 2, ya - 8),
            (xa - 22, ya - 8),
        )
        facette(
            painter,
            self.couleur_accent,
            (xa + 4, ya),
            (xb, yb + 14),
            (xb, yb + 11),
            (xa + 2, ya - 2.6),
        )

        # Marches, passagers, puis balustrade de verre et main courante
        for k in range(20):
            t = k / 20
            x, y = xa + (xb - xa) * t, ya - 8 + (yb - ya + 8) * t
            facette(painter, "#55636D", (x, y), (x + 9, y), (x + 9, y - 6))
        for t, habit in ((0.34, "#7C5A8C"), (0.66, "#5D8A56")):
            _dessiner_voyageur(
                painter, xa + (xb - xa) * t, ya - 10 + (yb - ya + 8) * t, 0.86, habit
            )
        facette(
            painter,
            avec_alpha(self.couleur_verre, 120),
            (xa - 20, ya - 8),
            (xa - 2, ya - 8),
            (xb - 6, yb),
            (xb + 28, yb),
            (xb + 28, yb - 27),
            (xb - 4, yb - 27),
            (xa - 2, ya - 35),
            (xa - 20, ya - 35),
        )
        rampe = (
            (xa - 20, ya - 9),
            (xa - 25, ya - 22),
            (xa - 19, ya - 35),
            (xa - 2, ya - 35),
            (xb - 4, yb - 28),
            (xb + 28, yb - 28),
        )
        trait(painter, ARDOISE, 3.8, *rampe)
        trait(painter, "#6E7F8A", 1.0, *((x, y - 1) for x, y in rampe[2:]))

    def ascenseur(self, painter: QPainter, haut: float) -> None:
        """Ascenseur de verre, à droite de la mezzanine."""
        x1, x2, y1 = 912.0, 970.0, max(haut, self.Y_LINTEAU - 22)
        bloc(
            painter,
            x1,
            y1,
            x2,
            Y_PIED,
            degrade_gauche_droite(
                x1,
                x2,
                (0.0, avec_alpha("#9CC9DA", 190)),
                (0.4, avec_alpha("#E9F6FA", 190)),
                (1.0, avec_alpha("#8DBBCD", 200)),
            ),
        )
        for x in ((x1 + x2) / 2 - 12, (x1 + x2) / 2 + 12):
            trait(painter, "#7F919B", 1.1, (x, y1), (x, -150))

        # Cabine, qui monte vers l'étage
        c1, c2 = -172.0, -106.0
        bloc(
            painter,
            x1 + 5,
            c1,
            x2 - 5,
            c2,
            degrade_haut_bas(c1, c2, (0.0, "#FFF6DC"), (1.0, "#F3DDB4")),
            1.4,
        )
        _dessiner_voyageuse(painter, (x1 + x2) / 2 + 9, c2 - 3, 0.80, "#E0A63A")
        bloc(painter, x1 + 5, c1 - 4, x2 - 5, c1 + 1, self.couleur_accent, 1)
        bloc(painter, x1 + 5, c2 - 3, x2 - 5, c2 + 3, "#8D9BA4", 1)

        for x in (x1, x2):
            bloc(
                painter, x - 2.4, y1, x + 2.4, Y_PIED, colonne(x - 2.4, x + 2.4, BLANC)
            )
        for y in (y1, self.Y_DALLE):
            bloc(painter, x1 - 4, y, x2 + 4, y + 7, pan(y, y + 7, BLANC), 1)
        facette(
            painter,
            avec_alpha("#FFFFFF", 80),
            (x1 + 6, Y_PIED),
            (x1 + 28, y1),
            (x1 + 40, y1),
            (x1 + 18, Y_PIED),
        )


# 3 -- Écran, horloge et signal ------------------------------------------------


class EcranGare:
    """
    Écran géant suspendu sous la mezzanine : le nom, puis la progression.

    Une barre se remplit au bas de l'écran à mesure que le voyage avance.
    """

    X1, X2 = 288.0, 707.0
    Y1, Y2 = -186.0, -134.0
    X_PROGRESSION = 606.0

    def __init__(self, couleur_accent: QColor | str = CORAIL):
        self.couleur_accent = QColor(couleur_accent)

    def peindre(
        self, painter: QPainter, nom: str, i: int | None, n: int | None
    ) -> None:
        """Dessine l'écran, qui affiche `nom` et l'étape `i` sur `n`."""
        x1, x2, y1, y2 = self.X1, self.X2, self.Y1, self.Y2
        avec_progression = i is not None and n is not None and n > 0

        bloc(painter, x1 + 3, y1 + 5, x2 + 5, y2 + 6, QColor(30, 42, 50, 80), 9)
        bloc(painter, x1, y1, x2, y2, pan(y1, y2, BLANC), 9)
        bloc(
            painter,
            x1 + 3,
            y1 + 3,
            x2 - 3,
            y2 - 3,
            degrade_haut_bas(y1, y2, (0.0, "#24333F"), (1.0, "#16212A")),
            7,
        )

        # Pictogramme de train, dans une pastille carrée
        xp, yp = x1 + 28, (y1 + y2) / 2 - 2
        bloc(painter, xp - 15, yp - 15, xp + 15, yp + 15, self.couleur_accent, 5)
        bloc(painter, xp - 7.6, yp - 10, xp + 7.6, yp + 6, "#FFFFFF", 4)
        bloc(painter, xp - 5.4, yp - 7, xp + 5.4, yp - 1, self.couleur_accent, 1.4)
        for dx in (-4, 4):
            disque(painter, self.couleur_accent, xp + dx, yp + 2.6, 1.4)
            trait(
                painter,
                "#FFFFFF",
                1.8,
                (xp + dx * 0.8, yp + 7),
                (xp + dx * 1.7, yp + 11),
            )

        fin = self.X_PROGRESSION if avec_progression else x2 - 12
        lignes, police, _ = ajuster_texte(nom, "Segoe UI", fin - x1 - 64, 39, 31)
        ecrire(
            painter,
            QRectF(x1 + 50, y1 + 3, fin - x1 - 56, y2 - y1 - 10),
            lignes,
            police,
            "#FFFFFF",
        )

        if avec_progression:
            bloc(painter, fin, y1 + 11, fin + 1.4, y2 - 15, "#5A6B78")
            lignes, police, _ = ajuster_texte(
                f"{i}/{n}", "Segoe UI", x2 - fin - 24, 38, 27
            )
            ecrire(
                painter,
                QRectF(fin, y1 + 3, x2 - fin - 3, y2 - y1 - 10),
                lignes,
                police,
                "#FFD36B",
            )

            bloc(painter, x1 + 12, y2 - 9.4, x2 - 12, y2 - 6.4, "#3C4C59", 1.5)
            avance = (x2 - x1 - 24) * max(0.0, min(1.0, i / n))
            bloc(
                painter,
                x1 + 12,
                y2 - 9.4,
                x1 + 12 + max(3.0, avance),
                y2 - 6.4,
                self.couleur_accent,
                1.5,
            )


class HorlogeMinimaliste:
    """Horloge de gare à grands traits, à l'heure actuelle."""

    def peindre(self, painter: QPainter, x: float, y: float, r: float) -> None:
        """Dessine l'horloge, centrée en (x, y)."""
        disque(painter, QColor(30, 42, 50, 70), x + 2, y + 3, r + 2.6)
        disque(painter, ARDOISE, x, y, r + 2.6)
        disque(painter, "#FFFFFF", x, y, r)
        for k in range(60):
            a, creux = k * math.pi / 30, 0.72 if k % 5 == 0 else 0.90
            trait(
                painter,
                ARDOISE,
                2.2 if k % 5 == 0 else 0.6,
                (x + r * creux * math.sin(a), y - r * creux * math.cos(a)),
                (x + r * 0.95 * math.sin(a), y - r * 0.95 * math.cos(a)),
            )

        maintenant = datetime.now()
        heures = maintenant.hour % 12 + maintenant.minute / 60
        for tours, longueur, epaisseur, teinte in (
            (heures / 12, 0.56, 3.4, ARDOISE),
            (maintenant.minute / 60, 0.84, 2.6, ARDOISE),
            (0.61, 0.60, 1.2, "#E5322D"),
        ):
            sx, sy = math.sin(2 * math.pi * tours), -math.cos(2 * math.pi * tours)
            trait(
                painter,
                teinte,
                epaisseur,
                (x - r * 0.16 * sx, y - r * 0.16 * sy),
                (x + r * longueur * sx, y + r * longueur * sy),
            )
            if teinte != ARDOISE:
                disque(
                    painter,
                    teinte,
                    x + r * longueur * sx,
                    y + r * longueur * sy,
                    r * 0.12,
                )


class SignalModerne:
    """Signal à diodes : un feu rouge et un feu vert sur un mât fin."""

    def peindre(self, painter: QPainter, x: float, etat: str) -> None:
        """Dessine le signal ; `etat` vaut « rouge » ou « vert »."""
        pied = Y_NEZ - 9
        disque(painter, QColor(30, 42, 50, 70), x + 2, pied, 10, 2.2)
        bloc(painter, x - 6, pied - 3, x + 6, pied, "#8D9BA4", 1)
        bloc(painter, x - 2, -110, x + 2, pied - 2, colonne(x - 2, x + 2, "#C3CDD2"))
        bloc(painter, x - 10.4, -166, x + 10.4, -108, pan(-166, -108, BLANC), 7)
        bloc(painter, x - 8.4, -164, x + 8.4, -110, "#17212A", 5.4)

        for y, nom, couleur in ((-150, "rouge", "#FF4B3E"), (-124, "vert", "#35E08B")):
            allume = etat == nom
            if allume:
                halo(painter, couleur, x, y, 26, 170)
            teinte = couleur if allume else melanger(couleur, "#17212A", 0.80)
            for rayon, nombre in ((0.0, 1), (2.8, 6), (5.4, 12)):
                for k in range(nombre):
                    a = 2 * math.pi * k / nombre
                    disque(
                        painter,
                        teinte,
                        x + rayon * math.cos(a),
                        y + rayon * math.sin(a),
                        1.35,
                    )


# 4 -- Classe de gare moderne --------------------------------------------------


class GareModerne(Gare):
    """
    Gare contemporaine : arbres blancs, résille de bois, verre et verdure.

    Elle remplit toute la hauteur de la scène et cache le paysage.

    - `peindre_decor` et `peindre_signaletique` dessinent ce qui se trouve
      derrière le train ;
    - `peindre_avant` dessine le quai de devant et les portiques des deux bouts.
    """

    masque_paysage = True

    def __init__(
        self,
        couleur_structure: QColor | str = BLANC,
        couleur_bois: QColor | str = BOIS,
        couleur_accent: QColor | str = CORAIL,
        couleur_quai: QColor | str = "#D3DADD",
        couleur_bande: QColor | str = "#F5C64B",
        etat_feu: str = "rouge",
    ):
        self.couleur_structure = QColor(couleur_structure)
        self.couleur_bois = QColor(couleur_bois)
        self.couleur_accent = QColor(couleur_accent)
        self.couleur_quai = QColor(couleur_quai)
        self.couleur_bande = QColor(couleur_bande)
        self.etat_feu = etat_feu

        self.halle = HalleModerne(
            self.couleur_structure, self.couleur_bois, self.couleur_accent
        )
        self.ecran = EcranGare(self.couleur_accent)
        self.horloge = HorlogeMinimaliste()
        self.signal = SignalModerne()

    # 4.1 -- Géométrie et quais ------------------------------------------------

    def _bande_podotactile(
        self, painter: QPainter, x1: float, x2: float, y1: float, y2: float, pas: float
    ) -> None:
        """Bande jaune à plots, le long du bord d'un quai."""
        bloc(painter, x1, y1, x2, y2, self.couleur_bande)
        plots = QPainterPath()
        rangs = 2 if y2 - y1 < 8 else 3
        for rang in range(rangs):
            y = y1 + (y2 - y1) * (rang + 0.5) / rangs
            x = (
                MILIEU
                + math.floor((x1 - MILIEU) / pas) * pas
                + (pas / 2 if rang % 2 else 0)
            )
            while x < x2:
                plots.addEllipse(QPointF(x, y), pas * 0.26, (y2 - y1) / rangs * 0.28)
                x += pas
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(assombrir(self.couleur_bande, 0.16))
        painter.drawPath(plots)

    def _dessiner_quai(self, painter: QPainter, x1: float, x2: float) -> None:
        """Quai de béton clair, à la face soulignée d'un trait de couleur."""
        quai = self.couleur_quai
        bloc(
            painter,
            x1,
            Y_PIED,
            x2,
            Y_NEZ,
            degrade_haut_bas(
                Y_PIED,
                Y_NEZ,
                (0.0, assombrir(quai, 0.16)),
                (1.0, eclaircir(quai, 0.20)),
            ),
        )
        self._bande_podotactile(painter, x1, x2, Y_NEZ - 8.6, Y_NEZ - 4, 6)
        bloc(painter, x1, Y_NEZ, x2, 4, pan(Y_NEZ, 4, assombrir(quai, 0.22)))
        bloc(painter, x1, -14, x2, -10, self.couleur_accent)
        x = MILIEU + math.floor((x1 - MILIEU) / 82.9) * 82.9
        while x < x2:
            trait(painter, assombrir(quai, 0.42), 1.0, (x, Y_NEZ + 3), (x, 3))
            x += 82.9
        bloc(
            painter, x1, Y_NEZ - 3, x2, Y_NEZ + 3, pan(Y_NEZ - 3, Y_NEZ + 3, "#F7FAFB")
        )

    # 4.2 -- Dessin arrière ----------------------------------------------------

    def peindre_decor(
        self, painter: QPainter, rect: QRectF, y_rail: float | None = None
    ) -> None:
        """
        Dessine tout ce qui ne dépend ni du nom de la gare, ni du feu.

        C'est la partie la plus longue à peindre : l'animation la prépare avant
        que la gare ne soit visible.
        """
        if rect.width() <= 0 or rect.height() <= 0:
            return

        rng = random.Random(5)
        x1, x2, haut, bas = self._ouvrir(painter, rect, y_rail)
        y_toit = max(haut, -560.0) + 40.0

        self.halle.ciel(painter, x1, x2, haut)
        self.halle.rez_de_chaussee(painter, rng, x1, x2)
        self.halle.etage(painter, rng, x1, x2)
        self.halle.toit(painter, x1, x2, haut, y_toit)
        self.halle.ascenseur(painter, haut)
        self.halle.escalator(painter)
        for x in self.halle.ARBRES:
            self.halle.arbre(painter, x, y_toit, Y_PIED + 3)
        self.horloge.peindre(painter, self.halle.ARBRES[3], -262, 24)

        self._dessiner_quai(painter, x1, x2)
        _dessiner_jardiniere(painter, rng, 176, Y_NEZ - 10, 62, 58)
        _dessiner_banc(painter, 262, Y_NEZ - 10, 92)
        _dessiner_voyageur(painter, 404, Y_NEZ - 10, 1.0)
        _dessiner_banc(painter, 450, Y_NEZ - 10, 92)
        _dessiner_jardiniere(painter, rng, 566, Y_NEZ - 10, 44, 58)
        _dessiner_voyageuse(painter, 680, Y_NEZ - 10, 1.0)
        _dessiner_enfant(painter, 706, Y_NEZ - 10, 1.0)
        _dessiner_banc(painter, 748, Y_NEZ - 10, 92)
        _dessiner_jardiniere(painter, rng, 918, Y_NEZ - 10, 50, 56)

        if bas > Y_AVANT:
            _dessiner_dalles(painter, rng, x1, x2, Y_AVANT, bas)

        painter.restore()

    def peindre_signaletique(
        self,
        painter: QPainter,
        rect: QRectF,
        nom_pays: str,
        i: int | None = None,
        n: int | None = None,
        y_rail: float | None = None,
    ) -> None:
        """Dessine le nom de la gare, la progression et le feu."""
        if rect.width() <= 0 or rect.height() <= 0:
            return

        self._ouvrir(painter, rect, y_rail)
        self.ecran.peindre(painter, nom_pays, i, n)
        self.signal.peindre(painter, 893.0, self.etat_feu)
        painter.restore()

    # 4.3 -- Dessin avant ------------------------------------------------------

    def _dessiner_portique(
        self, painter: QPainter, x1: float, x2: float, haut: float, bas: float
    ) -> None:
        """Montant blanc d'un bout de la gare, doublé de bois et de lumière."""
        bloc(
            painter,
            x2,
            haut,
            x2 + 7,
            bas,
            degrade_gauche_droite(
                x2, x2 + 7, (0.0, QColor(30, 42, 50, 80)), (1.0, QColor(30, 42, 50, 0))
            ),
        )
        bloc(
            painter,
            x1,
            haut,
            x2,
            bas,
            degrade_gauche_droite(
                x1, x2, (0.0, "#C9D3D8"), (0.3, "#FFFFFF"), (1.0, "#AAB8C0")
            ),
        )
        x = (x1 + x2) / 2
        bloc(painter, x - 5, haut, x + 5, bas - 14, pan(haut, bas, self.couleur_bois))
        for y in range(round(haut), round(bas) - 20, 9):
            trait(painter, avec_alpha("#7A5526", 110), 0.8, (x - 5, y), (x + 5, y))
        bloc(painter, x - 1.2, haut, x + 1.2, bas - 14, "#FFF6DC")
        bloc(painter, x1 - 2, bas - 14, x2 + 2, bas, pan(bas - 14, bas, "#8D9BA4"), 1.4)

    def peindre_avant(
        self,
        painter: QPainter,
        rect: QRectF,
        y_rail: float | None = None,
        **kwargs,
    ) -> None:
        """Dessine le quai de devant et les portiques des deux bouts."""
        if rect.width() <= 0 or rect.height() <= 0:
            return

        rng = random.Random(9)
        x1, x2, haut, bas = self._ouvrir(painter, rect, y_rail)

        # Bord du quai, qui cache le bas du ballast
        ombre = degrade_haut_bas(
            Y_AVANT - 8,
            Y_AVANT,
            (0.0, QColor(20, 28, 34, 0)),
            (1.0, QColor(20, 28, 34, 120)),
        )
        bloc(painter, x1, Y_AVANT - 8, x2, Y_AVANT, ombre)
        bloc(
            painter, x1, Y_AVANT, x2, Y_AVANT + 8, pan(Y_AVANT, Y_AVANT + 8, "#F7FAFB")
        )
        self._bande_podotactile(painter, x1, x2, Y_AVANT + 14, Y_AVANT + 24, 8.3)

        for x in (x1, x2 - 30):
            self._dessiner_portique(painter, x, x + 30, haut, min(bas, Y_AVANT + 34))

        pied = min(bas, 225.0) - 11
        _dessiner_jardiniere(painter, rng, 46, pied, 118, 96)
        _dessiner_voyageur(painter, 232, pied, 1.5)
        _dessiner_banc(painter, 690, pied - 6, 118)
        _dessiner_enfant(painter, 646, pied, 1.5)
        _dessiner_jardiniere(painter, rng, 838, pied, 118, 96)
        painter.restore()
