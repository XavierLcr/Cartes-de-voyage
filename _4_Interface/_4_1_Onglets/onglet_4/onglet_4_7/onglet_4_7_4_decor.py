################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_7                                #
# Onglet 4.7.4 – Décor : bureau de noyer, sous-main de cuir et objets          #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
from functools import lru_cache

import numpy as np
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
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

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_8_dessin import (
    RIVET_LAITON,
    dessiner_ombre,
    dessiner_rivet,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import (
    degrade,
    degrade_vertical,
    dessiner_tache,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_1_style_parchemin import (
    LAITON,
    LAITON_CLAIR,
    LAITON_SOMBRE,
    LISSAGE,
    PRUNE,
    PRUNE_CLAIR,
    PRUNE_SOMBRE,
    bruit,
    image_depuis_tableau,
    laiton,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_2_mappemonde import (
    terres_planisphere,
)

RAYON_COINS = 12.0
MARGE_CUIR = 13.0
OMBRE = QColor(18, 8, 18, 120)


# 1 -- Matières ----------------------------------------------------------------


@lru_cache(maxsize=2)
def _noyer(ratio: float) -> QImage:
    """Planche de noyer au fil horizontal, répétable sans raccord."""

    hauteur, largeur = round(192 * ratio), round(576 * ratio)

    def filtre(fy, fx):
        fy, fx = fy * ratio, fx * ratio
        veines = np.exp(-((fx * 240) ** 2) - (fy * 9) ** 2)
        fil = 0.10 * np.exp(-((fx * 60) ** 2) - (fy * 1.3) ** 2)
        return veines + fil

    fibre = bruit(hauteur, largeur, filtre, graine=12)
    # Les cernes naissent des lignes de niveau d'un bruit étiré.
    clarte = 0.5 + 0.17 * np.sin(2.6 * fibre) + 0.10 * fibre
    clarte = np.clip(clarte, 0, 1)[..., None]
    couleurs = np.array([56, 33, 22]) * (1 - clarte) + np.array([124, 80, 52]) * clarte

    return image_depuis_tableau(couleurs, ratio)


@lru_cache(maxsize=2)
def _grain_cuir(ratio: float) -> QImage:
    """Grain du cuir, en gris translucide à poser sur n'importe quelle teinte."""

    cote = round(256 * ratio)

    def filtre(fy, fx):
        f = np.hypot(fy, fx) * ratio
        return np.exp(-((f - 0.21) ** 2) / 0.006) + 0.35 * np.exp(-((f * 34) ** 2))

    relief = bruit(cote, cote, filtre, graine=31)
    alpha = np.clip(np.abs(relief) * 15, 0, 46).astype(np.uint8)
    pixels = np.zeros((cote, cote, 4), np.uint8)
    # Image prémultipliée : un pixel clair vaut son alpha, un pixel sombre zéro
    pixels[..., :3] = np.where(relief > 0, alpha // 2, 0)[..., None]
    pixels[..., 3] = np.where(relief > 0, alpha // 2, alpha)

    image = QImage(
        pixels.tobytes(),
        cote,
        cote,
        4 * cote,
        QImage.Format.Format_ARGB32_Premultiplied,
    ).copy()
    image.setDevicePixelRatio(ratio)

    return image


def _remplir(painter: QPainter, chemin: QPainterPath, image: QImage) -> None:
    """Remplit un tracé en répétant une texture à la densité de l'écran."""

    pinceau = QBrush(QPixmap.fromImage(image))
    painter.fillPath(chemin, pinceau)


def _rectangle(rect: QRectF, rayon: float) -> QPainterPath:
    """Tracé d'un rectangle arrondi."""

    chemin = QPainterPath()
    chemin.addRoundedRect(rect, rayon, rayon)

    return chemin


def dessiner_cuir(
    painter: QPainter, rect: QRectF, rayon: float, ratio: float, clarte: int = 100
) -> None:
    """Plaque de cuir prune, éclairée depuis le haut à gauche."""

    chemin = _rectangle(rect, rayon)
    lumiere = QRadialGradient(
        rect.topLeft() + QPointF(rect.width() * 0.28, rect.height() * 0.1),
        math.hypot(rect.width(), rect.height()) * 0.85,
    )
    lumiere.setColorAt(0.0, QColor(PRUNE_CLAIR).lighter(clarte))
    lumiere.setColorAt(0.45, QColor(PRUNE).lighter(clarte))
    lumiere.setColorAt(1.0, QColor(PRUNE_SOMBRE).lighter(clarte))
    painter.fillPath(chemin, lumiere)
    _remplir(painter, chemin, _grain_cuir(ratio))


# 2 -- Objets posés sur le bureau ----------------------------------------------


## 2.1 -- Boussole -------------------------------------------------------------


def dessiner_boussole(painter: QPainter, centre: QPointF, rayon: float) -> None:
    """Boussole de poche ouverte, sans son aiguille, dessinée à part."""

    r = rayon
    painter.save()
    painter.translate(centre)
    dessiner_tache(painter, QPointF(4, 6), r * 1.22, r * 1.22, OMBRE, 0.72)

    # Anneau de suspension
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor(LAITON_SOMBRE), r * 0.16))
    painter.drawEllipse(QPointF(0, -r * 1.17), r * 0.19, r * 0.19)
    painter.setPen(QPen(QColor("#E9C878"), r * 0.08))
    painter.drawEllipse(QPointF(0, -r * 1.17), r * 0.19, r * 0.19)

    # Boîtier
    boitier = QRectF(-r, -r, 2 * r, 2 * r)
    painter.setPen(QPen(QColor("#4F3510"), 0.8))
    painter.setBrush(
        degrade(
            boitier.topLeft(),
            boitier.bottomRight(),
            (0.10, LAITON_CLAIR),
            (0.40, LAITON),
            (0.62, "#8D6426"),
            (0.90, "#E5C072"),
        )
    )
    painter.drawEllipse(boitier)
    painter.setBrush(
        degrade(
            boitier.topLeft(),
            boitier.bottomRight(),
            (0.15, "#5E4014"),
            (0.85, "#F0D590"),
        )
    )
    painter.drawEllipse(QPointF(0, 0), r * 0.84, r * 0.84)

    # Cadran
    cadran = QRadialGradient(QPointF(-r * 0.2, -r * 0.25), r * 1.1)
    cadran.setColorAt(0.0, QColor("#FFFDF5"))
    cadran.setColorAt(1.0, QColor("#DDCDA8"))
    painter.setPen(QPen(QColor(60, 40, 20, 150), 0.8))
    painter.setBrush(cadran)
    painter.drawEllipse(QPointF(0, 0), r * 0.78, r * 0.78)

    for i in range(72):
        angle = math.tau * i / 72
        sens = QPointF(math.sin(angle), -math.cos(angle))
        debut = 0.62 if i % 18 == 0 else 0.67 if i % 6 == 0 else 0.70
        painter.setPen(QPen(QColor(60, 40, 28, 200), 0.9 if i % 6 == 0 else 0.45))
        painter.drawLine(sens * r * debut, sens * r * 0.74)

    # Rose à huit branches : une moitié claire, une moitié sombre
    painter.setPen(QPen(QColor(60, 36, 70, 170), 0.4))
    for branches, longueur, base in (
        ((45, 135, 225, 315), 0.40, 0.11),
        ((0, 90, 180, 270), 0.56, 0.12),
    ):
        for depart in branches:
            angle = math.radians(depart)
            pointe = QPointF(math.sin(angle), -math.cos(angle)) * r * longueur
            for cote, teinte in ((-1, PRUNE_CLAIR), (1, "#EADFC4")):
                a = angle + cote * math.pi / 4
                creux = QPointF(math.sin(a), -math.cos(a)) * r * base
                painter.setBrush(QColor(teinte))
                painter.drawPolygon(QPolygonF([QPointF(0, 0), creux, pointe]))

    painter.restore()


def dessiner_aiguille(
    painter: QPainter, centre: QPointF, rayon: float, angle: float
) -> None:
    """Aiguille de la boussole et reflet de son verre."""

    r = rayon
    painter.save()
    painter.translate(centre)

    for decalage, teintes in (
        (QPointF(1.4, 2.2), None),
        (QPointF(0, 0), (("#E2574C", "#A92E2E"), ("#6A7FA6", "#33446B"))),
    ):
        painter.save()
        painter.translate(decalage)
        painter.rotate(angle)
        for i, sens in enumerate((-1, 1)):
            for j, cote in enumerate((-1, 1)):
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(
                    QColor(teintes[i][j]) if teintes else QColor(30, 14, 20, 38)
                )
                painter.drawPolygon(
                    QPolygonF(
                        [
                            QPointF(0, 0),
                            QPointF(cote * r * 0.085, 0),
                            QPointF(0, sens * r * 0.62),
                        ]
                    )
                )
        painter.restore()

    pivot = QRadialGradient(QPointF(-r * 0.03, -r * 0.03), r * 0.1)
    pivot.setColorAt(0.0, QColor("#FFF6D6"))
    pivot.setColorAt(1.0, QColor(LAITON_SOMBRE))
    painter.setBrush(pivot)
    painter.drawEllipse(QPointF(0, 0), r * 0.085, r * 0.085)

    # Reflet en croissant sur le verre
    disque, retrait = QPainterPath(), QPainterPath()
    disque.addEllipse(QPointF(0, 0), r * 0.76, r * 0.76)
    retrait.addEllipse(QPointF(r * 0.26, r * 0.34), r * 0.88, r * 0.88)
    painter.setBrush(QColor(255, 255, 255, 74))
    painter.drawPath(disque.subtracted(retrait))
    painter.restore()


## 2.2 -- Passeport ------------------------------------------------------------


def dessiner_passeport(painter: QPainter, centre: QPointF, taille: float) -> None:
    """Passeport bleu nuit et carte d'embarquement glissée entre ses pages."""

    painter.save()
    painter.translate(centre)
    painter.scale(taille / 100, taille / 100)

    # Carte d'embarquement, qui dépasse en haut
    painter.save()
    painter.rotate(9)
    billet = QRectF(-24, -66, 46, 90)
    dessiner_ombre(painter, billet, rayon=3, diffusion=5, decalage=3, alpha=80)
    painter.setPen(QPen(QColor(90, 70, 90, 120), 0.6))
    painter.setBrush(degrade_vertical(billet, (0.0, "#FFFFFF"), (1.0, "#E9E3EF")))
    painter.drawRoundedRect(billet, 3, 3)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#EE7D6A"))
    painter.drawRect(QRectF(-24, -60, 46, 7))
    painter.setBrush(QColor(70, 56, 86, 190))
    for x, l in ((-20, 2), (-16.5, 1), (-14, 2.6), (-10, 1), (-7.6, 1.6), (-4.4, 2.6)):
        painter.drawRect(QRectF(x, -49, l, 11))
    painter.restore()

    # Tranche des pages puis couverture
    painter.rotate(-7)
    livret = QRectF(-34, -44, 68, 94)
    dessiner_ombre(painter, livret, rayon=5, diffusion=7, decalage=5, alpha=130)
    painter.setPen(QPen(QColor("#8E8676"), 0.6))
    painter.setBrush(QColor("#EFE8D8"))
    painter.drawRoundedRect(livret.translated(1.8, 1.6), 4, 4)
    painter.setPen(QPen(QColor("#101B33"), 0.8))
    painter.setBrush(
        degrade(
            livret.topLeft(),
            livret.bottomRight(),
            (0.0, "#3F6396"),
            (0.5, "#294673"),
            (1.0, "#1B2F54"),
        )
    )
    painter.drawRoundedRect(livret, 5, 5)
    painter.setPen(QPen(QColor(10, 18, 40, 110), 1))
    painter.drawLine(QPointF(-28.5, -43), QPointF(-28.5, 49))
    painter.setPen(QPen(QColor(255, 255, 255, 34), 1))
    painter.drawLine(QPointF(-27.5, -43), QPointF(-27.5, 49))

    # Dorures : globe et titres
    dore = QColor("#EBCB82")
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(dore, 1.3))
    globe = QPointF(3, 0)
    painter.drawEllipse(globe, 15, 15)
    painter.setPen(QPen(dore, 0.8))
    painter.drawEllipse(globe, 6.5, 15)
    painter.drawLine(globe - QPointF(0, 15), globe + QPointF(0, 15))
    painter.drawLine(globe - QPointF(15, 0), globe + QPointF(15, 0))
    for h in (-8, 8):
        painter.drawLine(globe + QPointF(-12.7, h), globe + QPointF(12.7, h))
    painter.setPen(QPen(dore, 2.4, cap=Qt.PenCapStyle.RoundCap))
    painter.drawLine(QPointF(-11, -31), QPointF(17, -31))
    painter.setPen(QPen(dore, 1.4, cap=Qt.PenCapStyle.RoundCap))
    painter.drawLine(QPointF(-6, -25), QPointF(12, -25))
    painter.drawLine(QPointF(-13, 31), QPointF(19, 31))
    painter.setPen(QPen(dore, 1.1))
    painter.drawRoundedRect(QRectF(-3, 37, 12, 7), 1.5, 1.5)
    painter.drawEllipse(QPointF(3, 40.5), 1.9, 1.9)

    painter.restore()


## 2.3 -- Loupe ----------------------------------------------------------------


def dessiner_loupe(painter: QPainter, centre: QPointF, rayon: float) -> None:
    """Loupe de laiton, dont le verre grossit la carte dorée du sous-main."""

    r = rayon
    painter.save()
    painter.translate(centre)
    dessiner_tache(painter, QPointF(4, 6), r * 1.2, r * 1.2, OMBRE, 0.7)

    # Manche, vers le bas à droite
    painter.save()
    painter.rotate(-26)
    manche = QRectF(-r * 0.17, r * 1.22, r * 0.34, r * 1.45)
    dessiner_ombre(painter, manche, rayon=r * 0.15, diffusion=5, decalage=4, alpha=120)
    horizontal = (manche.topLeft(), manche.topRight())
    painter.setPen(QPen(QColor("#1F1009"), 0.7))
    painter.setBrush(
        degrade(*horizontal, (0.0, "#4A2B1B"), (0.35, "#A8714A"), (1.0, "#2E190F"))
    )
    painter.drawRoundedRect(manche, r * 0.16, r * 0.16)
    metal = degrade(
        *horizontal, (0.0, LAITON_SOMBRE), (0.35, LAITON_CLAIR), (1.0, LAITON_SOMBRE)
    )
    painter.setPen(QPen(QColor("#4F3510"), 0.7))
    painter.setBrush(metal)
    painter.drawRoundedRect(QRectF(-r * 0.12, r * 0.98, r * 0.24, r * 0.3), 1, 1)
    painter.drawRoundedRect(QRectF(-r * 0.2, r * 1.2, r * 0.4, r * 0.16), 1.5, 1.5)
    painter.drawRoundedRect(QRectF(-r * 0.2, r * 2.5, r * 0.4, r * 0.18), 2, 2)
    painter.restore()

    # Verre : cuir éclairci et fragment de carte agrandi
    verre = QPainterPath()
    verre.addEllipse(QPointF(0, 0), r * 0.9, r * 0.9)
    fond = QRadialGradient(QPointF(-r * 0.2, -r * 0.3), r * 1.3)
    fond.setColorAt(0.0, QColor("#A07BB2"))
    fond.setColorAt(1.0, QColor("#5C3569"))
    painter.fillPath(verre, fond)
    painter.save()
    painter.setClipPath(verre, Qt.ClipOperation.IntersectClip)
    painter.scale(r * 5.5, r * 5.5)
    painter.translate(-0.10, 0.20)
    painter.setPen(QPen(QColor(LAITON_CLAIR), 0.016))
    painter.setBrush(QColor(251, 231, 178, 60))
    painter.drawPath(terres_planisphere())
    painter.restore()

    # Monture
    cadre = QRectF(-r, -r, 2 * r, 2 * r)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor("#4F3510"), r * 0.19))
    painter.drawEllipse(QPointF(0, 0), r * 0.95, r * 0.95)
    painter.setPen(
        QPen(
            degrade(
                cadre.topLeft(),
                cadre.bottomRight(),
                (0.12, LAITON_CLAIR),
                (0.5, LAITON),
                (0.88, LAITON_SOMBRE),
            ),
            r * 0.14,
        )
    )
    painter.drawEllipse(QPointF(0, 0), r * 0.95, r * 0.95)

    # Reflets du verre
    painter.setPen(Qt.PenStyle.NoPen)
    retrait = QPainterPath()
    retrait.addEllipse(QPointF(r * 0.3, r * 0.38), r * 1.02, r * 1.02)
    painter.setBrush(QColor(255, 255, 255, 95))
    painter.drawPath(verre.subtracted(retrait))
    painter.restore()


