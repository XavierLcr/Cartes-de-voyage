################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_8_Fetes                                       #
# 4.3.8.1 – Petits objets de fête, à pendre à côté de la clef                  #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
from collections.abc import Callable

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)

from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    courbe,
    crayon,
    degrade_haut_bas,
    melanger,
    nageoire,
    translucide,
)

# Chaque objet est dessiné sous son point d'attache, placé en (0, 0). Il mesure
# environ 22 pixels de large et ne descend pas plus bas que 28.
OMBRE = "#141B3A"
OR_CLAIR, OR, OR_SOMBRE = "#FFE6B0", "#DE9F48", "#8F5A22"


# 1 -- Outils ------------------------------------------------------------------


def _polygone(*points: tuple) -> QPainterPath:
    """Forme fermée aux angles vifs."""

    forme = QPainterPath(QPointF(*points[0]))
    for point in points[1:]:
        forme.lineTo(QPointF(*point))
    forme.closeSubpath()
    return forme


def _disque(x: float, y: float, rx: float, ry: float | None = None) -> QPainterPath:
    """Disque ou ovale."""

    forme = QPainterPath()
    forme.addEllipse(QPointF(x, y), rx, rx if ry is None else ry)
    return forme


def _remplir(
    p: QPainter,
    forme: QPainterPath,
    couleur,
    bord: str | None = None,
    ombre: bool = True,
    epaisseur: float = 0.6,
) -> None:
    """Remplit une forme, avec son ombre sur le mur et son contour."""

    if ombre:
        p.fillPath(forme.translated(0.9, 1.5), translucide(OMBRE, 62))
    p.fillPath(forme, QColor(couleur) if isinstance(couleur, str) else couleur)
    if bord is not None:
        p.setPen(crayon(bord, epaisseur))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(forme)
        p.setPen(Qt.PenStyle.NoPen)


def _tracer(p: QPainter, chemin: QPainterPath, *traits: tuple) -> None:
    """Trace un chemin en superposant des traits (couleur, épaisseur)."""

    p.setBrush(Qt.BrushStyle.NoBrush)
    for couleur, epaisseur in traits:
        p.setPen(crayon(couleur, epaisseur))
        p.drawPath(chemin)
    p.setPen(Qt.PenStyle.NoPen)


def _boucle(p: QPainter, bas: float, couleur: str, sombre: str) -> None:
    """Ruban passé dans le crochet, qui descend jusqu'à l'objet."""

    for sens in (-1, 1):
        brin = QPainterPath(QPointF(0, 0))
        brin.cubicTo(sens * 2.6, 0.4, sens * 2.2, 0.55 * bas, sens * 0.5, bas)
        _tracer(p, brin, (sombre, 1.7), (couleur, 1.0))


def _noeud(p: QPainter, x: float, y: float, taille: float, teintes: tuple) -> None:
    """Nœud de ruban, vu de face ; teintes : claire, moyenne, sombre."""

    clair, moyen, sombre = teintes
    p.save()
    p.translate(x, y)
    p.scale(taille, taille)
    for sens in (-1, 1):
        pan = nageoire(
            (0, 0),
            ((sens * 0.9, 1.4), (sens * 2.1, 5.2)),
            ((sens * 2.6, 4.4), (sens * 3.9, 4.6)),
            ((sens * 2.2, 1.4), (0, 0)),
        )
        _remplir(p, pan, sombre, ombre=False)
        coque = nageoire(
            (0, 0),
            ((sens * 2.8, -4.4), (sens * 5.4, -2.6)),
            ((sens * 6.2, 0.2), (sens * 5.0, 1.9)),
            ((sens * 2.4, 2.2), (0, 0)),
        )
        _remplir(p, coque, moyen, bord=sombre, epaisseur=0.45)
        _tracer(
            p,
            courbe([(sens * 1.2, -0.7), (sens * 3.0, -1.7), (sens * 4.6, -1.5)]),
            (clair, 0.7),
        )
    _remplir(p, _disque(0, 0, 1.35, 1.6), moyen, bord=sombre, ombre=False)
    p.restore()


# 2 -- Nouvel An : flûtes de champagne -----------------------------------------


