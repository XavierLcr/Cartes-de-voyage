################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.106 – Inde                                                               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
    QRadialGradient,
)

# Palette de couleurs (lumière venant de la gauche)
MARBRE_LUMIERE = QColor("#FFFBF1")
MARBRE = QColor("#F2EBDD")
MARBRE_OMBRE = QColor("#D5CCBD")
MARBRE_PROFOND = QColor("#B3A89C")
CONTOUR = QColor("#8E8176")
INCRUSTATION = QColor("#6F6258")
BAIE_HAUT = QColor("#5E5A68")
BAIE_BAS = QColor("#9A8F92")
OR = QColor("#C49A45")
GRES = QColor("#B9735A")
GRES_OMBRE = QColor("#94553F")
PIERRE = QColor("#E3D5BC")
PELOUSE = QColor("#8FA878")
PELOUSE_OMBRE = QColor("#748F65")
CYPRES = QColor("#3F6148")
CYPRES_LUMIERE = QColor("#5D8060")
EAU_HAUT = QColor("#9CC3CB")
EAU_BAS = QColor("#5E93A6")

# Repères verticaux (le dessin tient dans un carré de 100 x 100)
Y_SOCLE = 69.0  # sommet de la plateforme de marbre
Y_TERRASSE = 76.0  # sommet de la terrasse en grès
Y_JARDIN = 78.5  # début du jardin
Y_TOIT = 45.0  # toit du mausolée
Y_PISHTAQ = 37.0  # sommet du grand portail


# 1 -- Outils de dessin --------------------------------------------------------


def _degrade(x1, y1, x2, y2, *couleurs):
    """Dégradé linéaire avec des couleurs régulièrement réparties."""
    degrade = QLinearGradient(x1, y1, x2, y2)
    for i, couleur in enumerate(couleurs):
        degrade.setColorAt(i / (len(couleurs) - 1), couleur)
    return degrade


def _stylo(couleur, epaisseur):
    stylo = QPen(couleur, epaisseur)
    stylo.setCapStyle(Qt.PenCapStyle.RoundCap)
    stylo.setJoinStyle(Qt.PenJoinStyle.MiterJoin)
    return stylo


def _forme(painter, chemin, remplissage, contour=None, epaisseur=0.22):
    painter.setPen(_stylo(contour, epaisseur) if contour else Qt.PenStyle.NoPen)
    painter.setBrush(remplissage if remplissage else Qt.BrushStyle.NoBrush)
    painter.drawPath(chemin)


def _polygone(painter, points, remplissage, contour=None, epaisseur=0.22):
    chemin = QPainterPath()
    chemin.addPolygon(QPolygonF([QPointF(x, y) for x, y in points]))
    chemin.closeSubpath()
    _forme(painter, chemin, remplissage, contour, epaisseur)


def _rect(painter, x, y, l, h, remplissage, contour=None, epaisseur=0.22):
    chemin = QPainterPath()
    chemin.addRect(QRectF(x, y, l, h))
    _forme(painter, chemin, remplissage, contour, epaisseur)


def _disque(painter, x, y, rx, ry, couleur):
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(couleur)
    painter.drawEllipse(QPointF(x, y), rx, ry)


def _ligne(painter, x1, y1, x2, y2, couleur, epaisseur):
    painter.setPen(_stylo(couleur, epaisseur))
    painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))


def _arc_moghol(cx, base, largeur, hauteur):
    """Arc brisé à quatre centres, typique de l'architecture moghole."""
    g, d = cx - largeur / 2, cx + largeur / 2
    sommet = base - hauteur
    naissance = sommet + min(hauteur * 0.45, largeur * 0.62)
    fleche = naissance - sommet

    arc = QPainterPath(QPointF(g, base))
    arc.lineTo(g, naissance)
    arc.cubicTo(
        g,
        naissance - fleche * 0.62,
        cx - largeur * 0.22,
        sommet + fleche * 0.22,
        cx,
        sommet,
    )
    arc.cubicTo(
        cx + largeur * 0.22,
        sommet + fleche * 0.22,
        d,
        naissance - fleche * 0.62,
        d,
        naissance,
    )
    arc.lineTo(d, base)
    arc.closeSubpath()
    return arc


