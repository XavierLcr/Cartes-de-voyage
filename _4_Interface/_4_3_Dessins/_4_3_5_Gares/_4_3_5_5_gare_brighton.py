################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_5_Gares                                       #
# 4.3.5.5 – Petite gare balnéaire britannique                                  #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from datetime import datetime

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)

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
    LARGEUR,
    Y_NEZ,
    Y_PIED,
    ajuster_texte,
    colonne,
    ecrire,
    Gare,
    pan,
)


# 1 -- Petits éléments du bord de mer ------------------------------------------


def _dessiner_oyats(
    painter: QPainter, rng: random.Random, x: float, y: float, taille: float
) -> None:
    """Touffe d'oyats, les herbes des dunes."""
    for _ in range(13):
        dx, haut = rng.uniform(-1.0, 1.0), taille * rng.uniform(0.55, 1.0)
        brin = QPainterPath(QPointF(x + dx * taille * 0.12, y))
        brin.quadTo(
            x + dx * taille * 0.22, y - haut * 0.7, x + dx * taille * 0.62, y - haut
        )
        painter.setPen(QPen(melanger("#7F9A55", "#CDBF7C", rng.random()), 1.3))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(brin)


def _dessiner_sable(
    painter: QPainter, rng: random.Random, x1: float, x2: float, y: float, haut: float
) -> None:
    """Petite dune, adossée au quai."""
    dune = QPainterPath(QPointF(x1, y))
    dune.cubicTo(
        QPointF(x1 + (x2 - x1) * 0.28, y - haut * 0.2),
        QPointF(x1 + (x2 - x1) * 0.32, y - haut),
        QPointF((x1 + x2) / 2, y - haut),
    )
    dune.cubicTo(
        QPointF(x2 - (x2 - x1) * 0.32, y - haut),
        QPointF(x2 - (x2 - x1) * 0.28, y - haut * 0.2),
        QPointF(x2, y),
    )
    dune.closeSubpath()
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(degrade_haut_bas(y - haut, y, (0.0, "#F6E3B4"), (1.0, "#E2C68C")))
    painter.drawPath(dune)
    for _ in range(4):
        x = (x1 + x2) / 2 + rng.uniform(-0.28, 0.28) * (x2 - x1)
        _dessiner_oyats(painter, rng, x, y - haut * 0.45, haut * rng.uniform(1.3, 1.9))


def _dessiner_fanions(
    painter: QPainter,
    debut: tuple[float, float],
    fin: tuple[float, float],
    creux: float,
) -> None:
    """Guirlande de fanions colorés entre deux points."""
    couleurs = ("#D94F45", "#F4C84E", "#3F9E98", "#F6F1E4", "#3B73B0")

    def point(t: float) -> tuple[float, float]:
        x = debut[0] + (fin[0] - debut[0]) * t
        y = debut[1] + (fin[1] - debut[1]) * t + creux * 4 * t * (1 - t)
        return x, y

    n = max(2, round(abs(fin[0] - debut[0]) / 11))
    for i in range(n):
        (xa, ya), (xb, yb) = point((i + 0.14) / n), point((i + 0.86) / n)
        facette(
            painter,
            couleurs[i % len(couleurs)],
            (xa, ya),
            (xb, yb),
            ((xa + xb) / 2, (ya + yb) / 2 + 9.5),
        )
    trait(painter, "#5D6B70", 0.9, *(point(i / 24) for i in range(25)))


def _dessiner_mouette(painter: QPainter, x: float, y: float, sens: int) -> None:
    """Mouette posée, tournée vers la droite (`sens` 1) ou la gauche (-1)."""
    painter.save()
    painter.translate(x, y)
    painter.scale(sens, 1)

    for dx in (-1.0, 1.6):
        trait(painter, "#E59A3C", 0.9, (dx, 0), (dx, -5))
    corps = QPainterPath(QPointF(-12, -8))
    corps.quadTo(-2, -15, 5, -12)
    corps.quadTo(7, -4.5, -1, -4)
    corps.quadTo(-7, -4.4, -12, -8)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#FFFFFF"))
    painter.drawPath(corps)
    disque(painter, "#FFFFFF", 5.2, -14.4, 3.4)
    aile = QPainterPath(QPointF(-14, -8.4))
    aile.quadTo(-4, -14.4, 2.4, -10.4)
    aile.quadTo(-3, -6, -14, -8.4)
    painter.setBrush(QColor("#A9B6BE"))
    painter.drawPath(aile)
    facette(painter, "#2F383D", (-15.5, -8.2), (-9, -10.4), (-8.6, -8))
    facette(painter, "#EDA83A", (8.2, -15.2), (12.4, -13.6), (8.2, -12.8))
    disque(painter, "#20282C", 6.3, -15.2, 0.7)

    painter.restore()


