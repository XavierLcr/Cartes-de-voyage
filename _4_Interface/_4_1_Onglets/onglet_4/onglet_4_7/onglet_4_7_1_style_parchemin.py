################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_7                                #
# Onglet 4.7.1 – Parchemin : papier, rouleaux, lettrine et sceau               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random
from functools import lru_cache

import numpy as np
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QFont,
    QImage,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
    QRadialGradient,
)

from _0_Utilitaires._0_02_couleurs import avec_alpha, degrade, degrade_vertical
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import (
    courbe_approchee,
)
from _4_Interface._4_3_Dessins._4_3_0_outils import dessiner_tache

# Palette commune à tout l'onglet 4.7
ENCRE = "#3B2B20"
ENCRE_ROUSSE = "#8A5A33"
ENCRE_PRUNE = "#5E2D63"
IVOIRE = "#F6ECD6"
PRUNE_CLAIR = "#7A4F8C"
PRUNE = "#54305F"
PRUNE_SOMBRE = "#2F1838"
LAITON_CLAIR = "#FBE7B2"
LAITON = "#CFA24C"
LAITON_SOMBRE = "#76521D"

LISSAGE = (
    QPainter.RenderHint.Antialiasing
    | QPainter.RenderHint.TextAntialiasing
    | QPainter.RenderHint.SmoothPixmapTransform
)

# La texture du papier se répète tous les PERIODE pixels, sans raccord visible.
PERIODE = 720
RECOUVREMENT = 2
LARGEUR_GRAIN = 760


# 1 -- Matières ----------------------------------------------------------------


def bruit(hauteur: int, largeur: int, filtre, graine: int) -> np.ndarray:
    """Bruit continu d'un bord à l'autre, donc répétable sans raccord.

    `filtre` reçoit les fréquences verticales et horizontales, en cycles par
    pixel, et renvoie leur intensité. Le résultat a un écart-type de 1.
    """

    rng = np.random.default_rng(graine)
    fy = np.fft.fftfreq(hauteur)[:, None]
    fx = np.fft.rfftfreq(largeur)[None, :]

    spectre = np.exp(2j * np.pi * rng.random((hauteur, fx.size))) * filtre(fy, fx)
    spectre[0, 0] = 0
    resultat = np.fft.irfft2(spectre, s=(hauteur, largeur))

    return resultat / resultat.std()


def image_depuis_tableau(couleurs: np.ndarray, ratio: float) -> QImage:
    """Image opaque construite à partir d'un tableau (hauteur, largeur, RVB)."""

    hauteur, largeur = couleurs.shape[:2]
    pixels = np.full((hauteur, largeur, 4), 255, np.uint8)
    # Qt attend les octets dans l'ordre bleu, vert, rouge, alpha
    pixels[..., :3] = np.clip(couleurs, 0, 255)[..., ::-1]

    # La copie rend l'image indépendante du tableau numpy.
    image = QImage(
        pixels.tobytes(), largeur, hauteur, 4 * largeur, QImage.Format.Format_RGB32
    ).copy()
    image.setDevicePixelRatio(ratio)

    return image


def laiton(rect: QRectF, clarte: int = 100):
    """Laiton poli éclairé par le haut."""

    return degrade_vertical(
        rect,
        (0.0, QColor("#E3BC69").lighter(clarte)),
        (0.25, QColor(LAITON_CLAIR).lighter(clarte)),
        (0.6, QColor(LAITON).lighter(clarte)),
        (1.0, LAITON_SOMBRE),
    )


# 2 -- Papier ------------------------------------------------------------------