def _bulbe(cx, base, demi_base, demi_max, hauteur):
    """Profil d'un dôme en oignon terminé en pointe."""
    sommet = base - hauteur
    y_ventre = base - hauteur * 0.36

    dome = QPainterPath(QPointF(cx - demi_base, base))
    dome.cubicTo(
        cx - demi_max * 1.04,
        base - hauteur * 0.15,
        cx - demi_max * 1.01,
        y_ventre - hauteur * 0.10,
        cx - demi_max * 0.89,
        y_ventre - hauteur * 0.21,
    )
    dome.cubicTo(
        cx - demi_max * 0.66,
        sommet + hauteur * 0.22,
        cx - demi_max * 0.14,
        sommet + hauteur * 0.14,
        cx,
        sommet,
    )
    dome.cubicTo(
        cx + demi_max * 0.14,
        sommet + hauteur * 0.14,
        cx + demi_max * 0.66,
        sommet + hauteur * 0.22,
        cx + demi_max * 0.89,
        y_ventre - hauteur * 0.21,
    )
    dome.cubicTo(
        cx + demi_max * 1.01,
        y_ventre - hauteur * 0.10,
        cx + demi_max * 1.04,
        base - hauteur * 0.15,
        cx + demi_base,
        base,
    )
    dome.closeSubpath()
    return dome


# 2 -- Éléments d'architecture -------------------------------------------------


def _fleuron(painter, cx, base, hauteur):
    """Hampe dorée surmontant les dômes, avec ses boules et son croissant."""
    sommet = base - hauteur
    _ligne(painter, cx, base, cx, sommet, OR, hauteur * 0.07)
    _disque(painter, cx, base - hauteur * 0.20, hauteur * 0.15, hauteur * 0.11, OR)
    _disque(painter, cx, base - hauteur * 0.44, hauteur * 0.10, hauteur * 0.09, OR)
    _disque(painter, cx, base - hauteur * 0.63, hauteur * 0.06, hauteur * 0.06, OR)

    r = hauteur * 0.13
    painter.setPen(_stylo(OR, hauteur * 0.06))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawArc(QRectF(cx - r, sommet - r, 2 * r, 2 * r), 190 * 16, 160 * 16)


def _lotus(painter, cx, y, largeur):
    """Corolle renversée qui coiffe un dôme."""
    demi = largeur / 2
    h = largeur * 0.34
    corolle = QPainterPath(QPointF(cx - demi, y + h))
    pas = largeur / 5
    for i in range(5):
        x0 = cx - demi + i * pas
        corolle.quadTo(x0 + pas / 2, y + h * 1.55, x0 + pas, y + h)
    corolle.quadTo(cx + demi * 0.45, y, cx, y - h * 0.15)
    corolle.quadTo(cx - demi * 0.45, y, cx - demi, y + h)
    _forme(painter, corolle, MARBRE, CONTOUR, 0.16)


def _guldasta(painter, x, base, sommet):
    """Fin pinacle placé aux angles de la façade."""
    _rect(
        painter, x - 0.35, sommet + 1.3, 0.7, base - sommet - 1.3, MARBRE, CONTOUR, 0.12
    )
    _forme(
        painter, _bulbe(x, sommet + 1.5, 0.35, 0.72, 1.7), MARBRE_LUMIERE, CONTOUR, 0.12
    )
    _ligne(painter, x, sommet - 0.2, x, sommet - 1.1, OR, 0.22)