def _dessiner_transat(painter: QPainter, x: float, couleur: str) -> None:
    """Chaise longue à toile rayée."""
    y = Y_NEZ - 6
    bois = "#B98A56"

    disque(painter, QColor(60, 40, 20, 55), x + 17, y, 20, 2.2)
    trait(painter, assombrir(bois, 0.2), 2.2, (x + 4, y), (x + 30, y - 21))

    # Toile, creusée entre le haut du dossier et l'avant de l'assise
    n = 7
    for i in range(n):
        t1, t2 = i / n, (i + 1) / n
        points = []
        for t in (t1, t2):
            xt = x + 1 + 31 * t
            points.append((xt, y - 33 + 24 * t + 9 * math.sin(math.pi * t)))
        (xa, ya), (xb, yb) = points
        ton = couleur if i % 2 == 0 else "#FBF6EA"
        facette(
            painter, ton, (xa, ya), (xb, yb), (xb + 2.6, yb - 3.6), (xa + 2.6, ya - 3.6)
        )
    trait(painter, bois, 2.4, (x + 1, y - 34), (x + 26, y))
    trait(painter, bois, 2.4, (x + 32, y - 10), (x + 9, y))


def _dessiner_lampadaire(
    painter: QPainter, x: float, allume: bool, metal: QColor
) -> None:
    """Lampadaire de promenade, à deux globes."""
    pied = Y_NEZ - 10

    disque(painter, QColor(60, 40, 20, 60), x + 3, pied + 0.5, 10, 2.2)
    bloc(painter, x - 5, pied - 10, x + 5, pied, colonne(x - 5, x + 5, metal), 1.4)
    bloc(
        painter,
        x - 3.4,
        pied - 18,
        x + 3.4,
        pied - 10,
        colonne(x - 3.4, x + 3.4, metal),
        1.4,
    )
    bloc(painter, x - 1.8, -170, x + 1.8, pied - 18, colonne(x - 1.8, x + 1.8, metal))
    disque(painter, metal, x, -112, 3.0, 2.2)
    trait(painter, metal, 1.6, (x, -168), (x, -178))
    disque(painter, "#E9C46A", x, -179, 2.2)

    for cote in (-1, 1):
        bras = QPainterPath(QPointF(x, -148))
        bras.cubicTo(
            QPointF(x + cote * 8, -140),
            QPointF(x + cote * 15, -144),
            QPointF(x + cote * 15, -153),
        )
        painter.setPen(QPen(metal, 2.0))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(bras)
        if allume:
            halo(painter, "#FFE1A0", x + cote * 15, -161, 28, 110)
        globe = QRadialGradient(QPointF(x + cote * 15 - 2.4, -164), 10)
        globe.setColorAt(0.0, QColor("#FFFFFF"))
        globe.setColorAt(1.0, QColor("#FFE3A6" if allume else "#C9D6DA"))
        disque(painter, QBrush(globe), x + cote * 15, -161, 7.4)
        bloc(painter, x + cote * 15 - 4, -155, x + cote * 15 + 4, -152, metal, 0.8)
        bloc(painter, x + cote * 15 - 2.4, -171, x + cote * 15 + 2.4, -168, metal, 0.8)


# 2 -- Pavillon balnéaire ------------------------------------------------------


