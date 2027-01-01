################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_5                                #
# Onglet 4.5.4 – Champs : une parcelle par lieu de vie                         #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from PyQt6.QtCore import QPointF, QRectF, QSizeF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath

from _0_Utilitaires._0_02_couleurs import melanger
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_2_cadre import (
    Cadre,
    Images,
)
from _4_Interface._4_3_Dessins._4_3_0_outils import courbe, crayon
from _4_Interface._4_3_Dessins._4_3_6_Paysages._4_3_6_0_outils import dessiner_arbre
from _4_Interface._4_3_Dessins._4_3_6_Paysages._4_3_6_1_campagne import (
    dessiner_botte,
    dessiner_peuplier,
    dessiner_vache,
)

# Culture et maison de chaque lieu de vie, dans l'ordre des emménagements
CULTURES = ("pre", "tournesols", "lavande", "ble", "vigne")
MAISONS = ("ferme", "bretonne", "mas", "colombages", "ville")

# Terrain des périodes dont on ne connaît pas le lieu de vie
LANDE = "lande"

# Couleurs du sol, du fond à l'avant
SOLS = {
    "pre": ("#A9D478", "#74B150"),
    "tournesols": ("#8DB85A", "#4F8038"),
    "lavande": ("#BCC596", "#9AA672"),
    "ble": ("#F0D47C", "#D9AC4B"),
    "vigne": ("#DCC79A", "#BFA06C"),
    LANDE: ("#C3C99C", "#97A574"),
}

# Ce qui se trouve dans une parcelle : place dans la largeur, sujet, taille, distance
# (0 au fond, 1 à l'avant) et largeur à partir de laquelle on le voit
GARNITURES = {
    "pre": (
        (0.86, "arbre", 34, 0.16, 90),
        (0.63, "vache", 9, 0.52, 150),
        (0.72, "vache", 8, 0.34, 190),
        (0.26, "arbre", 28, 0.06, 240),
        (0.40, "vache", 9, 0.60, 330),
    ),
    "tournesols": (
        (0.88, "arbre", 30, 0.05, 110),
        (0.30, "peuplier", 40, 0.03, 260),
        (0.34, "peuplier", 34, 0.03, 280),
    ),
    "lavande": (
        (0.86, "cypres", 36, 0.05, 90),
        (0.91, "cypres", 28, 0.08, 130),
        (0.28, "cypres", 32, 0.04, 260),
    ),
    "ble": (
        (0.84, "botte", 11, 0.50, 90),
        (0.70, "botte", 9, 0.30, 170),
        (0.30, "arbre", 30, 0.04, 250),
        (0.40, "botte", 10, 0.55, 330),
    ),
    "vigne": (
        (0.87, "arbre", 28, 0.05, 110),
        (0.29, "cypres", 30, 0.04, 260),
    ),
    LANDE: (
        (0.30, "rocher", 9, 0.40, 60),
        (0.68, "pin", 34, 0.12, 100),
        (0.80, "rocher", 7, 0.55, 170),
        (0.46, "pin", 27, 0.05, 240),
    ),
}


# 1 -- Terrains ----------------------------------------------------------------


def _rangs(
    painter: QPainter, zone: QRectF, u: float, hasard: random.Random, planter
) -> None:
    """
    Plante des rangs qui se rapprochent en s'éloignant.

    planter : fonction qui dessine un plant, à partir de son centre et de sa taille.
    """

    fuite = QPointF(zone.center().x(), zone.top() - 70 * u)
    ecart = 15 * u
    n = math.ceil(zone.width() * 0.80 / ecart)
    y, profondeurs = zone.top(), []
    while y < zone.bottom() + 5 * u:
        part = (y - fuite.y()) / (zone.bottom() - fuite.y())
        profondeurs.append((y, part))
        y += 5.4 * u * part
    for y, part in profondeurs:
        for k in range(-n, n + 1):
            x = fuite.x() + k * ecart * part
            if zone.left() - ecart < x < zone.right() + ecart:
                planter(QPointF(x + hasard.uniform(-0.6, 0.6) * u, y), part * u, hasard)