def _flutes(p: QPainter, nuit: float) -> None:
    """Deux flûtes qui trinquent, nouées par un ruban."""

    _boucle(p, 19, "#D65A78", "#8E2844")
    for sens in (-1, 1):
        p.save()
        p.translate(0, 19.5)
        p.rotate(sens * 19)

        # Pied et jambe
        jambe = QPainterPath(QPointF(0, -5))
        jambe.lineTo(0, 6.4)
        _tracer(p, jambe, ("#6E83B8", 1.3), ("#F4F8FF", 0.6))
        _remplir(p, _disque(0, 6.9, 3.3, 0.95), "#E3ECFC", bord="#6E83B8")

        # Verre, champagne et bulles
        verre = QPainterPath(QPointF(-2.9, -17.5))
        verre.cubicTo(-3.5, -11, -2.6, -6.2, 0, -4.8)
        verre.cubicTo(2.6, -6.2, 3.5, -11, 2.9, -17.5)
        verre.closeSubpath()
        _remplir(p, verre, translucide("#EAF2FF", 225))
        niveau = QPainterPath()
        niveau.addRect(QRectF(-5, -14.2, 10, 12))
        vin = QLinearGradient(-3, 0, 3, 0)
        for part, couleur in ((0, "#F9DC8C"), (0.45, "#F3BE4E"), (1, "#D08F2C")):
            vin.setColorAt(part, translucide(couleur, 255))
        p.fillPath(verre.intersected(niveau), vin)
        p.fillPath(_disque(0, -14.2, 3.0, 0.7), translucide("#FFF1C2", 255))
        p.setBrush(translucide("#FFFFFF", 235))
        for x, y, r in ((-0.6, -8, 0.4), (0.8, -10.2, 0.45), (-0.2, -12.2, 0.5)):
            p.drawEllipse(QPointF(x, y), r, r)
        _tracer(p, verre, ("#6E83B8", 0.6))
        reflet = QPainterPath(QPointF(-1.9, -16.4))
        reflet.quadTo(-2.4, -11.5, -1.6, -8.2)
        _tracer(p, reflet, (translucide("#FFFFFF", 220), 0.7))
        p.restore()
    _noeud(p, 0, 19.5, 0.92, ("#F6A3B6", "#D8486A", "#8E2844"))


# 3 -- Chandeleur : poêle et crêpe ---------------------------------------------


def _poele(p: QPainter, nuit: float) -> None:
    """Petite poêle pendue par son manche, une crêpe dorée au fond."""

    manche = QPainterPath()
    manche.addRoundedRect(QRectF(-1.9, -1.2, 3.8, 13), 1.9, 1.9)
    trou = _disque(0, 1.1, 0.95, 1.2)
    acier = QLinearGradient(-2, 0, 2, 0)
    acier.setColorAt(0, translucide("#76829F", 255))
    acier.setColorAt(0.4, translucide("#4C5674", 255))
    acier.setColorAt(1, translucide("#2C334B", 255))
    _remplir(p, manche.subtracted(trou), acier, bord="#20263C")

    centre = QPointF(0, 19)
    bord = QRadialGradient(centre - QPointF(3, 4), 14)
    bord.setColorAt(0, translucide("#8792AE", 255))
    bord.setColorAt(0.6, translucide("#4C5674", 255))
    bord.setColorAt(1, translucide("#262D45", 255))
    _remplir(p, _disque(0, 19, 9.3), bord, bord="#20263C")
    p.fillPath(_disque(0, 19.2, 7.9), translucide("#262C42", 255))

    # Crêpe au bord dentelé et doré
    points = []
    for i in range(18):
        angle, rayon = math.tau * i / 18, 7.1 + 0.35 * math.sin(i * 2.4)
        points.append((rayon * math.cos(angle), 19.2 + rayon * math.sin(angle)))
    crepe = QRadialGradient(QPointF(-1.4, 17.4), 8.6)
    for part, couleur in (
        (0, "#FFE3A0"),
        (0.6, "#F4C169"),
        (0.88, "#DB9640"),
        (1, "#B26E2A"),
    ):
        crepe.setColorAt(part, translucide(couleur, 255))
    p.fillPath(courbe(points, fermee=True), crepe)
    p.setBrush(translucide("#B9702C", 150))
    for x, y, rx, ry in (
        (-3.6, 21.8, 1.4, 0.8),
        (3.4, 16.0, 1.2, 0.8),
        (2.6, 22.9, 1.0, 0.6),
        (-4.2, 16.6, 0.8, 0.6),
        (0.0, 14.2, 1.0, 0.5),
        (5.0, 19.9, 0.6, 0.8),
    ):
        p.drawEllipse(QPointF(x, y), rx, ry)

    # Noisette de beurre qui fond
    p.fillPath(_disque(0.2, 19.9, 3.0, 2.1), translucide("#FFF3B8", 190))
    beurre = _polygone((-1.8, 18.6), (0.8, 17.5), (2.2, 19.3), (-0.4, 20.6))
    p.fillPath(beurre.translated(0.2, 0.8), translucide("#D9A23C", 255))
    p.fillPath(beurre, translucide("#FFF6CC", 255))


