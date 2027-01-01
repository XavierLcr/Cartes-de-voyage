################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_4                   #
# Onglet 4.6.4.6 – Ardoise, lavande, tasse de thé et appareil photo            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QFont,
    QFontMetricsF,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QRadialGradient,
)

from _0_Utilitaires._0_20_textes import ajuster_texte, ecrire_lignes
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_2_scene import (
    LumiereDuSalon,
    Places,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_7_bois import (
    dessiner_ombre_posee,
    planche,
    veiner_bois,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    courbe,
    crayon,
    degrade_haut_bas,
    melanger,
    poser_tache,
    ruban,
    tache_floue,
    translucide,
)

POLICE = "Palatino Linotype"

# Plus petite police encore lisible, en pixels, et part de la hauteur d'une zone que
# les lettres peuvent occuper : certaines écritures sont bien plus hautes que d'autres
TAILLE_MIN = 7
PART_HAUTEUR = 0.84


# 1 -- Textes ------------------------------------------------------------------


def ecrire(
    painter: QPainter,
    zone: QRectF,
    texte: str,
    taille: float,
    couleur: QColor,
    gras: bool = False,
    italique: bool = False,
    relief: QColor | None = None,
) -> None:
    """
    Écrit un texte au centre de la zone, en réduisant sa police s'il le faut.

    Une ligne un peu plus petite est préférée à deux lignes.

    taille : police préférée, en pixels ; relief : couleur du bord bas des lettres,
    pour un texte gravé.
    """

    if not texte:
        return
    base = QFont(POLICE)
    base.setItalic(italique)
    base.setWeight(QFont.Weight.Bold if gras else QFont.Weight.Normal)
    grande = max(TAILLE_MIN, round(taille))
    for pixels in range(grande, max(TAILLE_MIN, round(taille * 0.7) - 1), -1):
        fonte, lignes = QFont(base), [texte]
        fonte.setPixelSize(pixels)
        mesure = QFontMetricsF(fonte)
        if (
            mesure.horizontalAdvance(texte) <= zone.width()
            and mesure.tightBoundingRect(texte).height() <= zone.height() * PART_HAUTEUR
        ):
            break
    else:
        fonte, lignes = ajuster_texte(
            texte,
            base,
            zone,
            tailles=range(grande, TAILLE_MIN - 1, -1),
            graisse=base.weight(),
        )
    centre = Qt.AlignmentFlag.AlignHCenter
    if relief is not None:
        ecrire_lignes(painter, zone.translated(0, 0.9), fonte, lignes, relief, centre)
    ecrire_lignes(painter, zone, fonte, lignes, couleur, centre)


# 2 -- Ardoise -----------------------------------------------------------------


class Ardoise:
    """Petite ardoise sur son chevalet, où le souvenir est écrit à la craie."""

    # Elle penche à peine, comme un objet posé à la main
    ANGLE = 1.3

    def __init__(self, places: Places, lumiere: LumiereDuSalon) -> None:
        self.unite = u = places.unite
        self.centre = places.ardoise.center()
        self.lumiere = lumiere
        l, h = places.ardoise.width(), places.ardoise.height()
        self.cadre = QRectF(-l / 2, -h / 2, l, h)
        self.fond = self.cadre.adjusted(8 * u, 8 * u, -8 * u, -8 * u)

    def _incliner(self, painter: QPainter) -> None:
        """Place le repère au centre de l'ardoise. À refermer par ``restore()``."""

        painter.save()
        painter.translate(self.centre)
        painter.rotate(self.ANGLE)

    def dessiner(self, painter: QPainter) -> None:
        """Dessine le chevalet, le cadre et l'ardoise vierge."""

        u, cadre, fond = self.unite, self.cadre, self.fond
        clair = self.lumiere["chevalet"]
        sombre = self.lumiere["chevalet_ombre"]
        self._incliner(painter)

        # Pieds taillés dans des branches, puis tasseau où l'ardoise est posée
        painter.setPen(Qt.PenStyle.NoPen)
        hasard = random.Random(2)
        for part, ecart in ((-0.30, -0.42), (0.30, 0.42)):
            points = []
            for i in range(6):
                t = i / 5
                x = cadre.width() * (part + (ecart - part) * t)
                y = cadre.bottom() + (54 * t - 6) * u
                points.append((x + hasard.uniform(-0.8, 0.8) * u, y))
            largeurs = [hasard.uniform(5.2, 6.8) * u for _ in points]
            pied = ruban(points, largeurs)
            painter.fillPath(
                pied.translated(3 * u, 1.5 * u), translucide("#1A1030", 60)
            )
            painter.fillPath(pied, sombre)
            face = ruban(
                [(x - 0.9 * u, y) for x, y in points], [0.55 * l for l in largeurs]
            )
            painter.fillPath(face, clair)
        demi = cadre.width() * 0.43
        tasseau = QRectF(-demi, cadre.bottom() + 1.5 * u, 2 * demi, 6 * u)
        self._planche(painter, tasseau, 51, 0.7)

        # Cadre : quatre planches qui se recouvrent, et leurs chevilles
        for decalage, alpha in ((2, 60), (4, 34), (7, 18)):
            painter.fillRect(
                cadre.translated(0.6 * decalage * u, decalage * u),
                translucide("#1A1030", alpha),
            )
        large, deborde = 9.5 * u, 2.5 * u
        for graine, x in ((52, cadre.left()), (53, cadre.right() - large)):
            montant = QRectF(x, cadre.top() + u, large, cadre.height() - 2 * u)
            self._planche(painter, montant, graine, 0.55)
        for graine, y in ((54, cadre.top()), (55, cadre.bottom() - large)):
            traverse = QRectF(
                cadre.left() - deborde, y, cadre.width() + 2 * deborde, large
            )
            self._planche(painter, traverse, graine, 0.65)
        for x in (cadre.left() + 0.5 * large, cadre.right() - 0.5 * large):
            for y in (cadre.top() + 0.5 * large, cadre.bottom() - 0.5 * large):
                painter.setPen(crayon(translucide("#2A1710", 150), 0.6 * u))
                painter.setBrush(melanger(clair, sombre, 0.55))
                painter.drawEllipse(QPointF(x, y), 1.5 * u, 1.5 * u)
        painter.setPen(Qt.PenStyle.NoPen)

        # Ardoise, et traces laissées par l'éponge
        painter.fillRect(
            fond.adjusted(-1.2 * u, -1.2 * u, 1.2 * u, 1.2 * u),
            translucide("#2A1710", 150),
        )
        pierre = QLinearGradient(fond.topLeft(), fond.bottomRight())
        pierre.setColorAt(0, self.lumiere("#3C4C60", 0.15))
        pierre.setColorAt(1, self.lumiere("#2A3547", 0.15))
        painter.fillRect(fond, pierre)

        hasard = random.Random(8)
        painter.setClipRect(fond, Qt.ClipOperation.IntersectClip)
        for _ in range(16):
            y = hasard.uniform(fond.top(), fond.bottom())
            trace = translucide("#FFFFFF", hasard.randint(4, 11))
            painter.setPen(crayon(trace, hasard.uniform(6, 15) * u))
            painter.drawLine(
                QPointF(fond.left() + hasard.uniform(-10, 60) * u, y),
                QPointF(
                    fond.right() - hasard.uniform(-10, 60) * u,
                    y + hasard.uniform(-12, 12) * u,
                ),
            )
        painter.restore()

    def _planche(
        self, painter: QPainter, zone: QRectF, graine: int, ecart: float
    ) -> None:
        """Planche du cadre, aux bords un peu irréguliers."""

        u, clair = self.unite, self.lumiere["chevalet"]
        sombre = self.lumiere["chevalet_ombre"]
        debout = zone.height() > zone.width()
        forme = planche(zone, ecart * u, graine, pas=22 * u)
        painter.fillPath(forme.translated(0.7 * u, 1.1 * u), translucide("#1A1030", 80))
        bois = QLinearGradient(
            zone.topLeft(), zone.topRight() if debout else zone.bottomLeft()
        )
        bois.setColorAt(0, melanger(clair, "#FFFFFF", 0.26))
        bois.setColorAt(0.30, clair)
        bois.setColorAt(0.75, melanger(clair, sombre, 0.35))
        bois.setColorAt(1, sombre)
        painter.fillPath(forme, bois)
        painter.save()
        painter.setClipPath(forme, Qt.ClipOperation.IntersectClip)
        veiner_bois(painter, zone, u, QColor("#4B2A17"), graine, debout=debout)
        painter.restore()

    def ecrire(self, painter: QPainter, entete: str, titre: str, detail: str) -> None:
        """Écrit l'en-tête, la ligne principale et, s'il y en a un, le détail."""

        u, fond = self.unite, self.fond
        self._incliner(painter)

        def zone(haut: float, bas: float) -> QRectF:
            """Bande de l'ardoise, entre deux parts de sa hauteur."""

            return QRectF(
                fond.left() + 8 * u,
                fond.top() + haut * fond.height(),
                fond.width() - 16 * u,
                (bas - haut) * fond.height(),
            )

        ecrire(
            painter, zone(0.06, 0.28), entete, 14 * u, QColor("#C9D6F2"), italique=True
        )

        # Petit filet de craie dorée
        y = fond.top() + 0.315 * fond.height()
        painter.setPen(crayon(translucide("#F2D79A", 170), 1.1 * u))
        for sens in (-1, 1):
            painter.drawLine(QPointF(sens * 24 * u, y), QPointF(sens * 6 * u, y))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(translucide("#F2D79A", 220))
        painter.drawEllipse(QPointF(0, y), 1.7 * u, 1.7 * u)

        bas = 0.67 if detail else 0.94
        blanc = translucide("#FFFFFF", 242)
        ecrire(painter, zone(0.35, bas), titre, 27 * u, blanc, gras=True)
        ecrire(painter, zone(0.67, 0.94), detail, 13 * u, QColor("#DDE6F8"))

        # La craie ne prend pas partout : de fins points d'ardoise réapparaissent
        painter.setCompositionMode(
            QPainter.CompositionMode.CompositionMode_DestinationOut
        )
        painter.setPen(Qt.PenStyle.NoPen)
        hasard = random.Random(8)
        for _ in range(330):
            painter.setBrush(translucide("#000000", hasard.randint(60, 150)))
            r = hasard.uniform(0.3, 0.65) * u
            painter.drawEllipse(
                QPointF(
                    hasard.uniform(fond.left(), fond.right()),
                    hasard.uniform(fond.top() + 0.35 * fond.height(), fond.bottom()),
                ),
                r,
                r,
            )
        painter.restore()


# 3 -- Lavande -----------------------------------------------------------------


def dessiner_lavande(
    painter: QPainter, pied: QPointF, u: float, lumiere: LumiereDuSalon
) -> None:
    """Pot de lavande ; pied : milieu du dessous du pot, u : échelle."""

    hasard = random.Random(3)
    dessiner_ombre_posee(painter, pied + QPointF(4, 1) * u, 32 * u, 5 * u, 160)

    painter.save()
    painter.translate(pied)
    painter.scale(u, u)

    fleurs = [lumiere(c) for c in ("#8E7BD8", "#A594E8", "#7565C4", "#B9ABF0")]
    for rang in range(21):
        ecart = (rang - 10) / 10
        hauteur = 74 - abs(ecart) * 20 + hasard.uniform(-9, 7)
        tige = QPainterPath(QPointF(ecart * 9, -30))
        tige.quadTo(
            ecart * 12,
            -30 - hauteur * 0.5,
            ecart * 33 + hasard.uniform(-3, 3),
            -30 - hauteur,
        )
        painter.setPen(crayon(lumiere("#6E9A72"), 1.2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(tige)

        painter.setPen(Qt.PenStyle.NoPen)
        for i in range(9):
            grain = tige.pointAtPercent(1 - 0.038 * i)
            grain += QPointF(hasard.uniform(-2.1, 2.1), hasard.uniform(-1, 1))
            painter.setBrush(hasard.choice(fleurs))
            painter.drawEllipse(grain, 2.1, 1.8)

    def ceramique(demi: float, *etapes) -> QLinearGradient:
        """Lumière sur la faïence, de gauche à droite."""

        degrade = QLinearGradient(-demi, 0, demi, 0)
        for part, couleur in etapes:
            degrade.setColorAt(part, lumiere(couleur))
        return degrade

    pot = QPainterPath(QPointF(-19, -33))
    for x, y in ((19, -33), (14, 0), (-14, 0)):
        pot.lineTo(x, y)
    pot.closeSubpath()
    painter.fillPath(
        pot,
        ceramique(
            19, (0, "#7E95C9"), (0.35, "#DCE6FA"), (0.6, "#B7C8EC"), (1, "#6F86BC")
        ),
    )
    bord = QPainterPath()
    bord.addRoundedRect(QRectF(-21.5, -38, 43, 8), 2.5, 2.5)
    painter.fillPath(
        bord, ceramique(21, (0, "#8BA1D2"), (0.35, "#EEF3FD"), (1, "#7890C4"))
    )
    painter.setPen(crayon(lumiere("#5D77B8"), 1.2))
    painter.drawLine(QPointF(-16.2, -17), QPointF(16.2, -17))
    painter.restore()


# 4 -- Tasse de thé ------------------------------------------------------------


def dessiner_tasse(
    painter: QPainter, pied: QPointF, u: float, lumiere: LumiereDuSalon
) -> None:
    """Tasse de porcelaine et son sablé ; pied : milieu du bas de la soucoupe."""

    dessiner_ombre_posee(painter, pied + QPointF(3, -2) * u, 33 * u, 6.5 * u, 165)
    painter.save()
    painter.translate(pied)
    painter.scale(u, u)
    or_, or_sombre = lumiere("#E2B75E"), lumiere("#A87A34")

    def porcelaine(demi: float) -> QLinearGradient:
        """Lumière sur la porcelaine, de gauche à droite."""

        degrade = QLinearGradient(-demi, 0, demi, 0)
        for part, couleur in (
            (0, "#C3CBE4"),
            (0.28, "#FFFFFF"),
            (0.62, "#EEF1FB"),
            (1, "#A9B3D4"),
        ):
            degrade.setColorAt(part, lumiere(couleur))
        return degrade

    # Soucoupe : son dessous, son bord doré, puis son creux
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(lumiere("#98A2C6"))
    painter.drawEllipse(QPointF(0, -4.6), 25, 5.4)
    painter.setBrush(or_)
    painter.drawEllipse(QPointF(0, -5.8), 25.6, 5.6)
    painter.setBrush(porcelaine(25))
    painter.drawEllipse(QPointF(0, -6.1), 24.8, 5.1)
    painter.setBrush(translucide(lumiere("#7F8BB8"), 95))
    painter.drawEllipse(QPointF(1.5, -5.6), 14.5, 2.9)

    # Sablé posé au bord
    painter.save()
    painter.translate(17.4, -7.4)
    painter.rotate(-9)
    sable = QPainterPath()
    sable.addRoundedRect(QRectF(-7.5, -2.2, 15, 4.4), 1.2, 1.2)
    painter.fillPath(sable.translated(0.5, 1.1), lumiere("#B07C46"))
    painter.fillPath(sable, lumiere("#EDC98C"))
    painter.setBrush(lumiere("#C2935A"))
    for dx in (-5, -2.5, 0, 2.5, 5):
        painter.drawEllipse(QPointF(dx, -0.2), 0.5, 0.45)
    painter.restore()

    # Anse, derrière la tasse
    anse = courbe(
        [(-13, -22.5), (-19, -24.2), (-21.6, -19.4), (-17.8, -14.6), (-11, -13)]
    )
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for couleur, epaisseur in ((lumiere("#A9B3D4"), 3.0), (lumiere("#F6F8FE"), 1.8)):
        painter.setPen(crayon(couleur, epaisseur))
        painter.drawPath(anse)
    painter.setPen(Qt.PenStyle.NoPen)

    # Panse évasée, sur un petit pied
    painter.setBrush(or_sombre)
    painter.drawEllipse(QPointF(0, -7.2), 7.2, 1.8)
    panse = QPainterPath(QPointF(-15.6, -26))
    panse.cubicTo(-15.2, -16, -10.5, -10, -6.6, -8)
    panse.quadTo(0, -6.2, 6.6, -8)
    panse.cubicTo(10.5, -10, 15.2, -16, 15.6, -26)
    panse.closeSubpath()
    painter.fillPath(panse, porcelaine(15.6))

    # Semis de roses, entre deux filets
    painter.save()
    painter.setClipPath(panse, Qt.ClipOperation.IntersectClip)
    painter.setPen(Qt.PenStyle.NoPen)
    feuille, moyen, clair = (lumiere(c) for c in ("#7FA58E", "#D583AC", "#F4C2D8"))
    violet = lumiere("#8F7BD0")
    for x, y, r in ((-8.4, -18.2, 1.5), (-0.6, -16.2, 2.1), (7.6, -18.4, 1.6)):
        painter.setBrush(feuille)
        for sens in (-1, 1):
            painter.drawEllipse(QPointF(x + sens * 1.7 * r, y + 0.5 * r), r, 0.42 * r)
        for i in range(5):
            angle = math.tau * i / 5
            painter.setBrush(clair if i % 2 else moyen)
            painter.drawEllipse(
                QPointF(x + 0.7 * r * math.cos(angle), y + 0.7 * r * math.sin(angle)),
                0.66 * r,
                0.66 * r,
            )
        painter.setBrush(moyen)
        painter.drawEllipse(QPointF(x, y), 0.45 * r, 0.45 * r)
    painter.setBrush(violet)
    for x, y in ((-4.6, -20.4), (3.4, -20.6), (-4.4, -13.2), (4.0, -13.0), (11.4, -21)):
        painter.drawEllipse(QPointF(x, y), 0.7, 0.7)
    painter.restore()

    # Bord doré et thé
    painter.setBrush(or_)
    painter.drawEllipse(QPointF(0, -26), 15.9, 4.0)
    painter.setBrush(lumiere("#F4F6FD"))
    painter.drawEllipse(QPointF(0, -25.9), 14.8, 3.3)
    the = QLinearGradient(-13, 0, 13, 0)
    the.setColorAt(0, lumiere("#9A4F22"))
    the.setColorAt(0.6, lumiere("#C9773A"))
    the.setColorAt(1, lumiere("#A95C2B"))
    painter.setBrush(the)
    painter.drawEllipse(QPointF(0, -25.3), 13.2, 2.6)
    painter.setBrush(translucide("#FFE7C4", 120))
    painter.drawEllipse(QPointF(-4.5, -25.8), 4.2, 0.8)
    painter.restore()


def dessiner_vapeur(
    painter: QPainter, pied: QPointF, u: float, nuit: float, temps: float
) -> None:
    """
    Vapeur qui monte doucement de la tasse, au bout de ce temps en secondes.

    pied : le même point que pour la tasse. Chaque volute est une file de bouffées
    fondues, qui s'élargissent et s'effacent en montant.
    """

    tache, bouffees = tache_floue(QColor("#FFFFFF").rgb(), 0.45), 15
    force = (58 - 14 * nuit) / 255

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    for rang, (depart, allure, phase) in enumerate(
        ((-4.0, 0.105, 0.0), (4.5, 0.085, 2.4))
    ):
        for i in range(bouffees):
            t = (i / bouffees + temps * allure) % 1.0
            onde = math.sin(5.2 * t - 0.75 * temps + phase) * (0.8 + 6.0 * t)
            onde += math.sin(9.5 * t - 0.4 * temps + 2 * phase) * 1.8 * t
            visible = math.sin(math.pi * t**0.62) ** 1.3 * (1 - 0.35 * t)
            painter.setOpacity(force * visible)
            centre = pied + QPointF(depart + onde, -27 - (46 + 6 * rang) * t) * u
            poser_tache(
                painter, tache, centre, (2.6 + 4.2 * t) * u, (4.2 + 3.6 * t) * u
            )
    painter.restore()


# 5 -- Appareil photo ----------------------------------------------------------


def dessiner_appareil_photo(
    painter: QPainter, coin: QPointF, u: float, lumiere: LumiereDuSalon
) -> None:
    """Vieil appareil photo ; coin : bas gauche du boîtier, u : échelle."""

    dessiner_ombre_posee(painter, coin + QPointF(32, -1) * u, 42 * u, 6 * u, 170)

    painter.save()
    painter.translate(coin)
    painter.scale(u, u)
    painter.rotate(-3)
    painter.setPen(Qt.PenStyle.NoPen)

    def arrondi(x: float, y: float, l: float, h: float, rayon: float) -> QPainterPath:
        forme = QPainterPath()
        forme.addRoundedRect(QRectF(x, y, l, h), rayon, rayon)
        return forme

    # Boîtier de cuir, puis capot de métal avec son viseur
    painter.fillPath(
        arrondi(0, -29, 58, 29, 5),
        degrade_haut_bas(-29, 0, (0, lumiere("#8A5A43")), (1, lumiere("#5A3528"))),
    )
    capot = arrondi(0, -32, 58, 10, 4).united(arrondi(17, -39, 24, 10, 3))
    painter.fillPath(
        capot,
        degrade_haut_bas(
            -39,
            -22,
            (0, lumiere("#F5F7FC")),
            (0.6, lumiere("#C3CBDB")),
            (1, lumiere("#8D97AF")),
        ),
    )
    painter.fillRect(QRectF(0.6, -4.5, 56.8, 2.6), lumiere("#AEB7CA"))
    for forme, couleur in (
        (arrondi(6, -34.7, 7, 3.4, 1.4), "#D65C6E"),
        (arrondi(45, -34.7, 8, 3.2, 1.4), "#8D97AF"),
        (arrondi(23, -36.4, 12, 6, 1.4), "#2B344C"),
        (arrondi(24.5, -35.4, 5, 4, 1), "#9CC4F0"),
    ):
        painter.fillPath(forme, lumiere(couleur))

    # Objectif
    centre = QPointF(29, -14.5)
    for rayon, couleur in (
        (13.2, "#5D6782"),
        (12.2, "#D9DFEA"),
        (10.2, "#7E89A3"),
        (9.2, "#1E2538"),
    ):
        painter.setBrush(lumiere(couleur))
        painter.drawEllipse(centre, rayon, rayon)
    verre = QRadialGradient(centre, 7.6, centre + QPointF(-2.6, -2.6))
    verre.setColorAt(0, lumiere("#8BA9E6"))
    verre.setColorAt(0.5, lumiere("#3E569C"))
    verre.setColorAt(1, lumiere("#151C38"))
    painter.setBrush(verre)
    painter.drawEllipse(centre, 7.6, 7.6)
    painter.setBrush(translucide("#FFFFFF", 200))
    painter.drawEllipse(centre + QPointF(-2.7, -2.9), 1.7, 1.4)
    painter.restore()