def _plant_lavande(painter, lumiere):
    """Dessine un pied de lavande."""

    def planter(centre, taille, hasard):
        for couleur, dy, rx, ry in (
            ("#6D54A6", 0, 5.0, 3.1),
            ("#8E73C8", -1.0, 4.2, 2.4),
            ("#B7A0E4", -1.9, 2.6, 1.3),
        ):
            painter.setBrush(lumiere(couleur))
            painter.drawEllipse(
                centre + QPointF(0, dy) * taille, rx * taille, ry * taille
            )

    return planter


def _plant_vigne(painter, lumiere):
    """Dessine un pied de vigne."""

    def planter(centre, taille, hasard):
        for couleur, dx, dy, r in (
            ("#3F7434", 0, 0, 4.4),
            ("#5E9A45", -1.0, -1.2, 3.3),
            ("#8FC066", -1.7, -2.4, 1.7),
        ):
            painter.setBrush(lumiere(couleur))
            painter.drawEllipse(
                centre + QPointF(dx, dy) * taille, r * taille, r * 0.72 * taille
            )
        if hasard.random() < 0.35:
            painter.setBrush(lumiere("#6B4B8E"))
            painter.drawEllipse(
                centre + QPointF(1.6, 0.9) * taille, 1.1 * taille, 1.4 * taille
            )

    return planter


def _plant_tournesol(painter, lumiere):
    """Dessine un tournesol."""

    def planter(centre, taille, hasard):
        painter.setBrush(lumiere("#41702F"))
        painter.drawEllipse(
            centre + QPointF(0, 1.4) * taille, 4.2 * taille, 2.6 * taille
        )
        fleur = centre + QPointF(hasard.uniform(-0.5, 0.5), -2.0) * taille
        painter.setBrush(lumiere("#E9A41E"))
        painter.drawEllipse(fleur, 3.4 * taille, 3.1 * taille)
        painter.setBrush(lumiere("#FFD046"))
        painter.drawEllipse(
            fleur - QPointF(0.3, 0.4) * taille, 2.9 * taille, 2.6 * taille
        )
        painter.setBrush(lumiere("#7A4A22"))
        painter.drawEllipse(fleur, 1.35 * taille, 1.25 * taille)

    return planter


def _brins(painter, zone, u, hasard, lumiere, n, teintes, hauteur) -> None:
    """Sème des brins d'herbe ou des épis, plus grands vers l'avant."""

    for _ in range(round(n * zone.width() / 700)):
        part = hasard.random()
        x, y = hasard.uniform(zone.left(), zone.right()), zone.top()
        y += (0.06 + 0.94 * part) * zone.height()
        haut = hauteur * (0.45 + 0.75 * part) * u
        painter.setPen(crayon(lumiere(hasard.choice(teintes)), (0.6 + 0.5 * part) * u))
        painter.drawLine(
            QPointF(x, y), QPointF(x + hasard.uniform(-0.3, 0.3) * haut, y - haut)
        )
    painter.setPen(Qt.PenStyle.NoPen)


def _fleurs(painter, zone, u, hasard, lumiere, n, teintes, rayon) -> None:
    """Sème de petites fleurs, plus grandes vers l'avant."""

    for _ in range(round(n * zone.width() / 700)):
        part = hasard.random()
        r = rayon * (0.55 + 0.6 * part) * u
        painter.setBrush(lumiere(hasard.choice(teintes)))
        painter.drawEllipse(
            QPointF(
                hasard.uniform(zone.left(), zone.right()),
                zone.top() + (0.12 + 0.86 * part) * zone.height(),
            ),
            r,
            r * 0.8,
        )