@lru_cache(maxsize=2)
def _grain_papier(ratio: float) -> QImage:
    """Peau du parchemin : nuages, fibres et taches de vieillissement."""

    hauteur, largeur = round(PERIODE * ratio), round(LARGEUR_GRAIN * ratio)

    def filtre_matiere(fy, fx):
        fy, fx = fy * ratio, fx * ratio
        f = np.hypot(fy, fx)
        nuages = 1.0 * np.exp(-((f * 60) ** 2))
        fibres = 0.17 * np.exp(-((fx * 26) ** 2) - (fy * 2.2) ** 2)
        grain = 0.045 * np.exp(-((f * 1.6) ** 2))
        return nuages + fibres + grain

    def filtre_taches(fy, fx):
        return np.exp(-((np.hypot(fy, fx) * ratio * 75) ** 2))

    matiere = bruit(hauteur, largeur, filtre_matiere, graine=7)[..., None]
    taches = bruit(hauteur, largeur, filtre_taches, graine=21)[..., None]
    taches = np.clip((taches - 0.7) / 1.8, 0, 1)

    couleurs = np.array([242, 229, 200]) + matiere * np.array([4.2, 4.8, 6.0])
    couleurs = (
        couleurs * (1 - 0.34 * taches) + np.array([206, 170, 116]) * 0.34 * taches
    )

    return image_depuis_tableau(couleurs, ratio)


def _bord_irregulier(graine: int) -> list[float]:
    """Creux du bord du papier, pixel par pixel, sur une période."""

    rng = random.Random(graine)
    ondes = [
        (rng.uniform(0.2, 1.0) * 2.0 / k**0.45, k, rng.uniform(0, math.tau))
        for k in (2, 5, 9, 14, 23, 37, 52, 71)
    ]
    creux = [
        sum(a * math.sin(math.tau * k * y / PERIODE + p) for a, k, p in ondes)
        for y in range(PERIODE)
    ]

    # Quelques petites déchirures
    for _ in range(5):
        centre, ampleur = rng.randrange(PERIODE), rng.uniform(2.5, 5.0)
        demi = rng.randint(4, 9)
        for d in range(-demi, demi + 1):
            creux[(centre + d) % PERIODE] += ampleur * (1 - abs(d) / demi)

    plancher = min(creux)

    return [c - plancher for c in creux]


@lru_cache(maxsize=4)
def bande_papier(largeur: int, ratio: float) -> QPixmap:
    """Bande de parchemin aux bords irréguliers, à répéter verticalement.

    Elle dépasse un peu sa période : deux bandes successives se recouvrent, ce
    qui évite un trait clair au raccord lorsqu'il tombe entre deux pixels.
    """

    hauteur = PERIODE + RECOUVREMENT
    image = QPixmap(round(largeur * ratio), round(hauteur * ratio))
    image.setDevicePixelRatio(ratio)
    image.fill(Qt.GlobalColor.transparent)

    gauche, droite = _bord_irregulier(3), _bord_irregulier(11)
    # Le tracé déborde de l'image, dont le raccord doit rester opaque.
    lignes = range(-2, hauteur + 3, 2)
    points_gauche = [QPointF(gauche[y % PERIODE], y) for y in lignes]
    points_droite = [QPointF(largeur - droite[y % PERIODE], y) for y in lignes]

    contour = QPainterPath()
    contour.addPolygon(QPolygonF(points_gauche + points_droite[::-1]))
    contour.closeSubpath()

    painter = QPainter(image)
    painter.setRenderHints(LISSAGE)
    painter.setClipPath(contour)

    grain = _grain_papier(ratio)
    for x in range(0, largeur, LARGEUR_GRAIN):
        painter.drawImage(QPointF(x, 0), grain)
        painter.drawImage(QPointF(x, PERIODE), grain)

    # Bords brunis par les années
    brun, clair = QColor(120, 78, 32, 120), QColor(120, 78, 32, 0)
    for bord, vers in ((0, 1), (largeur, -1)):
        for profondeur in (58, 16):
            painter.fillRect(
                QRectF(min(bord, bord + vers * profondeur), 0, profondeur, hauteur),
                degrade(
                    QPointF(bord, 0),
                    QPointF(bord + vers * profondeur, 0),
                    (0.0, avec_alpha(brun, 82)),
                    (0.45, avec_alpha(brun, 26)),
                    (1.0, clair),
                ),
            )

    # Tranche du papier, claire à gauche et sombre à droite
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor(255, 246, 220, 150), 1.6))
    painter.drawPolyline(QPolygonF(points_gauche))
    painter.setPen(QPen(QColor(92, 58, 22, 150), 1.6))
    painter.drawPolyline(QPolygonF(points_droite))
    painter.end()

    return image