## 2.4 -- Encrier --------------------------------------------------------------


def dessiner_encrier(painter: QPainter, centre: QPointF, rayon: float) -> None:
    """Encrier de cristal vu de dessus, à la collerette de laiton."""

    r = rayon
    painter.save()
    painter.translate(centre)
    corps = QRectF(-r, -r, 2 * r, 2 * r)
    dessiner_ombre(painter, corps, rayon=r * 0.36, diffusion=8, decalage=5, alpha=150)

    # Bloc de verre et ses quatre pans taillés
    painter.setPen(QPen(QColor("#13203B"), 0.9))
    painter.setBrush(
        degrade(
            corps.topLeft(),
            corps.bottomRight(),
            (0.0, "#9DB9DD"),
            (0.4, "#4E70A3"),
            (1.0, "#1D3054"),
        )
    )
    painter.drawRoundedRect(corps, r * 0.36, r * 0.36)
    e, i = r * 0.90, r * 0.66
    pans = (
        (((-i, -e), (i, -e), (i, -i), (-i, -i)), QColor(255, 255, 255, 120)),
        (((-e, -i), (-i, -i), (-i, i), (-e, i)), QColor(255, 255, 255, 74)),
        (((e, -i), (i, -i), (i, i), (e, i)), QColor(10, 18, 40, 70)),
        (((-i, e), (i, e), (i, i), (-i, i)), QColor(10, 18, 40, 105)),
    )
    painter.setPen(Qt.PenStyle.NoPen)
    for points, teinte in pans:
        painter.setBrush(teinte)
        painter.drawPolygon(QPolygonF([QPointF(x, y) for x, y in points]))

    # Collerette et encre
    collerette = QRectF(-r * 0.58, -r * 0.58, r * 1.16, r * 1.16)
    painter.setPen(QPen(QColor("#4F3510"), 0.8))
    painter.setBrush(
        degrade(
            collerette.topLeft(),
            collerette.bottomRight(),
            (0.12, LAITON_CLAIR),
            (0.5, LAITON),
            (0.9, LAITON_SOMBRE),
        )
    )
    painter.drawEllipse(collerette)
    encre = QRadialGradient(QPointF(0, r * 0.12), r * 0.44)
    encre.setColorAt(0.0, QColor("#33233F"))
    encre.setColorAt(1.0, QColor("#0D0712"))
    painter.setBrush(encre)
    painter.drawEllipse(QPointF(0, 0), r * 0.40, r * 0.40)
    painter.setPen(
        QPen(QColor(220, 210, 240, 120), r * 0.05, cap=Qt.PenCapStyle.RoundCap)
    )
    painter.drawArc(QRectF(-r * 0.3, -r * 0.3, r * 0.6, r * 0.6), 205 * 16, 70 * 16)
    painter.restore()