class PavillonBalneaire:
    """
    Pavillon victorien : une tour d'horloge entre deux ailes à pignon, et une
    marquise de fonte à lambrequin de bois découpé.

    Il occupe `LARGEUR_PAVILLON` unités vers la droite et repose sur `Y_PIED`.
    """

    LARGEUR_PAVILLON = 372.0
    CENTRE = 186.0
    DEMI_TOUR = 36.0

    def __init__(
        self,
        couleur_mur: QColor | str = "#F5EDDC",
        couleur_brique: QColor | str = "#B9694D",
        couleur_metal: QColor | str = "#2F7F86",
        couleur_toit: QColor | str = "#5F7F8E",
        couleur_verre: QColor | str = "#A9D0DA",
        couleur_accent: QColor | str = "#D94F45",
    ):
        self.couleur_mur = QColor(couleur_mur)
        self.couleur_brique = QColor(couleur_brique)
        self.couleur_metal = QColor(couleur_metal)
        self.couleur_toit = QColor(couleur_toit)
        self.couleur_verre = QColor(couleur_verre)
        self.couleur_accent = QColor(couleur_accent)

    # 2.1 -- Murs, toits et baies ----------------------------------------------

    def _bardage(self, painter: QPainter, contour: QPainterPath) -> None:
        """Remplit un contour de planches horizontales peintes en clair."""
        cadre = contour.boundingRect()
        painter.save()
        painter.setClipPath(contour, Qt.ClipOperation.IntersectClip)
        painter.fillRect(cadre, self.couleur_mur)
        y = cadre.bottom()
        while y > cadre.top():
            bloc(
                painter,
                cadre.left(),
                y - 1.3,
                cadre.right(),
                y,
                assombrir(self.couleur_mur, 0.14),
            )
            y -= 6
        painter.restore()

    def _brique(self, painter: QPainter, x1: float, x2: float, y1: float) -> None:
        """Soubassement de brique, à couronnement clair."""
        bloc(painter, x1, y1, x2, Y_PIED, pan(y1, Y_PIED, self.couleur_brique))
        joint = avec_alpha("#F2DCC6", 110)
        y, rang = Y_PIED - 4.6, 0
        while y > y1:
            trait(painter, joint, 0.6, (x1 + 0.5, y), (x2 - 0.5, y))
            x = x1 + (4 if rang % 2 else 9)
            while x < x2:
                trait(painter, joint, 0.6, (x, y), (x, min(y + 4.6, Y_PIED)))
                x += 10
            y, rang = y - 4.6, rang + 1
        bloc(
            painter,
            x1 - 1.5,
            y1 - 2.4,
            x2 + 1.5,
            y1 + 1,
            eclaircir(self.couleur_mur, 0.3),
            0.6,
        )

    def _toit(
        self, painter: QPainter, rng: random.Random, x1: float, x2: float
    ) -> None:
        """Pan d'écailles d'ardoise, avec sa crête de fonte."""
        y1, y2 = -194.0, -152.0
        pente = 16.0
        contour = QPainterPath(QPointF(x1 - 8, y2))
        for x, y in ((x1 + pente, y1), (x2 - pente, y1), (x2 + 8, y2)):
            contour.lineTo(x, y)
        contour.closeSubpath()

        painter.save()
        painter.setClipPath(contour, Qt.ClipOperation.IntersectClip)
        painter.fillRect(contour.boundingRect(), self.couleur_toit)
        ombre = assombrir(self.couleur_toit, 0.35)
        for rang in range(8, -1, -1):
            y = y1 + rang * 5.4
            for i in range(int((x2 - x1 + 16) / 6) + 2):
                x = x1 - 8 + (i - (0.5 if rang % 2 else 0)) * 6
                ton = melanger(
                    self.couleur_toit,
                    rng.choice(("#8FB0BC", "#3F5966")),
                    rng.uniform(0.0, 0.5),
                )
                bloc(painter, x + 0.3, y - 2, x + 5.7, y + 5.4, ombre, 2.7)
                bloc(painter, x + 0.3, y - 3, x + 5.7, y + 4.4, ton, 2.7)
        painter.restore()

        # Crête, puis corniche
        fonte = self.couleur_metal
        trait(painter, fonte, 2.2, (x1 + pente, y1), (x2 - pente, y1))
        x = x1 + pente + 3
        while x < x2 - pente:
            trait(painter, fonte, 1.0, (x, y1), (x, y1 - 6))
            disque(painter, fonte, x, y1 - 6.4, 1.4)
            x += 6
        bloc(
            painter,
            x1 - 8,
            y2 - 1.6,
            x2 + 8,
            y2 + 3.4,
            pan(y2 - 2, y2 + 4, "#FFFDF6"),
            1,
        )

    def _fenetre(
        self,
        painter: QPainter,
        x: float,
        demi: float,
        y1: float,
        y2: float,
        store: str | None = None,
    ) -> None:
        """Haute fenêtre à guillotine, au cadre blanc ; `store` : toile rayée."""
        bloc(painter, x - demi - 4, y1 - 4, x + demi + 4, y2 + 1, "#FFFDF6", 1)
        bloc(
            painter,
            x - demi,
            y1,
            x + demi,
            y2,
            degrade_haut_bas(
                y1,
                y2,
                (0.0, eclaircir(self.couleur_verre, 0.35)),
                (0.5, self.couleur_verre),
                (1.0, assombrir(self.couleur_verre, 0.45)),
            ),
        )
        facette(
            painter,
            QColor(255, 255, 255, 80),
            (x - demi * 0.2, y1),
            (x + demi * 0.6, y1),
            (x - demi * 0.4, y2),
            (x - demi, y2),
            (x - demi, y1 + (y2 - y1) * 0.45),
        )
        milieu = (y1 + y2) / 2
        trait(painter, "#FFFDF6", 2.0, (x - demi, milieu), (x + demi, milieu))
        trait(painter, "#FFFDF6", 1.2, (x, y1), (x, y2))
        bloc(
            painter,
            x - demi - 6,
            y2,
            x + demi + 6,
            y2 + 3.2,
            pan(y2, y2 + 3, "#FFFDF6"),
            0.6,
        )

        if store is not None:
            n = 6
            for i in range(n):
                a, b = i / n, (i + 1) / n
                h1, h2 = x - demi - 5, x + demi + 5
                b1, b2 = h1 - 4, h2 + 4
                ton = store if i % 2 == 0 else "#FFFDF6"
                facette(
                    painter,
                    ton,
                    (h1 + (h2 - h1) * a, y1 - 6),
                    (h1 + (h2 - h1) * b, y1 - 6),
                    (b1 + (b2 - b1) * b, y1 + 9),
                    (b1 + (b2 - b1) * a, y1 + 9),
                )
                disque(
                    painter,
                    ton,
                    b1 + (b2 - b1) * (a + b) / 2,
                    y1 + 9,
                    (b2 - b1) / n / 2,
                    3,
                )

    def _aile(
        self, painter: QPainter, rng: random.Random, x1: float, x2: float
    ) -> None:
        """Aile basse, avec deux fenêtres et un pignon au milieu du toit."""
        milieu = (x1 + x2) / 2

        mur = QPainterPath()
        mur.addRect(QRectF(x1, -152, x2 - x1, Y_PIED + 152))
        self._bardage(painter, mur)
        self._brique(painter, x1, x2, -72)
        for x in (x1, x2 - 7):
            bloc(painter, x, -150, x + 7, -72, pan(-150, -72, "#FFFDF6"))
        for dx in (-32, 32):
            self._fenetre(
                painter, milieu + dx, 13, -112, -76, "#D94F45" if dx < 0 else "#3F9E98"
            )

        # Affiche entre les deux fenêtres
        bloc(painter, milieu - 10, -112, milieu + 10, -80, "#3D5A66", 0.8)
        bloc(
            painter,
            milieu - 8.6,
            -110.6,
            milieu + 8.6,
            -81.4,
            degrade_haut_bas(
                -110,
                -82,
                (0.0, "#8ED0E6"),
                (0.55, "#4AA8C4"),
                (0.56, "#F6DDA0"),
                (1.0, "#EBC67C"),
            ),
        )
        disque(painter, "#FFF1B8", milieu + 3.6, -105, 3)
        facette(
            painter,
            "#FFFFFF",
            (milieu - 3, -95.6),
            (milieu - 3, -106),
            (milieu + 3, -95.6),
        )
        facette(
            painter,
            "#D94F45",
            (milieu - 5.4, -95),
            (milieu + 4.6, -95),
            (milieu + 2.4, -92.4),
            (milieu - 3.6, -92.4),
        )

        self._toit(painter, rng, x1, x2)

        # Pignon, à planches de rive festonnées
        demi, faite, bas = 34.0, -214.0, -154.0
        pignon = QPainterPath(QPointF(milieu - demi, bas))
        pignon.lineTo(milieu - demi, bas - 14)
        pignon.lineTo(milieu, faite)
        pignon.lineTo(milieu + demi, bas - 14)
        pignon.lineTo(milieu + demi, bas)
        pignon.closeSubpath()
        self._bardage(painter, pignon)
        self._fenetre(painter, milieu, 9.5, -181, -160)

        for cote in (-1, 1):
            for k in range(7):
                t = (k + 0.5) / 7
                disque(
                    painter,
                    "#FFFDF6",
                    milieu + cote * (demi + 4) * t,
                    faite + 3 + (bas - 12 - faite) * t,
                    3.0,
                )
        rive = (
            (milieu - demi - 6, bas - 9),
            (milieu, faite - 3),
            (milieu + demi + 6, bas - 9),
        )
        trait(painter, QColor(50, 60, 60, 60), 6.4, *((x, y + 1.6) for x, y in rive))
        trait(painter, "#FFFDF6", 5.0, *rive)
        trait(painter, self.couleur_metal, 2.2, *((x, y - 3) for x, y in rive))
        trait(
            painter, self.couleur_metal, 1.8, (milieu, faite - 5), (milieu, faite - 17)
        )
        disque(painter, self.couleur_metal, milieu, faite - 12, 2.4)
        bloc(
            painter,
            milieu - demi - 1,
            bas - 1.4,
            milieu + demi + 1,
            bas + 2,
            "#FFFDF6",
            0.6,
        )

    # 2.2 -- Tour et marquise --------------------------------------------------

    def _tour(self, painter: QPainter, rng: random.Random) -> None:
        """Tour d'horloge, coiffée d'un toit de cuivre et d'une girouette."""
        c, d = self.CENTRE, self.DEMI_TOUR
        blanc = "#FFFDF6"

        mur = QPainterPath()
        mur.addRect(QRectF(c - d, -236, 2 * d, Y_PIED + 236))
        self._bardage(painter, mur)
        bloc(
            painter,
            c + d - 14,
            -236,
            c + d,
            Y_PIED,
            degrade_gauche_droite(
                c + d - 14,
                c + d,
                (0.0, QColor(60, 50, 40, 0)),
                (1.0, QColor(60, 50, 40, 46)),
            ),
        )
        self._brique(painter, c - d, c + d, -72)
        for x in (c - d - 1, c + d - 7):
            bloc(painter, x, -236, x + 8, -72, pan(-236, -72, blanc), 0.6)
        for y in (-184, -146):
            bloc(painter, c - d - 3, y, c + d + 3, y + 5, pan(y, y + 5, blanc), 0.8)

        # Fenêtres jumelles et enseigne
        for dx in (-12, 12):
            self._fenetre(painter, c + dx, 7, -172, -152)

        # Double porte
        bloc(painter, c - 20, -114, c + 20, Y_PIED, blanc, 3)
        bloc(
            painter,
            c - 16,
            -110,
            c + 16,
            Y_PIED,
            pan(-110, Y_PIED, self.couleur_metal),
            2,
        )
        for cote in (-1, 1):
            a, b = sorted((c + cote * 2.6, c + cote * 13.4))
            bloc(painter, a, -106, b, -78, pan(-106, -78, self.couleur_verre), 1)
            bloc(painter, a, -73, b, Y_PIED - 4, assombrir(self.couleur_metal, 0.25), 1)
            disque(painter, "#E9C46A", c + cote * 2.2, -75.4, 1.2)

        # Horloge
        y, r = -210.0, 17.0
        disque(painter, assombrir(self.couleur_mur, 0.3), c + 0.8, y + 1.4, r + 3.4)
        disque(painter, self.couleur_metal, c, y, r + 3)
        disque(painter, "#E9C46A", c, y, r + 0.8)
        disque(painter, "#FFFEF8", c, y, r)
        for k in range(12):
            a = k * math.pi / 6
            debut = 0.68 if k % 3 == 0 else 0.80
            trait(
                painter,
                "#22303A",
                1.8 if k % 3 == 0 else 1.0,
                (c + r * debut * math.sin(a), y - r * debut * math.cos(a)),
                (c + r * 0.90 * math.sin(a), y - r * 0.90 * math.cos(a)),
            )
        maintenant = datetime.now()
        minute = maintenant.minute / 60
        for tour, longueur, large in (
            ((maintenant.hour % 12 + minute) / 12, 0.50, 2.4),
            (minute, 0.76, 1.6),
        ):
            a = tour * 2 * math.pi
            trait(
                painter,
                "#1C262D",
                large,
                (c, y),
                (c + r * longueur * math.sin(a), y - r * longueur * math.cos(a)),
            )
        disque(painter, self.couleur_accent, c, y, 1.8)

        # Toit galbé, sur une corniche à modillons
        cuivre = melanger(self.couleur_metal, "#8FD0C4", 0.42)
        bloc(painter, c - d - 8, -240, c + d + 8, -234, pan(-240, -234, blanc), 1)
        for k in range(9):
            x = c - d - 2 + k * (2 * d + 4) / 8
            bloc(painter, x - 1.8, -234, x + 1.8, -230, blanc, 0.4)
        toit = QPainterPath(QPointF(c - d - 9, -239.5))
        toit.cubicTo(
            QPointF(c - d + 8, -246), QPointF(c - 13, -264), QPointF(c - 7, -286)
        )
        toit.lineTo(c + 7, -286)
        toit.cubicTo(
            QPointF(c + 13, -264), QPointF(c + d - 8, -246), QPointF(c + d + 9, -239.5)
        )
        toit.closeSubpath()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(
            degrade_gauche_droite(
                c - d,
                c + d,
                (0.0, assombrir(cuivre, 0.10)),
                (0.38, eclaircir(cuivre, 0.30)),
                (1.0, assombrir(cuivre, 0.36)),
            )
        )
        painter.drawPath(toit)
        for k in (-0.6, -0.2, 0.2, 0.6):
            arete = QPainterPath(QPointF(c + k * (d + 8), -239.5))
            arete.quadTo(c + k * 16, -258, c + k * 7, -286)
            painter.setPen(QPen(avec_alpha(assombrir(cuivre, 0.45), 130), 0.9))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(arete)

        # Lanternon et girouette
        bloc(painter, c - 9, -289, c + 9, -285, pan(-289, -285, blanc), 0.8)
        for dx in (-5.4, 0, 5.4):
            bloc(painter, c + dx - 1.1, -299, c + dx + 1.1, -289, blanc)
        facette(painter, cuivre, (c - 9, -298.5), (c, -309), (c + 9, -298.5))
        trait(painter, "#3A464B", 1.4, (c, -308), (c, -325))
        trait(painter, "#3A464B", 1.4, (c - 9, -318), (c + 9, -318))
        facette(painter, "#3A464B", (c + 8, -321), (c + 13, -318), (c + 8, -315))
        facette(painter, "#3A464B", (c - 13, -321.5), (c - 7, -318), (c - 13, -314.5))

    def _marquise(self, painter: QPainter, x1: float, x2: float) -> None:
        """Marquise vitrée sur colonnes de fonte, bordée d'un lambrequin rayé."""
        fonte = self.couleur_metal
        y1, y2 = -142.0, -124.0
        pied = Y_NEZ - 9

        # Colonnes et consoles ajourées, alignées sur les murs du pavillon
        for x in (x1 + 10, 144, 228, x2 - 10):
            disque(painter, QColor(60, 40, 20, 60), x + 3, pied, 7, 1.8)
            bloc(
                painter,
                x - 4.4,
                pied - 9,
                x + 4.4,
                pied,
                colonne(x - 4.4, x + 4.4, fonte),
                1,
            )
            bloc(
                painter,
                x - 2.2,
                y2,
                x + 2.2,
                pied - 9,
                colonne(x - 2.2, x + 2.2, fonte),
            )
            bloc(painter, x - 3.8, -103, x + 3.8, -100.4, "#E9C46A", 0.8)
            for cote in (-1, 1):
                console = QPainterPath(QPointF(x, -100))
                console.quadTo(x + cote * 2, -114, x + cote * 15, -115)
                painter.setPen(QPen(fonte, 1.8))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawPath(console)
                painter.drawEllipse(QPointF(x + cote * 5.4, -110.6), 2.4, 2.4)

        # Verrière inclinée
        facette(
            painter,
            degrade_haut_bas(
                y1,
                y2,
                (0.0, QColor(222, 240, 243, 235)),
                (1.0, QColor(152, 196, 206, 235)),
            ),
            (x1 + 6, y1),
            (x2 - 6, y1),
            (x2, y2),
            (x1, y2),
        )
        n = round((x2 - x1) / 12)
        for i in range(n + 1):
            t = i / n
            trait(
                painter,
                "#FFFDF6",
                1.0,
                (x1 + 6 + (x2 - x1 - 12) * t, y1),
                (x1 + (x2 - x1) * t, y2),
            )
        trait(painter, fonte, 1.8, (x1 + 6, y1), (x2 - 6, y1))

        # Lambrequin de lames, alternativement vertes et crème
        n = 2 * round((x2 - x1) / 12) + 1
        pas = (x2 - x1) / n
        for i in range(n):
            x = x1 + i * pas
            ton = fonte if i % 2 == 0 else QColor("#FFFDF6")
            facette(
                painter,
                pan(y2, y2 + 12, ton),
                (x, y2),
                (x + pas, y2),
                (x + pas, y2 + 7.5),
                (x + pas / 2, y2 + 12),
                (x, y2 + 7.5),
            )
        bloc(painter, x1 - 2, y2 - 1.6, x2 + 2, y2 + 1.8, assombrir(fonte, 0.2), 1)

    def peindre(self, painter: QPainter, x: float) -> None:
        """Dessine le pavillon, dont le bord gauche est en `x`."""
        rng = random.Random(83)
        c, d, droite = self.CENTRE, self.DEMI_TOUR, self.LARGEUR_PAVILLON
        painter.save()
        painter.translate(x, 0.0)

        bloc(
            painter,
            2,
            Y_PIED - 2,
            droite,
            Y_PIED + 7,
            degrade_haut_bas(
                Y_PIED - 2,
                Y_PIED + 7,
                (0.0, QColor(60, 40, 20, 105)),
                (1.0, QColor(60, 40, 20, 0)),
            ),
        )
        self._aile(painter, rng, 8, c - d)
        self._aile(painter, rng, c + d, droite - 8)
        self._tour(painter, rng)

        # Hortensias de part et d'autre de la porte
        for xf in (c - 30, c + 30):
            facette(
                painter,
                pan(-64, Y_PIED + 2, "#C9764F"),
                (xf - 8, -64),
                (xf + 8, -64),
                (xf + 6, Y_PIED + 3),
                (xf - 6, Y_PIED + 3),
            )
            for couleur, nombre in (("#4E8A4A", 14), ("#6E8FD8", 9), ("#E08AB4", 6)):
                for _ in range(nombre):
                    disque(
                        painter,
                        couleur,
                        xf + rng.uniform(-9, 9),
                        -69 + rng.uniform(-7, 5),
                        rng.uniform(2.2, 3.4),
                    )

        self._marquise(painter, -2, droite + 2)

        for cote in (-1, 1):
            _dessiner_fanions(painter, (c + cote * d, -231), (c + cote * 181, -157), 9)

        painter.restore()