def dessiner_terrain(
    painter: QPainter, cadre: Cadre, images: Images, culture: str
) -> None:
    """Dessine un terrain sur toute la largeur de la scène, sans arbre ni maison."""

    rect, u, lumiere = cadre.rect, cadre.u, images.lumiere
    hasard = random.Random(culture)

    n = 40
    crete = [rect.left() + rect.width() * i / n for i in range(n + 1)]
    forme = courbe([(x, cadre.y_crete(x)) for x in crete])
    forme.lineTo(rect.right(), cadre.y_sol + 2)
    forme.lineTo(rect.left(), cadre.y_sol + 2)
    forme.closeSubpath()

    zone = QRectF(rect.left(), cadre.y_horizon - 5 * u, rect.width(), 0)
    zone.setBottom(cadre.y_sol + 2)
    fond, avant = SOLS[culture]
    sol = QLinearGradient(0, zone.top(), 0, zone.bottom())
    sol.setColorAt(0.0, lumiere(fond))
    sol.setColorAt(1.0, lumiere(avant))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.fillPath(forme, sol)
    painter.setClipPath(forme)

    if culture == "lavande":
        _rangs(painter, zone, u, hasard, _plant_lavande(painter, lumiere))
    elif culture == "vigne":
        _rangs(painter, zone, u, hasard, _plant_vigne(painter, lumiere))
    elif culture == "tournesols":
        _rangs(painter, zone, u, hasard, _plant_tournesol(painter, lumiere))
    elif culture == "ble":
        teintes = ("#C2923A", "#E3BB58", "#FBE79C", "#F4D06C")
        _brins(painter, zone, u, hasard, lumiere, 3600, teintes, 6.0)
        _fleurs(painter, zone, u, hasard, lumiere, 60, ("#E0483C", "#F0705A"), 1.5)
    elif culture == "pre":
        teintes = ("#5E9C40", "#8CC860", "#B7E089")
        _brins(painter, zone, u, hasard, lumiere, 620, teintes, 4.2)
        teintes = ("#FFFFFF", "#FFE169", "#FFFFFF", "#F7B6D2")
        _fleurs(painter, zone, u, hasard, lumiere, 150, teintes, 1.2)
    else:
        teintes = ("#7F8E5C", "#A9B480", "#D2D3A0")
        _brins(painter, zone, u, hasard, lumiere, 560, teintes, 5.0)
        teintes = ("#B684B4", "#CFA0C6", "#94679A")
        _fleurs(painter, zone, u, hasard, lumiere, 260, teintes, 1.7)


# 2 -- Maisons -----------------------------------------------------------------


class _Macon:
    """Outils pour bâtir une maison dans un repère où 1 vaut sa hauteur."""

    def __init__(self, painter: QPainter, images: Images) -> None:
        self.p = painter
        self.lumiere = images.lumiere
        self.nuit = images.palette["nuit"]

    def forme(self, couleur: str, *points: tuple) -> None:
        """Remplit un polygone."""
        chemin = QPainterPath(QPointF(*points[0]))
        for point in points[1:]:
            chemin.lineTo(*point)
        chemin.closeSubpath()
        self.p.fillPath(chemin, self.lumiere(couleur))

    def mur(self, x: float, y: float, l: float, h: float, couleur: str) -> None:
        """Mur éclairé par la gauche."""

        teinte = QLinearGradient(x, 0, x + l, 0)
        teinte.setColorAt(0.0, self.lumiere(couleur))
        teinte.setColorAt(1.0, self.lumiere(melanger(couleur, "#3A3550", 0.20)))
        self.p.fillRect(QRectF(x, y, l, h), teinte)

    def trait(self, couleur: str, epaisseur: float, *points: tuple) -> None:
        """Trace une ligne brisée."""
        self.p.setPen(crayon(self.lumiere(couleur), epaisseur))
        for a, b in zip(points, points[1:]):
            self.p.drawLine(QPointF(*a), QPointF(*b))
        self.p.setPen(Qt.PenStyle.NoPen)

    def fenetre(self, x: float, y: float, volets: str | None = None, l=0.10, h=0.13):
        """Fenêtre éclairée la nuit, avec ou sans volets."""

        if volets:
            for cote in (x - l * 0.95, x + l * 0.45):
                self.p.fillRect(QRectF(cote, y, l * 0.5, h), self.lumiere(volets))
        vitre = melanger(self.lumiere("#5E7196"), "#FFD776", self.nuit)
        cadre = QRectF(x - l / 2, y, l, h)
        self.p.fillRect(
            cadre.adjusted(-0.012, -0.012, 0.012, 0.012), self.lumiere("#FFFFFF")
        )
        self.p.fillRect(cadre, vitre)
        self.trait("#FFFFFF", 0.012, (x, y), (x, y + h))

    def porte(self, x: float, couleur: str, l=0.11, h=0.22, ronde=False) -> None:
        """Dessine une porte posée au sol, arrondie en haut si `ronde`."""
        self.p.setBrush(self.lumiere(couleur))
        r = l / 2 if ronde else 0.01
        self.p.drawRoundedRect(QRectF(x - l / 2, -h, l, h + r), r, r)