# 3 -- Bureau complet ----------------------------------------------------------


def _dessiner_dorures(painter: QPainter, cuir: QRectF) -> None:
    """Planisphère, filets et coins dorés du sous-main, avec sa couture."""

    painter.save()
    painter.setClipPath(_rectangle(cuir.adjusted(17, 17, -17, -17), 4))
    echelle = max(cuir.width() / 2.02, cuir.height() / 1.35)
    painter.translate(cuir.center() + QPointF(0, cuir.height() * 0.06))
    painter.scale(echelle, echelle)
    painter.setPen(QPen(QColor(251, 214, 140, 26), 0.8 / echelle))
    for i in range(-11, 12):
        painter.drawLine(QPointF(i / 12, -1), QPointF(i / 12, 1))
        painter.drawLine(QPointF(-1.2, i / 12), QPointF(1.2, i / 12))
    painter.setPen(QPen(QColor(247, 211, 136, 120), 1.0 / echelle))
    painter.setBrush(QColor(247, 211, 136, 20))
    painter.drawPath(terres_planisphere())
    painter.restore()

    painter.setBrush(Qt.BrushStyle.NoBrush)

    # Couture : chaque point a son ombre
    couture = _rectangle(cuir.adjusted(5.5, 5.5, -5.5, -5.5), 5)
    for decalage, teinte in ((0.9, QColor(20, 6, 26, 130)), (0, QColor("#C9AAD6"))):
        fil = QPen(teinte, 1.3, cap=Qt.PenCapStyle.RoundCap)
        fil.setDashPattern([3.2, 3.0])
        painter.setPen(fil)
        painter.drawPath(couture.translated(0, decalage))

    for retrait, epaisseur, force in ((12, 1.5, 210), (15.5, 0.7, 150)):
        painter.setPen(QPen(QColor(232, 194, 112, force), epaisseur))
        painter.drawPath(
            _rectangle(cuir.adjusted(retrait, retrait, -retrait, -retrait), 3)
        )

    # Coins de laiton
    c = 25.0
    for x, y, sx, sy in (
        (cuir.left(), cuir.top(), 1, 1),
        (cuir.right(), cuir.top(), -1, 1),
        (cuir.left(), cuir.bottom(), 1, -1),
        (cuir.right(), cuir.bottom(), -1, -1),
    ):
        coin = QPainterPath(QPointF(x - sx, y - sy))
        coin.lineTo(x + sx * c, y - sy)
        coin.quadTo(x + sx * c * 0.42, y + sy * c * 0.42, x - sx, y + sy * c)
        coin.closeSubpath()
        painter.fillPath(coin.translated(1.2, 2), QColor(18, 8, 18, 110))
        painter.setPen(QPen(QColor("#4F3510"), 0.8))
        painter.setBrush(
            degrade(
                QPointF(x, y) + QPointF(min(0, sx) * c, min(0, sy) * c),
                QPointF(x, y) + QPointF(max(0, sx) * c, max(0, sy) * c),
                (0.0, LAITON_CLAIR),
                (0.55, LAITON),
                (1.0, "#8D6426"),
            )
        )
        painter.drawPath(coin)
        dessiner_rivet(painter, QPointF(x + sx * 6.5, y + sy * 6.5), 1.9, RIVET_LAITON)