# 3 -- Panneau et sémaphore ----------------------------------------------------


class PanneauBritannique:
    """
    Panneau bleu marine, avec la plaque de progression.

    Les deux plaques partagent la même poutre, la même hauteur et le même
    encadrement. Elles dépassent au-dessus du train à quai.
    """

    Y_HAUT = -206.0
    Y_BAS = -148.0
    LARGEUR_MAX = 296.0

    def __init__(
        self,
        couleur_fond: QColor | str = "#17375E",
        couleur_texte: QColor | str = "#FBF6E8",
        couleur_bord: QColor | str = "#F3E7CB",
        couleur_metal: QColor | str = "#2F7F86",
    ):
        self.couleur_fond = QColor(couleur_fond)
        self.couleur_texte = QColor(couleur_texte)
        self.couleur_bord = QColor(couleur_bord)
        self.couleur_metal = QColor(couleur_metal)

    def _plaque(
        self, painter: QPainter, rect: QRectF, lignes: list, police: QFont
    ) -> None:
        """Plaque émaillée, cernée d'un double filet crème."""
        x1, y1, x2, y2 = rect.left(), rect.top(), rect.right(), rect.bottom()

        bloc(painter, x1 + 1.5, y1 + 2, x2 + 2.5, y2 + 3, QColor(20, 30, 40, 60), 6)
        bloc(painter, x1, y1, x2, y2, self.couleur_bord, 6)
        bloc(painter, x1 + 3, y1 + 3, x2 - 3, y2 - 3, pan(y1, y2, self.couleur_fond), 4)
        painter.setPen(QPen(avec_alpha(self.couleur_bord, 210), 1.0))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(rect.adjusted(6.4, 6.4, -6.4, -6.4), 2.4, 2.4)
        ecrire(painter, rect, lignes, police, self.couleur_texte)

    def peindre(
        self, painter: QPainter, centre: float, nom: str, progression: str | None
    ) -> float:
        """Dessine l'ensemble centré sur `centre` et renvoie son bord droit."""
        haut, bas = self.Y_HAUT, self.Y_BAS
        lignes, police, occupee = ajuster_texte(
            nom.upper(), "Segoe UI", self.LARGEUR_MAX - 38, 42, 28
        )
        large = max(168.0, occupee + 42)
        cote = 72.0 if progression else 0.0
        ecart = 9.0 if progression else 0.0
        x1 = centre - (large + ecart + cote) / 2
        x2 = x1 + large + ecart + cote

        # Deux colonnes de fonte et leurs volutes
        fonte = self.couleur_metal
        for x, sens in ((x1 + 24, 1), (x2 - 24, -1)):
            disque(painter, QColor(60, 40, 20, 60), x + 3, Y_NEZ - 9, 10, 2.2)
            bloc(
                painter,
                x - 5.4,
                Y_NEZ - 20,
                x + 5.4,
                Y_NEZ - 9,
                colonne(x - 5.4, x + 5.4, fonte),
                1.4,
            )
            bloc(
                painter,
                x - 3,
                haut - 9,
                x + 3,
                Y_NEZ - 20,
                colonne(x - 3, x + 3, fonte),
            )
            disque(painter, "#E9C46A", x, haut - 12, 3.6)
            volute = QPainterPath(QPointF(x, bas + 24))
            volute.quadTo(x + sens * 2, bas + 7, x + sens * 20, bas + 6)
            painter.setPen(QPen(fonte, 2.0))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(volute)
            painter.drawEllipse(QPointF(x + sens * 7.6, bas + 11), 3, 3)
        for y in (haut - 7, bas + 2.4):
            bloc(painter, x1 + 6, y, x2 - 6, y + 4, pan(y, y + 4, fonte), 1)

        self._plaque(painter, QRectF(x1, haut, large, bas - haut), lignes, police)
        if progression:
            lignes, police, _ = ajuster_texte(
                progression, "Segoe UI", cote - 22, 42, 26
            )
            self._plaque(
                painter, QRectF(x2 - cote, haut, cote, bas - haut), lignes, police
            )

        return x2