def _ferme(m: _Macon) -> None:
    """Longère de pierre blonde, au toit de tuiles et à la grande cheminée."""

    m.forme("#8E4A38", (0.27, -0.98), (0.36, -0.98), (0.36, -0.68), (0.27, -0.68))
    m.mur(-0.55, -0.50, 1.10, 0.50, "#F1E2C2")
    m.forme("#C4583F", (-0.63, -0.47), (-0.45, -0.86), (0.45, -0.86), (0.63, -0.47))
    m.forme("#A94734", (-0.63, -0.47), (-0.60, -0.53), (0.60, -0.53), (0.63, -0.47))
    for x in (-0.36, 0.32):
        m.fenetre(x, -0.36, "#6E9A5E")
    m.porte(0.0, "#7A5236", ronde=True)


def _bretonne(m: _Macon) -> None:
    """Maison blanche au toit d'ardoise et aux volets bleus."""

    for x in (-0.45, 0.36):
        m.forme("#A9B0BC", (x, -1.0), (x + 0.10, -1.0), (x + 0.10, -0.6), (x, -0.6))
    m.mur(-0.47, -0.52, 0.94, 0.52, "#FFFFFF")
    m.forme("#5B6B86", (-0.53, -0.49), (-0.42, -0.92), (0.42, -0.92), (0.53, -0.49))
    m.forme(
        "#FFFFFF",
        (-0.11, -0.52),
        (-0.11, -0.72),
        (0, -0.84),
        (0.11, -0.72),
        (0.11, -0.52),
    )
    m.forme("#46546C", (-0.15, -0.69), (0, -0.88), (0.15, -0.69), (0, -0.80))
    m.fenetre(0, -0.69, l=0.09, h=0.11)
    for x in (-0.28, 0.28):
        m.fenetre(x, -0.38, "#3E78C2")
    m.porte(0.0, "#3E78C2")


def _mas(m: _Macon) -> None:
    """Mas ocre au toit plat de tuiles, avec sa petite tour."""

    m.mur(0.18, -0.92, 0.32, 0.92, "#E9B27C")
    m.forme("#C06A48", (0.13, -0.90), (0.20, -1.03), (0.48, -1.03), (0.55, -0.90))
    m.mur(-0.58, -0.50, 0.80, 0.50, "#F3C692")
    m.forme("#CE7A54", (-0.65, -0.48), (-0.54, -0.68), (0.18, -0.68), (0.24, -0.48))
    m.fenetre(0.34, -0.74, "#6FA0A8")
    m.fenetre(0.34, -0.40, "#6FA0A8")
    for x in (-0.42, 0.04):
        m.fenetre(x, -0.36, "#6FA0A8")
    m.porte(-0.19, "#6B4A34", ronde=True)


def _colombages(m: _Macon) -> None:
    """Maison à colombages, au grand toit pentu."""

    bois = "#7A4B36"
    m.mur(-0.38, -0.60, 0.76, 0.60, "#FBF0DC")
    m.forme("#FBF0DC", (-0.38, -0.60), (0, -1.06), (0.38, -0.60))
    m.trait(bois, 0.035, (-0.37, 0), (-0.37, -0.60), (0.37, -0.60), (0.37, 0))
    m.trait(bois, 0.030, (-0.37, -0.30), (0.37, -0.30))
    for a, b in (
        ((-0.37, -0.30), (-0.20, -0.60)),
        ((0.37, -0.30), (0.20, -0.60)),
        ((0, -0.60), (0, -1.0)),
        ((-0.17, -0.60), (0, -0.84)),
        ((0.17, -0.60), (0, -0.84)),
    ):
        m.trait(bois, 0.026, a, b)
    m.trait("#9C4438", 0.085, (-0.47, -0.54), (0, -1.11), (0.47, -0.54))
    for x in (-0.20, 0.20):
        m.fenetre(x, -0.22, "#C25B4E")
    m.fenetre(0.0, -0.52)
    m.porte(0.0, "#5E3B2A", l=0.10, h=0.20)