def _dessiner_facade(painter: QPainter, facade: QRectF, ratio: float) -> None:
    """Chant mouluré du plateau puis tiroir, qui reçoit les commandes."""

    chant = QRectF(facade.left(), facade.top(), facade.width(), 11)
    painter.fillRect(facade, QColor(20, 8, 6, 92))
    painter.fillRect(chant, QColor(130, 86, 58, 70))
    painter.fillRect(
        chant,
        degrade_vertical(
            chant,
            (0.0, QColor(255, 226, 180, 95)),
            (0.25, QColor(255, 226, 180, 30)),
            (0.6, QColor(20, 8, 4, 60)),
            (1.0, QColor(20, 8, 4, 190)),
        ),
    )
    if facade.height() < 40:
        return

    # Tiroir en léger relief
    tiroir = facade.adjusted(12, 17, -12, -9)
    dessiner_ombre(painter, tiroir, rayon=5, diffusion=5, decalage=1, alpha=170)
    chemin = _rectangle(tiroir, 5)
    _remplir(painter, chemin, _noyer(ratio))
    painter.fillPath(
        chemin,
        degrade_vertical(
            tiroir, (0.0, QColor(255, 214, 160, 46)), (1.0, QColor(20, 6, 2, 96))
        ),
    )
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(
        QPen(
            degrade_vertical(
                tiroir, (0.0, QColor(255, 222, 176, 150)), (1.0, QColor(16, 6, 2, 210))
            ),
            1.2,
        )
    )
    painter.drawPath(_rectangle(tiroir.adjusted(0.6, 0.6, -0.6, -0.6), 5))