def _chhatri(painter, cx, base, largeur, h_colonnes, h_dome, fin):
    """Kiosque à colonnes coiffé d'un petit dôme."""
    demi = largeur / 2
    haut = base - h_colonnes

    # Plateforme
    _rect(
        painter,
        cx - demi - 0.3,
        base - 0.7,
        largeur + 0.6,
        0.9,
        MARBRE_OMBRE,
        CONTOUR,
        0.14,
    )

    # Corps et ouvertures entre les colonnes
    _rect(
        painter,
        cx - demi,
        haut,
        largeur,
        h_colonnes - 0.7,
        _degrade(cx - demi, 0, cx + demi, 0, MARBRE_LUMIERE, MARBRE, MARBRE_OMBRE),
        CONTOUR,
        0.14,
    )
    for decalage, l in ((-0.33, 0.20), (0.0, 0.34), (0.33, 0.20)):
        _forme(
            painter,
            _arc_moghol(
                cx + decalage * largeur, base - 0.7, l * largeur, h_colonnes - 1.3
            ),
            _degrade(0, haut, 0, base, BAIE_HAUT, BAIE_BAS),
        )

    # Auvent débordant (chhajja)
    _polygone(
        painter,
        [
            (cx - demi - 0.9, haut + 0.5),
            (cx - demi + 0.1, haut - 0.6),
            (cx + demi - 0.1, haut - 0.6),
            (cx + demi + 0.9, haut + 0.5),
        ],
        MARBRE_LUMIERE,
        CONTOUR,
        0.16,
    )

    # Col et dôme
    _rect(
        painter,
        cx - demi * 0.72,
        haut - 1.4,
        largeur * 0.72,
        0.9,
        MARBRE_OMBRE,
        CONTOUR,
        0.12,
    )
    base_dome = haut - 1.3
    _forme(
        painter,
        _bulbe(cx, base_dome, demi * 0.72, demi * 0.95, h_dome),
        _degrade(cx - demi, 0, cx + demi, 0, MARBRE_LUMIERE, MARBRE, MARBRE_PROFOND),
        CONTOUR,
        0.18,
    )

    sommet = base_dome - h_dome
    if fin:
        _lotus(painter, cx, sommet + 0.1, largeur * 0.34)
    _fleuron(painter, cx, sommet + 0.3, h_dome * 0.55)


def _minaret(painter, cx, sens, fin):
    """Minaret à trois étages, très légèrement incliné vers l'extérieur."""

    def axe(y):
        return cx + sens * (Y_SOCLE - y) * 0.012

    def demi(y):
        return 2.3 - (Y_SOCLE - y) * 0.017

    # Base octogonale
    _polygone(
        painter,
        [
            (cx - 3.4, Y_SOCLE),
            (cx - 3.0, Y_SOCLE - 2.2),
            (cx + 3.0, Y_SOCLE - 2.2),
            (cx + 3.4, Y_SOCLE),
        ],
        MARBRE_OMBRE,
        CONTOUR,
        0.18,
    )

    niveaux = (Y_SOCLE - 2.2, 57.5, 46.5, 36.0)
    for bas, haut in zip(niveaux, niveaux[1:]):
        _polygone(
            painter,
            [
                (axe(bas) - demi(bas), bas),
                (axe(haut) - demi(haut), haut),
                (axe(haut) + demi(haut), haut),
                (axe(bas) + demi(bas), bas),
            ],
            _degrade(
                cx - 2.4, 0, cx + 2.4, 0, MARBRE, MARBRE_LUMIERE, MARBRE, MARBRE_PROFOND
            ),
            CONTOUR,
            0.18,
        )

        # Petite porte de chaque étage
        milieu = (bas + haut) / 2
        _forme(
            painter,
            _arc_moghol(axe(milieu), milieu + 1.7, 1.1, 2.6),
            BAIE_HAUT,
            CONTOUR,
            0.12,
        )

        # Joints horizontaux du marbre
        if fin:
            y = bas - 1.5
            while y > haut + 1.5:
                _ligne(
                    painter,
                    axe(y) - demi(y) + 0.2,
                    y,
                    axe(y) + demi(y) - 0.2,
                    y,
                    QColor(142, 129, 118, 70),
                    0.12,
                )
                y -= 1.5

    # Balcons sur consoles
    for y in niveaux[1:]:
        x, d = axe(y), demi(y)
        _polygone(
            painter,
            [(x - d, y + 1.6), (x - d - 1.2, y), (x + d + 1.2, y), (x + d, y + 1.6)],
            MARBRE_PROFOND,
            CONTOUR,
            0.14,
        )
        _rect(
            painter,
            x - d - 1.4,
            y - 0.5,
            2 * d + 2.8,
            0.7,
            MARBRE_LUMIERE,
            CONTOUR,
            0.16,
        )
        if fin:
            for i in range(7):
                xi = x - d - 1.1 + i * (2 * d + 2.2) / 6
                _ligne(painter, xi, y - 0.5, xi, y - 1.6, CONTOUR, 0.16)
        _ligne(painter, x - d - 1.2, y - 1.7, x + d + 1.2, y - 1.7, CONTOUR, 0.28)

    _chhatri(painter, axe(36.0), 35.5, 3.9, 3.6, 3.4, fin)