# 4 -- Saint-Valentin : cœur cousu ---------------------------------------------


def _coeur(p: QPainter, nuit: float) -> None:
    """Cœur de tissu rembourré, cousu à gros points."""

    _boucle(p, 11, "#F5F0FF", "#9C8FC4")

    def contour(echelle: float) -> QPainterPath:
        """Cœur centré, un peu dodu."""

        forme = QPainterPath(QPointF(0, -4.6 * echelle))
        for sens in (1, -1):
            bout = QPointF(0, 9.6 if sens > 0 else -4.6) * echelle
            if sens > 0:
                forme.cubicTo(
                    QPointF(2.4, -9.6) * echelle,
                    QPointF(10.4, -8.8) * echelle,
                    QPointF(10.2, -1.6) * echelle,
                )
                forme.cubicTo(
                    QPointF(9.9, 3.6) * echelle, QPointF(3.6, 6.4) * echelle, bout
                )
            else:
                forme.cubicTo(
                    QPointF(-3.6, 6.4) * echelle,
                    QPointF(-9.9, 3.6) * echelle,
                    QPointF(-10.2, -1.6) * echelle,
                )
                forme.cubicTo(
                    QPointF(-10.4, -8.8) * echelle, QPointF(-2.4, -9.6) * echelle, bout
                )
        forme.closeSubpath()
        return forme

    p.save()
    p.translate(0, 17.8)
    tissu = QRadialGradient(QPointF(-3, -4), 15)
    for part, couleur in ((0, "#FF93A8"), (0.45, "#E9536F"), (1, "#AE2C4C")):
        tissu.setColorAt(part, translucide(couleur, 255))
    forme = contour(1.0)
    _remplir(p, forme, tissu, bord="#8E1F3E")

    # Petits pois imprimés sur le tissu
    p.save()
    p.setClipPath(forme, Qt.ClipOperation.IntersectClip)
    p.setBrush(translucide("#FFFFFF", 80))
    for rang in range(6):
        for colonne in range(7):
            x = -9.6 + 3.2 * colonne + 1.6 * (rang % 2)
            p.drawEllipse(QPointF(x, -7.4 + 3 * rang), 0.5, 0.5)
    p.restore()

    fil = QPen(translucide("#FFF4F2", 245), 0.95)
    fil.setCapStyle(Qt.PenCapStyle.RoundCap)
    fil.setDashPattern([1.7, 1.9])
    p.setPen(fil)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawPath(contour(0.77))
    p.setPen(Qt.PenStyle.NoPen)
    p.restore()

    # Bouton de nacre, au creux du cœur
    _remplir(p, _disque(0, 12.4, 2.0), translucide("#FFFFFF", 255), bord="#9C8FC4")
    p.setBrush(translucide("#8A7DB8", 255))
    for x in (-0.6, 0.6):
        p.drawEllipse(QPointF(x, 12.4), 0.33, 0.33)


# 5 -- Printemps : nichoir -----------------------------------------------------