class SemaphoreBritannique:
    """
    Sémaphore à bras rouge, comme sur les anciennes lignes anglaises.

    Bras horizontal : arrêt. Bras abaissé : voie libre.
    """

    def __init__(self, couleur_mat: QColor | str = "#FBF8EF"):
        self.couleur_mat = QColor(couleur_mat)

    def peindre(self, painter: QPainter, x: float, etat: str) -> None:
        """Dessine le mât au pied de `x`, dans l'état demandé."""
        libre = etat == "vert"
        pied, noir = Y_NEZ - 9, "#2A3236"
        y = -194.0

        disque(painter, QColor(60, 40, 20, 60), x + 3, pied, 10, 2.2)
        bloc(painter, x - 6, pied - 6, x + 6, pied, colonne(x - 6, x + 6, "#8C949A"), 1)
        bloc(
            painter,
            x - 3.2,
            -208,
            x + 3.2,
            -70,
            colonne(x - 3.2, x + 3.2, self.couleur_mat),
        )
        bloc(painter, x - 3.2, -70, x + 3.2, pied - 6, colonne(x - 3.2, x + 3.2, noir))
        bloc(painter, x - 4.6, -211, x + 4.6, -207, noir, 0.8)
        trait(painter, noir, 2.6, (x, -211), (x, -221))
        disque(painter, "#D94F45", x, -217, 3.4)

        # Échelle et tringle de commande
        for xe in (x + 6, x + 12):
            trait(painter, noir, 1.1, (xe, -178), (xe, pied - 1))
        for k in range(19):
            trait(painter, noir, 0.8, (x + 6, -174 + 7 * k), (x + 12, -174 + 7 * k))
        trait(painter, noir, 0.9, (x - 5, -190), (x - 5, pied - 2))

        # Lampe derrière les verres colorés du bras
        painter.save()
        painter.translate(x, y)
        painter.rotate(-45.0 if libre else 0.0)
        bloc(painter, -43, -6.2, -3, 6.2, pan(-6, 6, "#D94F45"), 0.8)
        bloc(painter, -36, -6.2, -30, 6.2, "#FFFDF6")
        bloc(painter, -4, -5, 14, 5, noir, 3)
        disque(painter, "#7A2B26" if libre else "#FF6A58", 9.6, -1.6, 3.4)
        painter.restore()

        lueur = "#52D07C" if libre else "#FF6A58"
        halo(painter, lueur, x + 9.6, y - 1.6, 20, 130)
        disque(painter, lueur, x + 9.6, y - 1.6, 3.2)
        disque(painter, "#4C565B", x, y, 3.0)