def dessiner_papier(
    painter: QPainter, bande: QPixmap, zone: QRectF, decalage: float
) -> None:
    """Remplit la zone de papier ; `decalage` est la longueur déjà déroulée."""

    painter.save()
    painter.setClipRect(zone, Qt.ClipOperation.IntersectClip)
    y = zone.top() - decalage % PERIODE
    while y < zone.bottom():
        painter.drawPixmap(QPointF(zone.left(), y), bande)
        y += PERIODE
    painter.restore()


# 3 -- Rouleaux ----------------------------------------------------------------


DEBORD_BAGUETTE = 25


@lru_cache(maxsize=4)
def _baguette(largeur: int, ratio: float) -> QPixmap:
    """Baguette de noyer et ses deux pommeaux de laiton, sous le papier."""

    d, demi = DEBORD_BAGUETTE, 13.0
    image = QPixmap(round((largeur + 2 * d) * ratio), round(2 * demi * ratio))
    image.setDevicePixelRatio(ratio)
    image.fill(Qt.GlobalColor.transparent)

    painter = QPainter(image)
    painter.setRenderHints(LISSAGE)

    bois = QRectF(9, demi - 5.5, largeur + 2 * d - 18, 11)
    painter.setPen(QPen(QColor("#23120A"), 0.8))
    painter.setBrush(
        degrade_vertical(
            bois, (0.0, "#5D3A25"), (0.3, "#A97650"), (0.6, "#6B432B"), (1.0, "#2E190F")
        )
    )
    painter.drawRect(bois)

    for sens, bord in ((-1, d), (1, d + largeur)):
        # Du papier vers l'extérieur : bague, gorge, olive et bouton
        for ecart, longueur, h in (
            (1, 4.5, 10),
            (5.5, 3, 6.5),
            (8.5, 11, 9),
            (19.5, 4, 4),
        ):
            x = bord + sens * ecart if sens > 0 else bord - ecart - longueur
            piece = QRectF(x, demi - h, longueur, 2 * h)
            painter.setPen(QPen(QColor("#4F3510"), 0.7))
            painter.setBrush(laiton(piece))
            painter.drawRoundedRect(piece, min(longueur, h) * 0.5, h * 0.55)

    painter.end()

    return image