def _niche(painter, cx, base, largeur, hauteur, ombre, fin):
    """Niche en arc brisé dans son cadre rectangulaire."""
    cadre_l = largeur + 1.3
    cadre_h = hauteur + 1.3
    _rect(
        painter,
        cx - cadre_l / 2,
        base - cadre_h,
        cadre_l,
        cadre_h,
        None,
        INCRUSTATION if fin else MARBRE_PROFOND,
        0.22,
    )

    _forme(
        painter,
        _arc_moghol(cx, base, largeur, hauteur),
        MARBRE_PROFOND if ombre else MARBRE_OMBRE,
        CONTOUR,
        0.2,
    )
    _forme(
        painter,
        _arc_moghol(cx, base, largeur * 0.74, hauteur * 0.86),
        _degrade(0, base - hauteur, 0, base, BAIE_HAUT, BAIE_BAS),
    )

    # Porte-fenêtre en marbre au fond de la niche
    _forme(
        painter,
        _arc_moghol(cx, base, largeur * 0.40, hauteur * 0.48),
        MARBRE_OMBRE,
        CONTOUR,
        0.14,
    )
    if fin:
        _ligne(painter, cx, base - 0.2, cx, base - hauteur * 0.38, INCRUSTATION, 0.14)
        _ligne(
            painter,
            cx - largeur * 0.18,
            base - hauteur * 0.2,
            cx + largeur * 0.18,
            base - hauteur * 0.2,
            INCRUSTATION,
            0.14,
        )


def _dome_central(painter, fin):

    # Tambour cylindrique
    volume = _degrade(40, 0, 60, 0, MARBRE, MARBRE_LUMIERE, MARBRE, MARBRE_PROFOND)
    _rect(painter, 41.0, 30.0, 18.0, 10.0, volume, CONTOUR, 0.2)
    for y in (31.0, 35.0):
        _rect(painter, 40.5, y, 19.0, 0.8, MARBRE_OMBRE, CONTOUR, 0.14)

    # Grand bulbe
    dome = _bulbe(50, 31.2, 9.0, 12.2, 20.5)
    _forme(
        painter,
        dome,
        _degrade(37, 16, 63, 27, MARBRE, MARBRE_LUMIERE, MARBRE, MARBRE_PROFOND),
        CONTOUR,
        0.26,
    )
    _rect(painter, 40.6, 30.4, 18.8, 1.1, MARBRE_OMBRE, CONTOUR, 0.16)

    # Couronnement : lotus renversé puis hampe dorée
    _lotus(painter, 50, 11.0, 5.6)
    _fleuron(painter, 50, 11.0, 8.0)