# 4 -- Petite gare balnéaire britannique ---------------------------------------


class GareBalneaireBritannique(Gare):
    """
    Petite gare anglaise de bord de mer, inspirée de Brighton.

    Un pavillon victorien ouvert sur la plage, un quai de planches comme une
    jetée, un sémaphore et des transats. Elle ne masque ni le paysage, ni les
    rails : la mer reste visible derrière sa balustrade.

    Tout se trouve derrière le train : `peindre_avant` ne dessine rien.
    """

    HAUTEUR = 330.0
    REMPLIT_LA_SCENE = False

    masque_paysage = False

    def __init__(
        self,
        couleur_metal: QColor | str = "#2F7F86",
        couleur_quai: QColor | str = "#C9A778",
        couleur_bord_quai: QColor | str = "#F6EEDC",
        lampes_allumees: bool = False,
        etat_feu: str = "rouge",
    ):
        self.couleur_metal = QColor(couleur_metal)
        self.couleur_quai = QColor(couleur_quai)
        self.couleur_bord_quai = QColor(couleur_bord_quai)

        self.lampes_allumees = lampes_allumees
        self.etat_feu = etat_feu

        self.pavillon = PavillonBalneaire(couleur_metal=self.couleur_metal)
        self.panneau = PanneauBritannique(couleur_metal=self.couleur_metal)
        self.semaphore = SemaphoreBritannique()

    # 4.1 -- Dessin arrière ----------------------------------------------------

    def _dessiner_balustrade(self, painter: QPainter, x1: float, x2: float) -> None:
        """Balustrade blanche de jetée, à croisillons."""
        y1, y2 = Y_PIED - 25, Y_PIED + 1
        n = max(1, round((x2 - x1) / 31))
        pas = (x2 - x1) / n

        for i in range(n):
            a, b = x1 + i * pas, x1 + (i + 1) * pas
            for debut, fin in (((a, y1 + 4), (b, y2 - 4)), ((a, y2 - 4), (b, y1 + 4))):
                trait(painter, "#E3E6E2", 1.4, debut, fin)
        for y, epais in ((y1, 3.4), (y2 - 5, 2.2)):
            bloc(painter, x1, y, x2, y + epais, pan(y, y + epais, "#FFFDF6"), 0.8)
        for i in range(n + 1):
            x = x1 + i * pas
            bloc(
                painter,
                x - 2.2,
                y1 - 3,
                x + 2.2,
                y2,
                colonne(x - 2.2, x + 2.2, "#F4F1E8"),
                0.8,
            )
            disque(painter, self.couleur_metal, x, y1 - 4.4, 2.4)

    def _dessiner_bouee(self, painter: QPainter, x: float, y: float) -> None:
        """Bouée de sauvetage accrochée à la balustrade."""
        for epais, couleur in ((6.4, "#C9C4B8"), (5.4, "#FFFDF6")):
            painter.setPen(QPen(QColor(couleur), epais))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(QPointF(x, y), 8.4, 8.4)
        painter.setPen(QPen(QColor("#D94F45"), 5.4, cap=Qt.PenCapStyle.FlatCap))
        for angle in (45, 135, 225, 315):
            painter.drawArc(
                QRectF(x - 8.4, y - 8.4, 16.8, 16.8), (angle - 20) * 16, 40 * 16
            )

    def _dessiner_quai(self, painter: QPainter, rng: random.Random) -> None:
        """Quai de planches sur pilotis, dont les bouts rejoignent le sable."""
        x1, x2, pente = 4.0, LARGEUR - 4.0, 36.0
        bois = self.couleur_quai
        contour = (
            (x1, Y_PIED + 22),
            (x1 + pente, Y_PIED),
            (x2 - pente, Y_PIED),
            (x2, Y_PIED + 22),
            (x2, -8),
            (x2 - pente, Y_NEZ),
            (x1 + pente, Y_NEZ),
            (x1, -8),
        )
        facette(
            painter,
            degrade_haut_bas(
                Y_PIED,
                Y_NEZ,
                (0.0, assombrir(bois, 0.12)),
                (1.0, eclaircir(bois, 0.16)),
            ),
            *contour,
        )

        # Planches, chacune un peu différente
        x = x1 + pente
        while x < x2 - pente:
            large = min(9.0, x2 - pente - x)
            ton = melanger(
                bois, rng.choice(("#EAD2A6", "#8E6C47")), rng.uniform(0.0, 0.4)
            )
            bloc(painter, x, Y_PIED, x + large, Y_NEZ, avec_alpha(ton, 170))
            trait(
                painter,
                avec_alpha(assombrir(bois, 0.55), 120),
                0.7,
                (x, Y_PIED),
                (x, Y_NEZ),
            )
            x += 9.0

        # Dessous sombre, pilotis et croix de renfort
        facette(
            painter,
            degrade_haut_bas(Y_NEZ, 3, (0.0, "#4A3B2C"), (1.0, "#8D7450")),
            (x1, -8),
            (x1 + pente, Y_NEZ),
            (x2 - pente, Y_NEZ),
            (x2, -8),
            (x2, 3),
            (x1, 3),
        )
        n = 22
        pas = (x2 - x1 - 2 * pente) / n
        for i in range(n):
            a = x1 + pente + i * pas
            for debut, fin in (((a, -24), (a + pas, -3)), ((a, -3), (a + pas, -24))):
                trait(painter, "#A88A60", 1.8, debut, fin)
        for i in range(n + 1):
            x = x1 + pente + i * pas
            bloc(
                painter,
                x - 3.4,
                Y_NEZ,
                x + 3.4,
                3,
                colonne(x - 3.4, x + 3.4, "#C4A373"),
            )

        # Rive peinte
        for debut, fin in (
            ((x1, -8), (x1 + pente, Y_NEZ)),
            ((x2 - pente, Y_NEZ), (x2, -8)),
        ):
            trait(painter, self.couleur_bord_quai, 4.6, debut, fin)
        bloc(
            painter,
            x1 + pente,
            Y_NEZ - 3,
            x2 - pente,
            Y_NEZ + 4.4,
            pan(Y_NEZ - 3, Y_NEZ + 4, self.couleur_bord_quai),
            0.8,
        )
        bloc(
            painter,
            x1 + pente,
            Y_NEZ + 4.4,
            x2 - pente,
            Y_NEZ + 6.2,
            self.couleur_metal,
            0.4,
        )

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

        rng = random.Random(64)
        self._ouvrir(painter, rect, y_rail)

        self._dessiner_quai(painter, rng)
        self._dessiner_balustrade(painter, 42, 90)
        self._dessiner_balustrade(painter, 454, LARGEUR - 42)
        self._dessiner_bouee(painter, 872, Y_PIED - 13)
        self.pavillon.peindre(painter, 86.0)

        _dessiner_lampadaire(painter, 40, self.lampes_allumees, self.couleur_metal)
        _dessiner_lampadaire(painter, 948, self.lampes_allumees, self.couleur_metal)
        _dessiner_transat(painter, 60, "#D94F45")
        _dessiner_transat(painter, 98, "#3B73B0")

        # Sable et oyats au pied des deux pentes
        _dessiner_sable(painter, rng, -14, 58, 3, 15)
        _dessiner_sable(painter, rng, LARGEUR - 58, LARGEUR + 14, 3, 15)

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
        """Dessine le nom de la gare, la progression et le sémaphore."""
        if rect.width() <= 0 or rect.height() <= 0:
            return

        progression = f"{i}/{n}" if i is not None and n is not None else None

        self._ouvrir(painter, rect, y_rail)
        droite = self.panneau.peindre(painter, 664.0, nom_pays, progression)
        _dessiner_mouette(painter, droite - 52, self.panneau.Y_HAUT - 7, -1)
        self.semaphore.peindre(painter, 908, self.etat_feu)
        painter.restore()

    # Dessin avant