def _fleur(p: QPainter, x: float, y: float, r: float, petale: str, coeur: str) -> None:
    """Petite fleur à cinq pétales."""

    p.setBrush(translucide(petale, 255))
    for i in range(5):
        angle = math.tau * i / 5 - math.pi / 2
        p.drawEllipse(
            QPointF(x + 0.75 * r * math.cos(angle), y + 0.75 * r * math.sin(angle)),
            0.62 * r,
            0.62 * r,
        )
    p.setBrush(translucide(coeur, 255))
    p.drawEllipse(QPointF(x, y), 0.45 * r, 0.45 * r)


def _nichoir(p: QPainter, nuit: float) -> None:
    """Petit nichoir de bois peint, d'où sort la tête d'un oiseau."""

    _tracer(p, courbe([(0, 0), (0.3, 3), (0, 6.4)]), ("#7A5236", 1.3), ("#D9B98A", 0.6))

    # Maison de planches
    murs = _polygone((-7.2, 13), (0, 7), (7.2, 13), (6.5, 26.4), (-6.5, 26.4))
    bois = QLinearGradient(-7, 0, 7, 0)
    bois.setColorAt(0, translucide("#C3E6EA", 255))
    bois.setColorAt(0.5, translucide("#93CAD6", 255))
    bois.setColorAt(1, translucide("#5F9DB4", 255))
    _remplir(p, murs, bois, bord="#3E7590")
    for x in (-3.6, 0, 3.6):
        joint = QPainterPath(QPointF(x, 10.5 + abs(x) * 0.6))
        joint.lineTo(x * 0.95, 26)
        _tracer(p, joint, (translucide("#3E7590", 90), 0.5))

    # Oiseau dans le trou rond, et perchoir
    _remplir(p, _disque(0, 17.6, 3.5), translucide("#2B3A56", 255), "#3E7590", False)
    p.fillPath(_disque(0, 18.6, 2.6, 2.4), translucide("#F2A65A", 255))
    p.fillPath(_disque(0, 17.4, 2.35, 1.75), translucide("#6C8FC4", 255))
    p.fillPath(
        _polygone((1.0, 17.6), (3.5, 18.4), (1.0, 19.0)), translucide("#F6C945", 255)
    )
    p.setBrush(translucide("#141B3A", 255))
    p.drawEllipse(QPointF(0.4, 17.4), 0.55, 0.55)
    perchoir = QPainterPath(QPointF(-0.2, 23))
    perchoir.lineTo(1.6, 23.7)
    _tracer(p, perchoir, ("#6B4630", 1.7), ("#C99A6A", 0.9))

    # Toit débordant
    toit = _polygone(
        (0, 3.9), (10.6, 13.2), (8.9, 15.2), (0, 7.7), (-8.9, 15.2), (-10.6, 13.2)
    )
    _remplir(
        p, toit, degrade_haut_bas(4, 15, (0, "#F08E7C"), (1, "#C4554C")), bord="#8E3438"
    )

    # Fleurs au pied et sur le toit
    p.setBrush(translucide("#5E9F62", 255))
    for x, y, angle in (
        (-7.6, 25.6, -30),
        (-3.2, 26.4, 15),
        (6.4, 25.8, 28),
        (3.6, 26.6, -14),
    ):
        p.save()
        p.translate(x, y)
        p.rotate(angle)
        p.drawEllipse(QPointF(0, 0), 2.3, 1.0)
        p.restore()
    for fleur in (
        (-5.7, 25.1, 2.0, "#FFFFFF", "#F6C945"),
        (-2.2, 26.0, 1.5, "#F6A3BE", "#FFF1C2"),
        (5.2, 25.4, 1.9, "#F6A3BE", "#FFF1C2"),
        (2.4, 26.3, 1.3, "#FFFFFF", "#F6C945"),
        (-5.6, 10.0, 1.4, "#FFFFFF", "#F6C945"),
    ):
        _fleur(p, *fleur)


# 6 -- Automne : feuilles et glands --------------------------------------------


def _erable(taille: float) -> QPainterPath:
    """Feuille d'érable, la pointe en bas et la queue en haut."""

    demi = (
        (0.0, 1.0),
        (0.10, 0.70),
        (0.26, 0.76),
        (0.22, 0.44),
        (0.46, 0.62),
        (0.50, 0.50),
        (0.74, 0.46),
        (0.62, 0.24),
        (0.70, 0.12),
        (0.36, 0.06),
        (0.30, -0.08),
        (0.06, 0.02),
    )
    points = [(x, y) for x, y in demi] + [(-x, y) for x, y in demi[:0:-1]]
    return _polygone(*((x * taille, y * taille) for x, y in points))