def _ville(m: _Macon) -> None:
    """Petit immeuble de ville, au toit de zinc et aux balcons."""

    m.forme("#8C5A4A", (0.20, -1.12), (0.28, -1.12), (0.28, -0.90), (0.20, -0.90))
    m.mur(-0.32, -0.82, 0.64, 0.82, "#F3E8D4")
    m.forme("#7C8AA4", (-0.35, -0.81), (-0.28, -1.02), (0.28, -1.02), (0.35, -0.81))
    for x in (-0.16, 0.16):
        m.fenetre(x, -0.96, l=0.08, h=0.10)
    for y in (-0.74, -0.50):
        for x in (-0.20, 0.0, 0.20):
            m.fenetre(x, y, l=0.08, h=0.15)
        m.trait("#3E4660", 0.018, (-0.29, y + 0.17), (0.29, y + 0.17))
    m.forme("#C25B4E", (-0.34, -0.27), (-0.30, -0.33), (0.02, -0.33), (0.06, -0.27))
    m.fenetre(-0.14, -0.24, l=0.26, h=0.15)
    m.porte(0.19, "#48648C")


BATIR = {
    "ferme": _ferme,
    "bretonne": _bretonne,
    "mas": _mas,
    "colombages": _colombages,
    "ville": _ville,
}

# Taille des maisons, en pixels, et demi-largeur de la plus grande, en parts de
# cette taille
TAILLE_MAISON = 36
DEMI_MAISON = 0.70


# 3 -- Arbres, rochers et haies ------------------------------------------------


def _dessiner_cypres(p: QPainter, lumiere, x: float, y: float, taille: float) -> None:
    """Cyprès mince, éclairé par la gauche."""

    for couleur, dx, large, haut in (
        ("#2F5A3E", 0, 0.115, 1.0),
        ("#46794F", -0.02, 0.075, 0.93),
        ("#6E9E66", -0.045, 0.030, 0.80),
    ):
        forme = QPainterPath(QPointF(x + dx * taille, y - haut * taille))
        for cote in (1, -1):
            forme.cubicTo(
                x + (dx + cote * large) * taille,
                y - (0.55 if cote == 1 else 0.05) * taille,
                x + (dx + cote * large * 1.1) * taille,
                y - (0.05 if cote == 1 else 0.55) * taille,
                x + dx * taille,
                y - (0.01 if cote == 1 else haut) * taille,
            )
        p.fillPath(forme, lumiere(couleur))


def _dessiner_pin(p: QPainter, lumiere, x: float, y: float, taille: float) -> None:
    """Pin parasol, penché par le vent de la lande."""

    p.setPen(crayon(lumiere("#7A5A44"), taille * 0.05))
    p.drawPath(
        courbe(
            [
                (x, y),
                (x + 0.03 * taille, y - 0.35 * taille),
                (x + 0.10 * taille, y - 0.72 * taille),
            ]
        )
    )
    p.setPen(Qt.PenStyle.NoPen)
    for couleur, dx, dy, rx, ry in (
        ("#3F6B47", 0.11, -0.80, 0.36, 0.15),
        ("#5B8C58", 0.04, -0.85, 0.26, 0.11),
        ("#86B272", -0.03, -0.89, 0.15, 0.055),
    ):
        p.setBrush(lumiere(couleur))
        p.drawEllipse(
            QPointF(x + dx * taille, y + dy * taille), rx * taille, ry * taille
        )


def _dessiner_rocher(p: QPainter, lumiere, x: float, y: float, taille: float) -> None:
    """Rocher arrondi, moussu d'un côté."""

    for couleur, points in (
        ("#8E95A2", [(-0.9, 0), (-0.75, -0.55), (-0.1, -0.85), (0.6, -0.6), (0.95, 0)]),
        (
            "#B5BBC6",
            [(-0.8, -0.1), (-0.68, -0.52), (-0.1, -0.80), (0.2, -0.5), (-0.1, -0.15)],
        ),
    ):
        forme = courbe([(x + a * taille, y + b * taille) for a, b in points])
        forme.closeSubpath()
        p.fillPath(forme, lumiere(couleur))
    p.setBrush(lumiere("#93A86A"))
    p.drawEllipse(
        QPointF(x + 0.45 * taille, y - 0.50 * taille), 0.30 * taille, 0.12 * taille
    )