def _mausolee(painter, fin):

    # Masse principale et pans coupés
    _rect(
        painter,
        27.0,
        Y_TOIT,
        46.0,
        Y_SOCLE - Y_TOIT,
        _degrade(27, 0, 73, 0, MARBRE_LUMIERE, MARBRE),
        CONTOUR,
    )
    _polygone(
        painter,
        [(21.5, Y_TOIT + 0.8), (27, Y_TOIT), (27, Y_SOCLE), (21.5, Y_SOCLE)],
        MARBRE,
        CONTOUR,
    )
    _polygone(
        painter,
        [(73, Y_TOIT), (78.5, Y_TOIT + 0.8), (78.5, Y_SOCLE), (73, Y_SOCLE)],
        MARBRE_OMBRE,
        CONTOUR,
    )

    # Niches superposées
    for base in (57.0, 68.4):
        for cx in (32.75, 67.25):
            _niche(painter, cx, base, 7.2, 9.0, False, fin)
        _niche(painter, 24.25, base, 3.4, 8.6, False, fin)
        _niche(painter, 75.75, base, 3.4, 8.6, True, fin)

    # Frise et merlons du toit
    _rect(painter, 21.5, Y_TOIT - 0.2, 57.0, 1.3, MARBRE_OMBRE, CONTOUR, 0.16)
    if fin:
        x = 22.2
        while x < 78.0:
            _polygone(
                painter,
                [(x, Y_TOIT - 0.2), (x + 0.45, Y_TOIT - 1.1), (x + 0.9, Y_TOIT - 0.2)],
                MARBRE_LUMIERE,
                CONTOUR,
                0.1,
            )
            x += 1.15

    for x in (21.8, 27.0, 73.0, 78.2):
        _guldasta(painter, x, Y_TOIT, 40.0)


def _calligraphie(painter):
    """Petits traits de hauteurs variées évoquant les versets incrustés."""
    longueurs = (0.95, 0.55, 0.80, 0.35, 0.90, 0.45, 0.70)

    # Montants gauche et droit
    y, i = Y_PISHTAQ + 2.4, 0
    while y < Y_SOCLE - 0.8:
        for x in (40.0, 60.0):
            l = longueurs[(i + int(x)) % len(longueurs)]
            _ligne(painter, x - l / 2, y, x + l / 2, y - 0.18, INCRUSTATION, 0.2)
        y += 0.55
        i += 1

    # Linteau
    x, i = 40.3, 0
    while x < 59.8:
        l = longueurs[i % len(longueurs)]
        _ligne(
            painter,
            x,
            Y_PISHTAQ + 1.7 + l / 2,
            x + 0.18,
            Y_PISHTAQ + 1.7 - l / 2,
            INCRUSTATION,
            0.2,
        )
        x += 0.55
        i += 1