def _chene(taille: float) -> QPainterPath:
    """Feuille de chêne aux lobes ronds, la pointe en bas."""

    droite = ((0.06, 0), (0.20, 0.14), (0.13, 0.28), (0.33, 0.40), (0.19, 0.55))
    droite += ((0.34, 0.68), (0.17, 0.79), (0.18, 0.93), (0, 1.0))
    points = list(droite) + [(-x, y) for x, y in droite[-2::-1]]
    return courbe([(x * taille, y * taille) for x, y in points], fermee=True)


def _feuillage(p: QPainter, nuit: float) -> None:
    """Bouquet de feuilles d'automne et deux glands, noués d'une ficelle."""

    for forme, angle, taille, clair, sombre in (
        (_chene, 38, 18.5, "#F3BE55", "#C67E26"),
        (_erable, -36, 17.0, "#F08A3C", "#C24A24"),
        (_chene, -4, 20.0, "#D9622F", "#9A3322"),
    ):
        p.save()
        p.translate(0, 6.6)
        p.rotate(angle)
        feuille = forme(taille)
        _remplir(
            p,
            feuille,
            degrade_haut_bas(0, taille, (0, sombre), (0.45, clair), (1, sombre)),
            bord=melanger(sombre, "#3A1410", 0.35).name(),
            epaisseur=0.5,
        )
        nervures = QPainterPath(QPointF(0, 0))
        nervures.lineTo(0, 0.86 * taille)
        for t in (0.28, 0.48, 0.68):
            for sens in (-1, 1):
                nervures.moveTo(0, (t - 0.08) * taille)
                nervures.lineTo(sens * 0.2 * taille, (t + 0.05) * taille)
        _tracer(p, nervures, (translucide("#5A2216", 130), 0.5))
        p.restore()

    # Glands, qui pendent devant
    for x, y, angle in ((-3.9, 14.6, 14), (4.0, 16.4, -10)):
        queue = QPainterPath(QPointF(0, 6.4))
        queue.quadTo(0.6 * x, 9, x, y - 2.4)
        _tracer(p, queue, ("#6B4630", 0.9))
        p.save()
        p.translate(x, y)
        p.rotate(angle)
        gland = QPainterPath(QPointF(-2.5, 0))
        gland.cubicTo(-2.6, 4, -1.2, 5.8, 0, 7.2)
        gland.cubicTo(1.2, 5.8, 2.6, 4, 2.5, 0)
        gland.closeSubpath()
        fruit = QLinearGradient(-2.5, 0, 2.5, 0)
        fruit.setColorAt(0, translucide("#EBC07A", 255))
        fruit.setColorAt(0.45, translucide("#C08A44", 255))
        fruit.setColorAt(1, translucide("#8A5628", 255))
        _remplir(p, gland, fruit, bord="#5F3A1E", epaisseur=0.5)
        cupule = QPainterPath(QPointF(-3.2, 0.8))
        cupule.cubicTo(-3.2, -3.4, 3.2, -3.4, 3.2, 0.8)
        cupule.quadTo(0, 1.9, -3.2, 0.8)
        _remplir(p, cupule, "#7A5434", bord="#4A2E1C", ombre=False, epaisseur=0.5)
        p.setBrush(translucide("#B48A5C", 220))
        for dx, dy in ((-1.6, -0.2), (0, 0.2), (1.6, -0.2), (-0.8, -1.3), (0.8, -1.3)):
            p.drawEllipse(QPointF(dx, dy), 0.42, 0.42)
        p.restore()

    # Ficelle : une boucle vers le crochet et quelques tours
    _tracer(
        p, courbe([(0, 0), (-0.9, 2.6), (0, 6)]), ("#7A5236", 1.4), ("#E3C594", 0.7)
    )
    for y in (5.0, 6.4, 7.8):
        tour = QPainterPath(QPointF(-1.9, y))
        tour.quadTo(0, y + 0.9, 1.9, y - 0.2)
        _tracer(p, tour, ("#7A5236", 1.5), ("#E3C594", 0.8))