def dessiner_rouleau(
    painter: QPainter,
    bande: QPixmap,
    x: float,
    y: float,
    largeur: int,
    rayon: float,
    decalage: float,
    ratio: float,
) -> None:
    """Dessine le papier enroulé sur sa baguette, centrée en hauteur sur `y`."""

    zone = QRectF(x - 1, y - rayon, largeur + 2, 2 * rayon)

    # Ombre portée, vers le bas, fondue aux deux bouts
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(24, 10, 20, 17))
    for i in range(7):
        ombre = QRectF(x - 5 + i, y, largeur + 14 - 2 * i, rayon + 13 - 2 * i)
        painter.drawRoundedRect(ombre, 7, 7)
    painter.drawPixmap(QPointF(x - DEBORD_BAGUETTE, y - 13), _baguette(largeur, ratio))

    # Le grain du papier défile sur le rouleau, que le dégradé arrondit.
    contour = QPainterPath()
    contour.addRoundedRect(zone, 3.5, 5)
    painter.save()
    painter.setClipPath(contour, Qt.ClipOperation.IntersectClip)
    painter.fillRect(zone, QColor("#E2CEA2"))
    dessiner_papier(painter, bande, zone.adjusted(1, 0, -1, 0), decalage)
    painter.fillRect(
        zone,
        degrade_vertical(
            zone,
            (0.00, QColor(74, 42, 14, 120)),
            (0.16, QColor(120, 78, 32, 40)),
            (0.32, QColor(255, 252, 236, 130)),
            (0.52, QColor(140, 96, 44, 26)),
            (0.80, QColor(92, 56, 20, 120)),
            (1.00, QColor(46, 24, 8, 205)),
        ),
    )

    # Tranches des feuilles enroulées, visibles aux deux bouts
    painter.setPen(QPen(QColor(84, 52, 20, 85), 0.8))
    for i in range(1, int(rayon / 3) + 1):
        for cote in (-1, 1):
            h = y + cote * i * 3
            painter.drawLine(QPointF(zone.left(), h), QPointF(zone.left() + 9 - i, h))
            painter.drawLine(QPointF(zone.right(), h), QPointF(zone.right() - 9 + i, h))
    painter.restore()

    painter.setPen(QPen(QColor(70, 40, 14, 150), 0.8))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPath(contour)


# 4 -- Lettrine ----------------------------------------------------------------


def dessiner_lettrine(
    painter: QPainter, rect: QRectF, lettre: str, police: str
) -> None:
    """Initiale enluminée : ivoire sur fond prune, rinceaux et cadre d'or."""

    painter.save()

    painter.setPen(QPen(QColor(LAITON_SOMBRE), 0.8))
    painter.setBrush(laiton(rect))
    painter.drawRoundedRect(rect, 3, 3)

    fond = rect.adjusted(3, 3, -3, -3)
    painter.setBrush(
        degrade(
            fond.topLeft(), fond.bottomRight(), (0.0, PRUNE_CLAIR), (1.0, PRUNE_SOMBRE)
        )
    )
    painter.drawRect(fond)
    painter.setClipRect(fond)

    # Rinceaux : une volute par angle, avec ses feuilles
    centre, c = fond.center(), fond.width()
    for sx in (-1, 1):
        for sy in (-1, 1):
            painter.save()
            painter.translate(centre)
            painter.scale(sx * c / 2, sy * c / 2)
            volute = courbe_approchee(
                [
                    (0.02, 0.92),
                    (0.55, 0.96),
                    (0.96, 0.72),
                    (0.90, 0.30),
                    (0.58, 0.28),
                    (0.55, 0.60),
                    (0.76, 0.62),
                ]
            )
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(240, 205, 125, 200), 0.055))
            painter.drawPath(volute)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(240, 205, 125, 215))
            painter.drawEllipse(QPointF(0.75, 0.61), 0.075, 0.075)
            for x, y, angle in (
                (0.36, 0.86, -62),
                (0.92, 0.50, -160),
                (0.97, 0.97, 45),
            ):
                painter.save()
                painter.translate(x, y)
                painter.rotate(angle)
                painter.drawEllipse(QPointF(0.11, 0), 0.13, 0.05)
                painter.restore()
            painter.restore()

    caractere = QFont(police)
    caractere.setPixelSize(round(c * 0.86))
    caractere.setWeight(QFont.Weight.Bold)
    trace = QPainterPath()
    trace.addText(0, 0, caractere, lettre)
    trace.translate(centre - trace.boundingRect().center())
    painter.setPen(QPen(QColor(PRUNE_SOMBRE), 3.4))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPath(trace)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(degrade_vertical(fond, (0.15, "#FFFBEF"), (0.9, "#E9CF92")))
    painter.drawPath(trace)

    painter.restore()


# 5 -- Sceau de cire -----------------------------------------------------------