def _pishtaq(painter, fin):
    """Grand portail central et son iwan."""
    _rect(
        painter,
        38.5,
        Y_PISHTAQ,
        23.0,
        Y_SOCLE - Y_PISHTAQ,
        _degrade(38.5, 0, 61.5, 0, MARBRE_LUMIERE, MARBRE),
        CONTOUR,
        0.28,
    )

    # Bandeau calligraphié autour du portail
    _rect(painter, 39.2, Y_PISHTAQ + 0.9, 21.6, 31.1, None, CONTOUR, 0.14)
    _rect(painter, 40.8, Y_PISHTAQ + 2.5, 18.4, 29.5, None, CONTOUR, 0.14)
    if fin:
        _calligraphie(painter)

        # Rinceaux de pierres incrustées dans les écoinçons
        for s in (-1, 1):
            tige = QPainterPath(QPointF(50 + s * 8.6, 50.5))
            tige.cubicTo(50 + s * 8.8, 44.0, 50 + s * 5.0, 41.0, 50 + s * 1.4, 40.5)
            painter.setPen(_stylo(PELOUSE_OMBRE, 0.2))
            painter.setBrush(Qt.BrushStyle.NoBrush)  # sinon la tige se remplit
            painter.drawPath(tige)
            for i, t in enumerate((0.10, 0.27, 0.44, 0.61, 0.78)):
                p = tige.pointAtPercent(t)
                cote = 1 if i % 2 else -1
                _disque(
                    painter,
                    p.x() + cote * 0.45,
                    p.y() + cote * s * 0.25,
                    0.28,
                    0.28,
                    GRES,
                )
                _disque(
                    painter,
                    p.x() - cote * 0.35,
                    p.y() - cote * s * 0.2,
                    0.22,
                    0.22,
                    PELOUSE_OMBRE,
                )

    # Iwan : voûte en retrait
    _forme(painter, _arc_moghol(50, Y_SOCLE, 16.4, 27.6), MARBRE_OMBRE, CONTOUR, 0.3)
    _forme(
        painter,
        _arc_moghol(50, Y_SOCLE, 14.6, 26.0),
        _degrade(43, 43, 57, 69, BAIE_HAUT, BAIE_BAS, MARBRE_PROFOND),
        CONTOUR,
        0.18,
    )

    # Nervures de la demi-coupole
    if fin:
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(_stylo(QColor(255, 251, 241, 85), 0.18))
        for x in (44.0, 47.0, 53.0, 56.0):
            nervure = QPainterPath(QPointF(x, 55.0))
            nervure.quadTo(x, 48.0, 50, 44.0)
            painter.drawPath(nervure)

    # Mur du fond : fenêtre ajourée et porte
    _rect(painter, 44.2, 52.8, 11.6, 16.2, MARBRE, CONTOUR, 0.18)
    fenetre = _arc_moghol(50, 60.0, 6.2, 6.4)
    _forme(painter, fenetre, BAIE_HAUT, CONTOUR, 0.2)
    if fin:
        painter.save()
        painter.setClipPath(fenetre, Qt.ClipOperation.IntersectClip)
        k = 46.0
        while k < 56.0:
            _ligne(painter, k, 53, k + 4, 60, MARBRE_OMBRE, 0.13)
            _ligne(painter, k + 4, 53, k, 60, MARBRE_OMBRE, 0.13)
            k += 1.1
        painter.restore()
    _forme(painter, _arc_moghol(50, Y_SOCLE, 6.8, 8.4), MARBRE_OMBRE, CONTOUR, 0.2)
    _forme(
        painter,
        _arc_moghol(50, Y_SOCLE, 4.6, 7.0),
        _degrade(0, 62, 0, 69, QColor("#3F3A45"), BAIE_HAUT),
    )

    for x in (38.5, 61.5):
        _guldasta(painter, x, Y_SOCLE, 32.5)


def _socle(painter, fin):

    # Plateforme de marbre et ses arcatures aveugles
    _rect(
        painter,
        2.0,
        Y_SOCLE,
        96.0,
        Y_TERRASSE - Y_SOCLE,
        _degrade(0, Y_SOCLE, 0, Y_TERRASSE, MARBRE, MARBRE_OMBRE),
        CONTOUR,
    )
    for i in range(23):
        cx = 5.4 + i * 4.06
        _forme(
            painter,
            _arc_moghol(cx, Y_TERRASSE - 0.5, 2.7, 4.8),
            MARBRE_OMBRE,
            CONTOUR if fin else None,
            0.14,
        )
    _rect(painter, 1.4, Y_SOCLE - 0.3, 97.2, 1.2, MARBRE_LUMIERE, CONTOUR, 0.18)

    # Terrasse en grès rouge
    _rect(
        painter,
        0.8,
        Y_TERRASSE,
        98.4,
        Y_JARDIN - Y_TERRASSE,
        _degrade(0, Y_TERRASSE, 0, Y_JARDIN, GRES, GRES_OMBRE),
    )
    _ligne(painter, 0.8, Y_TERRASSE + 0.2, 99.2, Y_TERRASSE + 0.2, PIERRE, 0.4)


def _monument(painter, fin):
    """Monument complet, dessiné de l'arrière vers l'avant."""
    for cx in (32.0, 68.0):
        _chhatri(painter, cx, Y_TOIT, 9.0, 6.2, 6.6, fin)
    _dome_central(painter, fin)
    _mausolee(painter, fin)
    _pishtaq(painter, fin)
    _socle(painter, fin)
    _minaret(painter, 7.0, -1, fin)
    _minaret(painter, 93.0, 1, fin)