# 7 -- Halloween : lanterne citrouille -----------------------------------------


def _citrouille(p: QPainter, nuit: float) -> None:
    """Citrouille creusée, qui s'allume quand vient la nuit."""

    if nuit > 0.02:
        halo = QRadialGradient(QPointF(0, 18.5), 19)
        for part, alpha in ((0, 170), (0.45, 85), (1, 0)):
            halo.setColorAt(part, translucide("#FFB347", round(alpha * nuit)))
        p.setBrush(halo)
        p.drawEllipse(QPointF(0, 18.5), 19, 19)

    # Anse de fil de fer
    anse = QPainterPath(QPointF(-8.8, 15))
    anse.cubicTo(-8.2, 4.5, -2.6, 0, 0, 0)
    anse.cubicTo(2.6, 0, 8.2, 4.5, 8.8, 15)
    _tracer(p, anse, ("#39405A", 1.3), ("#A3AEC9", 0.5))

    # Côtes de la citrouille, des bords vers le milieu
    contour = _disque(0, 19, 10.6, 8.3)
    _remplir(p, contour, "#B4501C")
    for x, rx in ((-6.6, 4.2), (6.6, 4.2), (-3.5, 4.4), (3.5, 4.4), (0, 4.0)):
        cote = QRadialGradient(QPointF(x - 1, 15.6), 11)
        cote.setColorAt(0, translucide("#FFB45C", 255))
        cote.setColorAt(0.5, translucide("#F0852E", 255))
        cote.setColorAt(1, translucide("#B4501C", 255))
        ry = 8.4 - 0.13 * abs(x)
        _remplir(p, _disque(x, 19, rx, ry), cote, bord="#A8481A", ombre=False)

    queue = nageoire(
        (-1.6, 11.6),
        ((-1.4, 9), (-2.6, 7.6)),
        ((-0.4, 6.4), (0.6, 7.4)),
        ((1.0, 9.6), (1.9, 11.6)),
        ((0, 12.6), (-1.6, 11.6)),
    )
    _remplir(p, queue, "#6E9150", bord="#3F5E34", ombre=False)

    # Yeux, nez et sourire : creux sombres le jour, flamme la nuit
    lueur = QRadialGradient(QPointF(0, 19.5), 9)
    lueur.setColorAt(0, melanger("#6A2A12", "#FFF4B0", nuit))
    lueur.setColorAt(1, melanger("#4A1A0C", "#FFB53A", nuit))
    visage = [
        _polygone((-6.4, 18.2), (-4.4, 14.4), (-2.0, 18.2)),
        _polygone((6.4, 18.2), (4.4, 14.4), (2.0, 18.2)),
        _polygone((-0.9, 20.2), (0, 18.6), (0.9, 20.2)),
        _polygone(
            (-6.6, 20.4),
            (-4.6, 21.8),
            (-3.4, 21.4),
            (-2.4, 22.6),
            (-0.9, 22.8),
            (0, 21.8),
            (0.9, 22.8),
            (2.4, 22.6),
            (3.4, 21.4),
            (4.6, 21.8),
            (6.6, 20.4),
            (4.8, 24.0),
            (2.4, 25.2),
            (1.5, 24.0),
            (0, 25.6),
            (-1.5, 24.0),
            (-2.4, 25.2),
            (-4.8, 24.0),
        ),
    ]
    for trou in visage:
        _remplir(p, trou, lueur, bord="#8A3A14", ombre=False, epaisseur=0.45)


# 8 -- Noël : boule et houx ----------------------------------------------------