def _etoile(rayon: float, creux: float, depart: float) -> list[QPolygonF]:
    """Facettes d'une étoile à quatre branches, claires puis sombres."""

    facettes = []
    for i in range(4):
        angle = math.radians(depart + 90 * i)
        pointe = QPointF(math.sin(angle), -math.cos(angle)) * rayon
        for cote in (-1, 1):
            a = angle + cote * math.pi / 4
            base = QPointF(math.sin(a), -math.cos(a)) * creux
            facettes.append(QPolygonF([QPointF(0, 0), base, pointe]))

    return facettes


def dessiner_sceau(painter: QPainter, centre: QPointF, rayon: float) -> None:
    """Sceau de cire rouge frappé d'une rose des vents, sur un ruban prune."""

    painter.save()
    painter.translate(centre)

    # Ruban
    for sens in (-1, 1):
        ruban = QPolygonF(
            [
                QPointF(sens * rayon * 0.05, 0),
                QPointF(sens * rayon * 0.62, 0),
                QPointF(sens * rayon * 1.02, rayon * 1.72),
                QPointF(sens * rayon * 0.70, rayon * 1.52),
                QPointF(sens * rayon * 0.42, rayon * 1.80),
            ]
        )
        painter.setPen(QPen(QColor(PRUNE_SOMBRE), 0.7))
        painter.setBrush(
            degrade(
                QPointF(0, 0),
                QPointF(0, rayon * 1.8),
                (0.5, PRUNE_SOMBRE),
                (0.75, PRUNE_CLAIR),
                (1.0, PRUNE),
            )
        )
        painter.drawPolygon(ruban)

    # Cire coulée, au contour irrégulier
    rng = random.Random(5)
    dessiner_tache(
        painter, QPointF(1.5, 3), rayon * 1.2, rayon * 1.2, QColor(40, 10, 10, 130), 0.6
    )
    bords = [
        (
            math.sin(math.tau * i / 15) * rayon * (r := rng.uniform(0.93, 1.09)),
            -math.cos(math.tau * i / 15) * rayon * r,
        )
        for i in range(15)
    ]
    cire = QRadialGradient(
        QPointF(0, 0), rayon * 1.1, QPointF(-rayon * 0.4, -rayon * 0.5)
    )
    cire.setColorAt(0.0, QColor("#E2685A"))
    cire.setColorAt(0.45, QColor("#B93A35"))
    cire.setColorAt(1.0, QColor("#74181C"))
    painter.setPen(QPen(QColor("#5E1216"), 0.8))
    painter.setBrush(cire)
    painter.drawPath(courbe_approchee(bords, fermee=True))

    # Creux laissé par le cachet : sombre en haut, clair en bas
    creux = QRectF(-rayon * 0.74, -rayon * 0.74, rayon * 1.48, rayon * 1.48)
    painter.setBrush(degrade_vertical(creux, (0.0, "#94262A"), (1.0, "#BE423B")))
    painter.setPen(
        QPen(
            degrade_vertical(creux, (0.0, "#611418"), (1.0, "#EE8A78")),
            max(1.0, rayon * 0.07),
        )
    )
    painter.drawEllipse(creux)

    # Rose des vents en relief
    painter.setPen(Qt.PenStyle.NoPen)
    for longueur, base, depart in ((0.44, 0.16, 45), (0.64, 0.17, 0)):
        for i, facette in enumerate(_etoile(rayon * longueur, rayon * base, depart)):
            painter.setBrush(QColor("#E58070") if i % 2 == 0 else QColor("#7E1D20"))
            painter.drawPolygon(facette)

    # Reflet sur le bourrelet
    painter.setPen(
        QPen(
            QColor(255, 220, 205, 150),
            rayon * 0.09,
            cap=Qt.PenCapStyle.RoundCap,
        )
    )
    arc = QRectF(-rayon * 0.87, -rayon * 0.87, rayon * 1.74, rayon * 1.74)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawArc(arc, 118 * 16, 42 * 16)

    painter.restore()