# 3 -- Jardin et bassin --------------------------------------------------------


def _cypres(painter, x, base, hauteur, largeur):
    _disque(
        painter,
        x + largeur * 0.3,
        base,
        largeur * 0.75,
        largeur * 0.2,
        QColor(40, 60, 40, 70),
    )
    _rect(painter, x - 0.2, base - 0.9, 0.4, 0.9, GRES_OMBRE)

    arbre = QPainterPath(QPointF(x, base - hauteur))
    arbre.cubicTo(
        x + largeur * 0.65,
        base - hauteur * 0.55,
        x + largeur * 0.70,
        base - 0.6,
        x,
        base - 0.6,
    )
    arbre.cubicTo(
        x - largeur * 0.70,
        base - 0.6,
        x - largeur * 0.65,
        base - hauteur * 0.55,
        x,
        base - hauteur,
    )
    _forme(
        painter,
        arbre,
        _degrade(x - largeur / 2, 0, x + largeur / 2, 0, CYPRES_LUMIERE, CYPRES),
    )


def _jardin(painter, fin):

    # Pelouses
    _polygone(
        painter,
        [(2, Y_JARDIN), (98, Y_JARDIN), (100, 99.5), (0, 99.5)],
        _degrade(0, Y_JARDIN, 0, 99.5, PELOUSE_OMBRE, PELOUSE),
    )

    # Margelle puis eau, en perspective
    _polygone(
        painter,
        [(40.5, Y_JARDIN), (59.5, Y_JARDIN), (80, 99.8), (20, 99.8)],
        PIERRE,
        CONTOUR,
        0.18,
    )
    points = [(42.2, 79.0), (57.8, 79.0), (76.8, 98.8), (23.2, 98.8)]
    bassin = QPainterPath()
    bassin.addPolygon(QPolygonF([QPointF(x, y) for x, y in points]))
    bassin.closeSubpath()
    _forme(painter, bassin, _degrade(0, 79, 0, 99, EAU_HAUT, EAU_BAS))

    # Reflet : le monument retourné et comprimé, puis voilé par l'eau
    k = 0.27
    painter.save()
    painter.setClipPath(bassin, Qt.ClipOperation.IntersectClip)
    painter.translate(0, 79.0 + Y_JARDIN * k)
    painter.scale(1, -k)
    _monument(painter, False)
    painter.restore()

    voile_haut = QColor(EAU_HAUT)
    voile_haut.setAlpha(105)
    voile_bas = QColor(EAU_BAS)
    voile_bas.setAlpha(170)
    _forme(painter, bassin, _degrade(0, 79, 0, 99, voile_haut, voile_bas))

    # Rides à la surface
    for x, y, l in (
        (45, 81.5, 6),
        (52, 84, 5),
        (37, 87.5, 9),
        (56, 89.5, 11),
        (32, 93, 8),
        (47, 95, 7),
        (63, 96.5, 9),
        (28, 97.5, 6),
    ):
        _ligne(painter, x, y, x + l, y, QColor(255, 251, 241, 130), 0.3)

    # Allées de cyprès, du fond vers le premier plan
    for t in (0.06, 0.29, 0.58, 0.93):
        base = Y_JARDIN + 0.8 + 19.5 * t
        recul = 19.5 - 20.0 * t + 40.5 - 19.5
        for s in (-1, 1):
            x = 50 + s * (50 - recul + 1.8 + 3.2 * t)
            _cypres(painter, x, base, 4.0 + 8.0 * t, 1.8 + 2.6 * t)

    # Massifs bas aux extrémités du jardin
    if fin:
        for x, y, r in ((6, 84, 2.6), (13, 82, 2.0), (87, 82, 2.0), (94, 84, 2.6)):
            _disque(painter, x, y, r, r * 0.65, CYPRES)
            _disque(
                painter, x - r * 0.25, y - r * 0.18, r * 0.6, r * 0.38, CYPRES_LUMIERE
            )


# 4 -- Ciel --------------------------------------------------------------------