def _boule(p: QPainter, nuit: float) -> None:
    """Boule de verre rouge à frise dorée, sous un brin de houx."""

    _boucle(p, 9, "#F3D48C", "#8F5A22")
    centre = QPointF(0, 18.8)
    verre = QRadialGradient(centre, 9.2, centre + QPointF(-3.2, -3.8))
    for part, couleur in (
        (0, "#FF8C94"),
        (0.35, "#E03A50"),
        (0.80, "#A61D38"),
        (1, "#7A1230"),
    ):
        verre.setColorAt(part, translucide(couleur, 255))
    boule = _disque(0, 18.8, 9.0)
    _remplir(p, boule, verre, bord="#6E0F2A")

    # Frise dorée, qui suit la rondeur
    p.save()
    p.setClipPath(boule, Qt.ClipOperation.IntersectClip)
    for dy in (-1.0, 5.6):
        filet = QPainterPath(QPointF(-9.4, 16.4 + dy))
        filet.quadTo(0, 19.6 + dy, 9.4, 16.4 + dy)
        _tracer(p, filet, (OR_SOMBRE, 1.1), (OR_CLAIR, 0.6))
    for i in range(5):
        x = (-7.4, -4.0, 0, 4.0, 7.4)[i]
        y, large = 20.9 - 0.022 * x * x, 1.5 - 0.09 * abs(x)
        losange = _polygone((x, y - 1.8), (x + large, y), (x, y + 1.8), (x - large, y))
        p.fillPath(losange, translucide(OR_CLAIR, 255))
    p.restore()
    p.fillPath(_disque(-3.6, 14.4, 2.2, 1.4), translucide("#FFFFFF", 165))
    p.fillPath(_disque(4.6, 24.0, 1.7, 0.9), translucide("#FFC2C8", 90))

    # Culot de laiton
    culot = QPainterPath()
    culot.addRoundedRect(QRectF(-2.3, 8.0, 4.6, 2.9), 0.7, 0.7)
    _remplir(p, culot, OR, bord=OR_SOMBRE, ombre=False)

    # Feuilles de houx piquantes et baies
    for sens in (-1, 1):
        p.save()
        p.translate(sens * 0.6, 8.6)
        p.rotate(-14 if sens > 0 else 194)
        houx = nageoire(
            (0, 0),
            ((1.2, -1.2), (1.8, -2.6)),
            ((3.0, -1.4), (4.6, -2.8)),
            ((5.6, -1.4), (7.4, -2.0)),
            ((7.8, -0.8), (10.0, 0.2)),
            ((7.8, 0.8), (7.4, 2.0)),
            ((5.6, 1.4), (4.6, 2.8)),
            ((3.0, 1.4), (1.8, 2.6)),
            ((1.2, 1.2), (0, 0)),
        )
        _remplir(
            p,
            houx,
            degrade_haut_bas(-3, 3, (0, "#5FB27A"), (1, "#26714E")),
            bord="#174F38",
            epaisseur=0.5,
        )
        nervure = QPainterPath(QPointF(0.6, 0))
        nervure.lineTo(9, 0.2)
        _tracer(p, nervure, (translucide("#D3F0D8", 170), 0.45))
        p.restore()
    for x, y in ((-1.7, 9.1), (1.7, 9.3), (0, 7.2)):
        baie = QRadialGradient(QPointF(x - 0.6, y - 0.7), 2.6)
        baie.setColorAt(0, translucide("#FF9A9E", 255))
        baie.setColorAt(0.5, translucide("#D8293F", 255))
        baie.setColorAt(1, translucide("#8E1230", 255))
        _remplir(
            p, _disque(x, y, 1.75), baie, bord="#6E0F2A", ombre=False, epaisseur=0.4
        )


# 9 -- Choix de l'objet --------------------------------------------------------


# Noms utilisés dans « themes_temporaires.yaml »
OBJETS: dict[str, Callable[[QPainter, float], None]] = {
    "flûtes": _flutes,
    "poêle": _poele,
    "coeur": _coeur,
    "nichoir": _nichoir,
    "feuilles": _feuillage,
    "citrouille": _citrouille,
    "boule": _boule,
}


def dessiner_objet_pendu(
    painter: QPainter, nom: str, attache: QPointF, angle: float, nuit: float = 0.0
) -> None:
    """
    Dessine un objet de fête pendu à son crochet.

    nom : clef de ``OBJETS`` ; attache : creux du crochet ; angle : inclinaison de
    l'objet qui se balance, en degrés ; nuit : 1 en pleine nuit, 0 le jour.
    """

    painter.save()
    painter.translate(attache)
    painter.rotate(angle)
    painter.setPen(Qt.PenStyle.NoPen)
    OBJETS[nom](painter, nuit)
    painter.restore()