def _dessiner_haie(p: QPainter, cadre: Cadre, images: Images, largeur: float) -> None:
    """Haie fleurie qui descend du fond des champs jusqu'à la poutre."""

    hasard, u, lumiere = random.Random(9), cadre.u, images.lumiere
    haut = cadre.HAUTEUR_CHAMPS * u
    n = 9
    for k in range(n):
        part = k / (n - 1)
        rayon = (3.6 + 5.6 * part) * u
        x = largeur / 2 + hasard.uniform(-0.8, 0.8) * u
        y = 10 * u + (haut - rayon * 0.3) * part
        p.setBrush(QColor(20, 40, 30, 40))
        p.drawEllipse(
            QPointF(x + rayon * 0.35, y + rayon * 0.55), rayon * 1.1, rayon * 0.5
        )
        for couleur, dx, dy, r in (
            ("#2F6137", 0, 0, 1.0),
            ("#477F45", -0.18, -0.20, 0.78),
            ("#6CA65A", -0.34, -0.42, 0.46),
        ):
            p.setBrush(lumiere(couleur))
            p.drawEllipse(
                QPointF(x + dx * rayon, y + dy * rayon), r * rayon, r * rayon * 0.82
            )
        for _ in range(4):
            angle, loin = hasard.uniform(0, math.tau), hasard.uniform(0.2, 0.8)
            p.setBrush(lumiere(hasard.choice(("#FFFFFF", "#F9C6D8", "#FFFFFF"))))
            p.drawEllipse(
                QPointF(
                    x + rayon * loin * math.cos(angle),
                    y - rayon * 0.15 + rayon * 0.65 * loin * math.sin(angle),
                ),
                0.75 * u * (0.6 + 0.6 * part),
                0.75 * u * (0.6 + 0.6 * part),
            )


# 4 -- Parcelles ---------------------------------------------------------------


def _sujet(
    p: QPainter,
    images: Images,
    nom: str,
    graine: int,
    x: float,
    y: float,
    taille: float,
) -> None:
    """Dessine un arbre, un animal ou un rocher, dont le pied est en (x, y)."""

    hasard, lumiere = random.Random(graine), images.lumiere
    if nom == "arbre":
        dessiner_arbre(
            p, hasard, x, y, taille, QColor("#5C8A41"), QColor("#76563D"), details=26
        )
    elif nom == "peuplier":
        dessiner_peuplier(p, hasard, x, y, taille, QColor("#6E9A48"), QColor("#76563D"))
    elif nom == "botte":
        dessiner_botte(p, x - taille / 2, y, taille)
    elif nom == "vache":
        dessiner_vache(p, hasard, x, y, taille)
    elif nom == "cypres":
        _dessiner_cypres(p, lumiere, x, y, taille)
    elif nom == "pin":
        _dessiner_pin(p, lumiere, x, y, taille)
    else:
        _dessiner_rocher(p, lumiere, x, y, taille)


# Sujets peints en plein jour : ils prennent ensuite la lumière du moment
A_TEINTER = {"arbre", "peuplier", "botte", "vache"}