def _ciel(painter: QPainter, fin: bool):
    """Ciel clair et lumineux avec dégradé, soleil et nuages."""
    # Dégradé du ciel (bleu clair en haut, crème lumineux à l'horizon)
    ciel = QLinearGradient(0, 0, 0, 70)
    ciel.setColorAt(0.0, QColor("#6E9ED8"))
    ciel.setColorAt(0.3, QColor("#8AB8E8"))
    ciel.setColorAt(0.55, QColor("#A8D0F0"))
    ciel.setColorAt(0.75, QColor("#C8E4F8"))
    ciel.setColorAt(0.9, QColor("#F0E8D0"))
    ciel.setColorAt(1.0, QColor("#F8F0E0"))
    painter.fillRect(QRectF(0, 0, 100, 70), ciel)

    # Soleil levant à l'horizon (lumineux et chaud)
    painter.save()
    painter.translate(30, 55)
    painter.scale(4.5, 4.5)
    halo = QRadialGradient(QPointF(0, 0), 10)
    halo.setColorAt(0, QColor(255, 252, 240, 220))
    halo.setColorAt(0.4, QColor(255, 240, 200, 120))
    halo.setColorAt(1, QColor(255, 240, 200, 0))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(halo)
    painter.drawEllipse(QPointF(0, 0), 10, 10)
    painter.restore()
    _disque(painter, 30, 55, 6, 6, QColor("#FFF8E0"))
    _disque(painter, 30, 55, 4.5, 4.5, QColor("#FFFFFF"))
    _disque(painter, 30, 55, 3, 3, QColor("#FFFFFF"))

    # Nuages doux et étirés (blancs lumineux)
    for x, y, l, e, c in (
        (-5, 15, 35, 1.5, "#FFFFFF"),
        (50, 10, 40, 1.8, "#F8FCFF"),
        (15, 25, 30, 1.2, "#F0F8FF"),
        (60, 20, 35, 1.5, "#F8FCFF"),
        (30, 35, 25, 1.0, "#FFFFFF"),
        (70, 30, 30, 1.3, "#F0F8FF"),
    ):
        forme = QPainterPath(QPointF(x, y))
        forme.cubicTo(
            x + l * 0.2, y - e * 1.5,
            x + l * 0.5, y - e * 1.3,
            x + l * 0.7, y - e * 0.6,
        )
        forme.cubicTo(
            x + l * 0.85, y - e * 1.0,
            x + l, y - e * 0.3,
            x + l, y,
        )
        forme.cubicTo(
            x + l * 0.7, y + e * 0.3,
            x + l * 0.3, y + e * 0.4,
            x, y,
        )
        forme.closeSubpath()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(c))
        painter.drawPath(forme)
        # Ombre douce du nuage
        ombre = forme.translated(0.3, 0.5)
        painter.setBrush(QColor(200, 216, 232, 60))
        painter.drawPath(forme.subtracted(ombre))

    # Oiseaux lointains
    for x, y, e in ((20, 18, 0.4), (35, 14, 0.35), (82, 22, 0.3)):
        _ligne(painter, x - 1.5 * e, y, x, y - 1.0 * e, QColor("#FFFFFF"), 0.25 * e)
        _ligne(painter, x, y - 1.0 * e, x + 1.5 * e, y, QColor("#FFFFFF"), 0.25 * e)


# 5 -- Fonction de création du dessin ------------------------------------------


def draw_india_icon(painter: QPainter, centre: QPointF, taille: float):

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    # Mise à l'échelle du dessin
    facteur = taille / 100
    painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
    painter.scale(facteur, facteur)

    # Niveau de détail selon la taille réellement affichée (zoom compris) :
    # en petit, les motifs les plus fins ne feraient que brouiller l'icône.
    transformation = painter.worldTransform()
    pixels = 100 * math.hypot(transformation.m11(), transformation.m12())
    fin = pixels >= 220

    _ciel(painter, fin)
    _monument(painter, fin)
    _jardin(painter, fin)

    painter.restore()