def dessiner_bureau(
    largeur: int, hauteur: int, hauteur_facade: int, ratio: float
) -> QPixmap:
    """Bureau vu de dessus, façade comprise, sans parchemin ni objets."""

    image = QPixmap(math.ceil(largeur * ratio), math.ceil(hauteur * ratio))
    image.setDevicePixelRatio(ratio)
    image.fill(Qt.GlobalColor.transparent)

    painter = QPainter(image)
    painter.setRenderHints(LISSAGE)

    tout = QRectF(0, 0, largeur, hauteur)
    painter.setClipPath(_rectangle(tout, RAYON_COINS))
    _remplir(painter, _rectangle(tout, 0), _noyer(ratio))

    plateau = QRectF(0, 0, largeur, hauteur - hauteur_facade)
    lumiere = QRadialGradient(QPointF(largeur * 0.25, 0), math.hypot(largeur, hauteur))
    lumiere.setColorAt(0.0, QColor(255, 226, 180, 52))
    lumiere.setColorAt(0.5, QColor(0, 0, 0, 0))
    lumiere.setColorAt(1.0, QColor(16, 4, 2, 130))
    painter.fillRect(plateau, lumiere)

    # Sous-main
    cuir = plateau.adjusted(MARGE_CUIR, MARGE_CUIR, -MARGE_CUIR, -MARGE_CUIR + 2)
    dessiner_ombre(painter, cuir, rayon=7, diffusion=8, decalage=3, alpha=190)
    dessiner_cuir(painter, cuir, 7, ratio)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(
        QPen(
            degrade_vertical(cuir, (0.0, "#B08CC0"), (0.3, PRUNE), (1.0, "#1B0B22")),
            1.2,
        )
    )
    painter.drawPath(_rectangle(cuir, 7))
    _dessiner_dorures(painter, cuir)

    _dessiner_facade(
        painter,
        QRectF(0, plateau.bottom(), largeur, hauteur_facade),
        ratio,
    )

    # Arête du meuble
    painter.setPen(
        QPen(
            degrade_vertical(
                tout, (0.0, QColor(255, 220, 170, 120)), (1.0, QColor(16, 6, 2, 200))
            ),
            1.6,
        )
    )
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPath(_rectangle(tout.adjusted(0.8, 0.8, -0.8, -0.8), RAYON_COINS))
    painter.end()

    return image