def dessiner_parcelle(
    painter: QPainter,
    cadre: Cadre,
    images: Images,
    ratio: float,
    gauche: float,
    droite: float,
    rang: int | None,
    x_maison: float,
) -> None:
    """
    Dessine la parcelle d'un lieu de vie, entre deux abscisses.

    rang : numéro du lieu de vie, ou None pour une lande inhabitée ;
    x_maison : abscisse à partir de laquelle la maison n'est pas cachée.
    """

    rect, u = cadre.rect, cadre.u
    culture = LANDE if rang is None else CULTURES[rang % len(CULTURES)]
    haut = cadre.y_horizon - 12 * u

    # -- Terrain, entre les haies ----------------------------------------------
    # Aux deux bouts, les champs continuent hors de la scène
    au_bord = gauche <= rect.left(), droite >= rect.right()
    bords = QPainterPath(QPointF(gauche if au_bord[0] else cadre.x_fond(gauche), haut))
    bords.lineTo(droite if au_bord[1] else cadre.x_fond(droite), haut)
    bords.lineTo(droite, cadre.y_sol + 1)
    bords.lineTo(gauche, cadre.y_sol + 1)
    bords.closeSubpath()
    taille = QSizeF(rect.width(), cadre.y_sol + 2 - haut)

    def terrain(p: QPainter) -> None:
        p.translate(-rect.left(), -haut)
        dessiner_terrain(p, cadre, images, culture)

    painter.save()
    painter.setClipPath(bords, Qt.ClipOperation.IntersectClip)
    painter.drawPixmap(
        QPointF(rect.left(), haut),
        images.image(("terrain", culture), taille, ratio, terrain),
    )
    painter.restore()

    # -- Maison, arbres et animaux, du fond vers l'avant -----------------------
    large = droite - gauche
    sujets, x, demi = [], x_maison, 0
    if rang is not None:
        nom = MAISONS[rang % len(MAISONS)]
        demi = TAILLE_MAISON * u * DEMI_MAISON
        x = max(x_maison + demi, gauche + 0.52 * large)
        marge = (droite - 12 * u - demi - x) / u
        sujets.append((0.24, nom, TAILLE_MAISON * u, x, marge))
    for place, nom, cote, loin, mini in GARNITURES[culture]:
        x_sujet, marge = gauche + place * large, large / u - mini
        # Rien ne se cache derrière la maison ou le panneau, sauf les arbres du fond
        if loin > 0.20:
            besoin = 0.8 * cote * u
            marge = min(
                marge,
                (abs(x_sujet - x) - demi - besoin) / u,
                (x_sujet - x_maison - besoin) / u,
            )
        sujets.append((loin, nom, cote * u, x_sujet, marge))

    for i, (loin, nom, cote, x, marge) in enumerate(sorted(sujets, key=lambda s: s[0])):
        # Un sujet grandit quand la parcelle s'élargit : rien n'apparaît d'un coup
        pousse = min(1.0, max(0.0, marge / 5 + (nom in MAISONS)))
        if pousse <= 0.02:
            continue
        pied = cadre.y_crete(x) + (3 + loin * (cadre.HAUTEUR_CHAMPS - 8)) * u
        demi, sommet = 0.80 * cote, 1.22 * cote

        def sujet(p: QPainter, nom=nom, cote=cote, demi=demi, sommet=sommet) -> None:
            if nom not in BATIR:
                _sujet(p, images, nom, 3, demi, sommet, cote)
                return
            p.setBrush(QColor(20, 40, 30, 50))
            p.drawEllipse(QPointF(demi + 0.08 * cote, sommet), 0.66 * cote, 0.06 * cote)
            p.translate(demi, sommet)
            p.scale(cote, cote)
            BATIR[nom](_Macon(p, images))

        image = images.image(
            ("sujet", nom, round(cote / u)),
            QSizeF(2 * demi, sommet + 0.12 * cote),
            ratio,
            sujet,
            teinter=nom in A_TEINTER,
        )
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.translate(x, pied)
        painter.scale(pousse, pousse)
        painter.drawPixmap(QPointF(-demi, -sommet), image)
        painter.restore()


def dessiner_haie(
    painter: QPainter, cadre: Cadre, images: Images, ratio: float, x: float
) -> None:
    """Dessine la haie qui sépare deux parcelles, de l'avant (x) vers le fond."""

    u, largeur = cadre.u, 26 * cadre.u
    haut = cadre.y_horizon - 10 * u
    image = images.image(
        ("haie",),
        QSizeF(largeur, cadre.y_sol + 6 * u - haut),
        ratio,
        lambda p: _dessiner_haie(p, cadre, images, largeur),
    )
    hauteur = cadre.y_sol - haut
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    painter.translate(x, cadre.y_sol)
    painter.shear(-(cadre.x_fond(x) - x) / hauteur, 0)
    painter.drawPixmap(QPointF(-largeur / 2, -hauteur), image)
    painter.restore()
