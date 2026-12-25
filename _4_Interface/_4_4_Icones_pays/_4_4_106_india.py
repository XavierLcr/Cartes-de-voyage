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


# 3 -- Placement de la scène --------------------------------------------------

ECHELLE = 0.76  # taille du monument dans la scène
HORIZON = 67.0  # ligne où commence le jardin
SOLEIL = QPointF(10, 41)


def _placer_monument(painter):
    painter.translate(50, HORIZON)
    painter.scale(ECHELLE, ECHELLE)
    painter.translate(-50, -Y_JARDIN)


def _courbe(depart, *segments):
    chemin = QPainterPath(QPointF(*depart))
    for s in segments:
        chemin.cubicTo(*s)
    return chemin


def _arc(x1, y1, cx, cy, x2, y2):
    chemin = QPainterPath(QPointF(x1, y1))
    chemin.quadTo(QPointF(cx, cy), QPointF(x2, y2))
    return chemin


def _trait(painter, chemin, couleur, epaisseur):
    painter.strokePath(chemin, _stylo(QColor(couleur), epaisseur))


def _alpha(couleur, a):
    c = QColor(couleur)
    c.setAlpha(a)
    return c


def _halo(painter, x, y, rx, ry, couleur):
    """Tache de lumière ou de brume aux bords fondus."""
    painter.save()
    painter.translate(x, y)
    painter.scale(rx / 10, ry / 10)
    degrade = QRadialGradient(QPointF(0, 0), 10)
    degrade.setColorAt(0, couleur)
    degrade.setColorAt(1, _alpha(couleur, 0))
    _disque(painter, 0, 0, 10, 10, degrade)
    painter.restore()


# 4 -- Ciel et lointains -------------------------------------------------------


def _nuage(painter, x, y, e, graine):
    alea = random.Random(graine)
    chemin = QPainterPath()
    chemin.setFillRule(Qt.FillRule.WindingFill)
    for i in range(11):
        dx = (i - 5) * 2.1 * e
        r = (3.3 - abs(i - 5) * 0.42) * e * alea.uniform(0.8, 1.25)
        chemin.addEllipse(QPointF(x + dx, y - r * 0.55), r, r)
    base = QPainterPath()
    base.addRect(QRectF(x - 20 * e, y - 12 * e, 40 * e, 12 * e))
    chemin = chemin.simplified().intersected(base)
    painter.fillPath(
        chemin,
        _degrade(
            0, y - 6 * e, 0, y, QColor("#FFF1E6"), QColor("#F6B9B0"), QColor("#A989B6")
        ),
    )
    lumiere = chemin.subtracted(chemin.translated(0.7 * e, 0.7 * e))
    painter.fillPath(lumiere, _alpha("#FFE3A6", 220))


def _ciel(painter):
    painter.fillRect(
        QRectF(0, 0, 100, HORIZON),
        _degrade(
            0,
            0,
            0,
            HORIZON,
            QColor("#35528F"),
            QColor("#6F78B0"),
            QColor("#C793B4"),
            QColor("#F6B197"),
            QColor("#FFE0A3"),
        ),
    )
    sx, sy = SOLEIL.x(), SOLEIL.y()
    _halo(painter, sx, sy, 58, 46, _alpha("#FFD27A", 180))
    for i in range(18):  # rayons
        a = math.radians(i * 20 + 4)
        l = 66 if i % 2 else 46
        _polygone(
            painter,
            [
                (sx, sy),
                (sx + l * math.cos(a - 0.045), sy + l * math.sin(a - 0.045)),
                (sx + l * math.cos(a + 0.045), sy + l * math.sin(a + 0.045)),
            ],
            _alpha("#FFF0C4", 22),
        )
    _halo(painter, sx, sy, 15, 15, _alpha("#FFF3BF", 240))
    _disque(painter, sx, sy, 5.6, 5.6, QColor("#FFF8DA"))

    for x, y, e, graine in (
        (33, 17, 0.6, 4),
        (94, 40, 0.85, 9),
        (70, 13, 0.45, 2),
        (5, 29, 0.55, 6),
        (27, 46, 0.7, 12),
        (80, 52, 0.6, 3),
    ):
        _nuage(painter, x, y, e, graine)
    for x, y, l in ((17, 34, 26), (68, 30, 24), (62, 44, 34), (0, 52, 30)):
        _trait(
            painter,
            _arc(x, y, x + l / 2, y - 1.2, x + l, y),
            _alpha("#FFF0D2", 130),
            0.6,
        )

    for x, y, e in (
        (31, 25, 1.0),
        (36, 28, 0.7),
        (27, 30, 0.55),
        (68, 22, 0.8),
        (72, 25, 0.55),
        (35, 21, 0.45),
    ):
        _trait(
            painter,
            _arc(x - 2.6 * e, y, x - 1.2 * e, y - 1.8 * e, x, y),
            "#3A3458",
            0.45 * e,
        )
        _trait(
            painter,
            _arc(x, y, x + 1.2 * e, y - 1.8 * e, x + 2.6 * e, y),
            "#3A3458",
            0.45 * e,
        )


def _feuillage(painter, x, y, rx, ry, nombre, alea, teintes):
    """Masse de petites touffes, plus claires en haut à gauche."""
    points = []
    while len(points) < nombre:
        u, v = alea.uniform(-1, 1), alea.uniform(-1, 1)
        if u * u + v * v <= 1:
            points.append((u, v))
    for u, v in sorted(points, key=lambda p: p[1]):
        r = alea.uniform(0.55, 1.05) * min(rx, ry) * 0.3
        sombre, clair = alea.choice(teintes)
        px, py = x + u * rx, y + v * ry
        _disque(painter, px, py, r, r * 0.85, QColor(sombre))
        _disque(painter, px - r * 0.25, py - r * 0.3, r * 0.6, r * 0.5, QColor(clair))


def _pavillon_gres(painter, cx, fin):
    """Mosquée (à gauche) et son double, le jawab (à droite)."""
    base = HORIZON - 1
    for dx, l, h in ((-5.8, 2.9, 5.0), (5.8, 2.9, 5.0), (0, 4.4, 7.8)):
        y = base - 11.5 - (1.6 if dx == 0 else 0)
        _rect(painter, cx + dx - l * 0.75, y - 1.2, l * 1.5, 2.6, QColor("#C9876C"))
        _forme(
            painter,
            _bulbe(cx + dx, y - 1.0, l * 0.75, l, h),
            _degrade(
                cx + dx - l, 0, cx + dx + l, 0, MARBRE_LUMIERE, MARBRE, MARBRE_PROFOND
            ),
            CONTOUR,
            0.15,
        )
        _fleuron(painter, cx + dx, y - 0.8 - h, h * 0.4)

    mur = _degrade(0, base - 11, 0, base, QColor("#C97F63"), GRES_OMBRE)
    _rect(painter, cx - 10, base - 10.5, 20, 11.5, mur, GRES_OMBRE, 0.2)
    _rect(painter, cx - 4.8, base - 13.2, 9.6, 14.2, mur, PIERRE, 0.3)
    _forme(
        painter,
        _arc_moghol(cx, base + 1, 7, 11.8),
        _degrade(0, base - 11, 0, base, QColor("#4B2F3A"), GRES_OMBRE),
        PIERRE,
        0.4,
    )
    for dx in (-7.4, 7.4):
        for y in (base - 4.8, base + 0.6):
            _forme(
                painter,
                _arc_moghol(cx + dx, y, 3.2, 4.4),
                QColor("#6E3F42"),
                PIERRE,
                0.25,
            )
    for x in (-10, -4.8, 4.8, 10):
        _guldasta(painter, cx + x, base - 10, base - 14.6)


def _lointains(painter, densite, fin):
    alea = random.Random(17)
    brume = (("#7C7F93", "#9A97A6"), ("#6F7A88", "#8E93A0"))
    for x in range(0, 101, 5):
        _feuillage(
            painter,
            x,
            HORIZON - 4 + alea.uniform(-1.5, 1),
            4.5,
            4,
            int(30 * densite) + 8,
            alea,
            brume,
        )

    _pavillon_gres(painter, 9, fin)
    _pavillon_gres(painter, 91, fin)

    verts = (("#2C4F3C", "#5F7F47"), ("#35583A", "#81924A"), ("#213F38", "#46694A"))
    for x, y, rx, ry in (
        (0, 63, 5, 6),
        (17, 63.5, 4.5, 4.5),
        (22, 65, 3.5, 3),
        (100, 63, 5, 6),
        (83, 63.5, 4.5, 4.5),
        (78, 65, 3.5, 3),
    ):
        _feuillage(painter, x, y, rx, ry, int(75 * densite) + 14, alea, verts)

    _halo(painter, 50, HORIZON - 5, 62, 6, _alpha("#FFE9DC", 150))


# 5 -- Jardin et bassin --------------------------------------------------------


def _bord_bassin(y):
    """Abscisse du bord gauche de l'eau à la hauteur y."""
    return 43.0 - 24.0 * (y - HORIZON) / (101 - HORIZON)


def _cypres(painter, x, base, hauteur, largeur):
    _disque(
        painter,
        x + largeur * 0.4,
        base,
        largeur * 0.9,
        largeur * 0.22,
        QColor(30, 50, 35, 80),
    )
    _rect(painter, x - 0.2, base - 0.9, 0.4, 0.9, GRES_OMBRE)
    arbre = _courbe(
        (x, base - hauteur),
        (
            x + largeur * 0.65,
            base - hauteur * 0.55,
            x + largeur * 0.70,
            base - 0.6,
            x,
            base - 0.6,
        ),
        (
            x - largeur * 0.70,
            base - 0.6,
            x - largeur * 0.65,
            base - hauteur * 0.55,
            x,
            base - hauteur,
        ),
    )
    _forme(
        painter,
        arbre,
        _degrade(
            x - largeur / 2,
            0,
            x + largeur / 2,
            0,
            QColor("#7C9455"),
            CYPRES,
            QColor("#22402F"),
        ),
    )
    alea = random.Random(int(x * 10))
    for _ in range(int(largeur * 7)):
        t = alea.uniform(0.12, 0.92)
        demi = largeur * 0.4 * math.sin(math.pi * min(0.95, t * 0.8 + 0.15))
        px = x + alea.uniform(-demi, demi)
        py = base - hauteur * (1 - t)
        _ligne(
            painter,
            px,
            py,
            px - 0.25,
            py + 0.8,
            _alpha("#A9B86A" if px < x else "#16302A", 150),
            0.25,
        )


def _jardin(painter, densite, fin):
    painter.fillRect(
        QRectF(0, HORIZON, 100, 101 - HORIZON),
        _degrade(
            0, HORIZON, 0, 101, QColor("#8F9E66"), QColor("#5E8A4C"), QColor("#2F6141")
        ),
    )

    # Brins d'herbe
    alea = random.Random(3)
    for _ in range(int(500 * densite) + 60):
        y = HORIZON + alea.random() * 34
        x = alea.uniform(0, 100)
        h = 0.3 + (y - HORIZON) * 0.035
        _ligne(
            painter,
            x,
            y,
            x + alea.uniform(-0.3, 0.3),
            y - h,
            _alpha(alea.choice(("#B9C873", "#295236", "#7FA557")), 140),
            0.2,
        )

    # Allées en grès, margelle en marbre
    haut, bas = HORIZON, 101.0
    g0, g1 = _bord_bassin(haut), _bord_bassin(bas)
    _polygone(
        painter,
        [(g0 - 4, haut), (104 - g0, haut), (108 - g1, bas), (g1 - 8, bas)],
        _degrade(0, haut, 0, bas, QColor("#D29A7C"), GRES),
        GRES_OMBRE,
    )
    _polygone(
        painter,
        [(g0 - 1.2, haut), (101.2 - g0, haut), (102.5 - g1, bas), (g1 - 2.5, bas)],
        PIERRE,
        CONTOUR,
    )
    if fin:  # dallage des allées
        y = haut + 1.5
        while y < bas:
            for s in (-1, 1):
                x1 = 50 + s * (50 - _bord_bassin(y) + 1.6)
                x2 = x1 + s * (1.8 + 0.09 * (y - haut))
                _ligne(painter, x1, y, x2, y, _alpha(GRES_OMBRE, 170), 0.2)
            y += 1.3 + (y - haut) * 0.09

    points = [(g0, haut + 0.4), (100 - g0, haut + 0.4), (100 - g1, bas), (g1, bas)]
    bassin = QPainterPath()
    bassin.addPolygon(QPolygonF([QPointF(x, y) for x, y in points]))
    bassin.closeSubpath()
    _forme(
        painter,
        bassin,
        _degrade(
            0, haut, 0, bas, QColor("#FFD9AC"), QColor("#B795B5"), QColor("#3D5C93")
        ),
    )

    # Reflet : le monument retourné, puis voilé par l'eau
    k = 0.52
    painter.save()
    painter.setClipPath(bassin, Qt.ClipOperation.IntersectClip)
    painter.translate(0, HORIZON + 0.4 + HORIZON * k)
    painter.scale(1, -k)
    _placer_monument(painter)
    _monument(painter, False)
    painter.restore()
    _forme(
        painter,
        bassin,
        _degrade(
            0,
            haut,
            0,
            bas,
            _alpha("#E9B9A8", 70),
            _alpha("#6C79AA", 120),
            _alpha("#1F4470", 165),
        ),
    )

    # Rides, puis éclats de lumière
    painter.save()
    painter.setClipPath(bassin, Qt.ClipOperation.IntersectClip)
    alea = random.Random(5)
    for _ in range(int(130 * densite) + 20):
        y = haut + 2 + alea.random() * 32
        x = alea.uniform(18, 82)
        l = alea.uniform(1, 2 + (y - haut) * 0.2)
        couleur = alea.choice(("#FFF3DA", "#FFF3DA", "#173657"))
        _ligne(painter, x, y, x + l, y, _alpha(couleur, 115), 0.15 + (y - haut) * 0.007)
    painter.restore()

    # Jets d'eau dans l'axe du bassin
    for y in (72.5, 77.5, 84.0, 92.5):
        h = 0.9 + (y - haut) * 0.085
        _disque(painter, 50, y, h * 0.55, h * 0.12, _alpha("#FFFFFF", 110))
        for dx in (-0.45, 0, 0.45):
            _trait(
                painter,
                _arc(50, y, 50 + dx * h * 0.6, y - h * 1.5, 50 + dx * h, y - h * 0.4),
                _alpha("#FFFDF4", 215),
                0.12 + h * 0.035,
            )

    # Parterres d'œillets d'Inde de part et d'autre des allées
    alea = random.Random(9)
    for _ in range(int(520 * densite) + 70):
        y = HORIZON + 1 + alea.random() * 33
        s = alea.choice((-1, 1))
        x = 50 + s * (
            50
            - _bord_bassin(y)
            + 6
            + (y - HORIZON) * 0.14
            + alea.uniform(-1, 1) * (0.5 + (y - HORIZON) * 0.045)
        )
        r = 0.22 + (y - HORIZON) * 0.013
        _disque(painter, x, y + r * 0.6, r * 1.3, r, QColor("#2C5937"))
        _disque(
            painter,
            x,
            y,
            r,
            r * 0.8,
            QColor(
                alea.choice(("#F28A18", "#FFB51F", "#E4571B", "#FFD84A", "#D93B6B"))
            ),
        )

    # Arbres en boule et fleurs blanches sur les pelouses latérales
    alea = random.Random(23)
    verts = (("#1F4633", "#4E7A40"), ("#2A5537", "#7C9446"), ("#183A30", "#38634A"))
    for x, y, r in (
        (13, 71.5, 2.6),
        (87, 71.5, 2.6),
        (4, 74, 4.2),
        (96, 74, 4.2),
        (14, 77, 3.0),
        (86, 77, 3.0),
        (3, 83, 4.6),
        (97, 82, 4.6),
    ):
        _disque(
            painter, x + r * 0.5, y + r * 1.25, r * 1.2, r * 0.3, QColor(30, 50, 35, 90)
        )
        _ligne(painter, x, y, x, y + r * 1.25, QColor("#5A3B2C"), r * 0.22)
        _feuillage(painter, x, y, r, r * 0.85, int(70 * densite) + 14, alea, verts)
        for _ in range(int(14 * densite) + 3):
            _disque(
                painter,
                x + alea.uniform(-0.7, 0.7) * r,
                y + alea.uniform(-0.6, 0.4) * r,
                0.22,
                0.22,
                QColor("#FFF3DC"),
            )

    # Allées de cyprès
    for t in (0.04, 0.16, 0.32, 0.53, 0.80):
        base = HORIZON + 1.2 + 25 * t
        for s in (-1, 1):
            x = 50 + s * (50 - _bord_bassin(base) + 9.5 + 6 * t)
            _cypres(painter, x, base, 4.0 + 11.0 * t, 1.6 + 3.0 * t)


# 6 -- Premier plan ------------------------------------------------------------


def _feuille(painter, x, y, angle, longueur, couleur):
    painter.save()
    painter.translate(x, y)
    painter.rotate(angle)
    l = longueur
    forme = _courbe(
        (0, 0),
        (l * 0.2, -l * 0.36, l * 0.7, -l * 0.28, l, 0),
        (l * 0.7, l * 0.24, l * 0.2, l * 0.32, 0, 0),
    )
    _forme(painter, forme, QColor(couleur))
    _trait(
        painter,
        _arc(0, 0, l * 0.5, -l * 0.05, l * 0.92, 0),
        _alpha("#C3D97A", 160),
        0.22,
    )
    painter.restore()


def _branche(painter, densite):
    """Branche de manguier et bougainvillier retombant dans l'angle."""
    _trait(painter, _courbe((103, 5), (92, 5, 85, 2, 73, 4)), "#4A2F2A", 1.3)
    _trait(painter, _courbe((98, 5), (94, 10, 95, 16, 91, 21)), "#4A2F2A", 0.7)
    alea = random.Random(27)
    attaches = [(74 + i * 2.2, 3.6 + math.sin(i) * 0.8) for i in range(13)]
    attaches += [(97, 8), (95.5, 11), (94.5, 14), (93, 17), (91.5, 20)]
    for x, y in attaches:
        for _ in range(3):
            _feuille(
                painter,
                x,
                y,
                alea.uniform(20, 165),
                alea.uniform(3.5, 6.5),
                alea.choice(("#123F30", "#1D5A36", "#2F7440", "#4C8A3D")),
            )
    for cx, cy in ((99, 6), (87, 6.5), (93, 19), (77, 5), (98, 14)):
        for _ in range(int(14 * densite) + 6):
            x, y = cx + alea.gauss(0, 1.5), cy + alea.gauss(0, 1.2)
            couleur = alea.choice(("#D6216F", "#F0448C", "#B5175F", "#FF77A8"))
            for a in (0, 120, 240):
                _feuille_petale(painter, x, y, a + alea.uniform(-30, 30), 1.3, couleur)
            _disque(painter, x, y, 0.22, 0.22, QColor("#FFF2B0"))


def _feuille_petale(painter, x, y, angle, longueur, couleur):
    painter.save()
    painter.translate(x, y)
    painter.rotate(angle)
    l = longueur
    _forme(
        painter,
        _courbe(
            (0, 0),
            (l * 0.2, -l * 0.6, l * 0.8, -l * 0.5, l, 0),
            (l * 0.8, l * 0.5, l * 0.2, l * 0.6, 0, 0),
        ),
        QColor(couleur),
    )
    painter.restore()


def _nenuphar(painter, x, y, rx):
    ry = rx * 0.36
    chemin = QPainterPath(QPointF(x, y))
    chemin.arcTo(QRectF(x - rx, y - ry, 2 * rx, 2 * ry), 115, 330)
    chemin.closeSubpath()
    _forme(
        painter,
        chemin,
        _degrade(x - rx, y - ry, x + rx, y + ry, QColor("#6FA64A"), QColor("#1F5B3D")),
        QColor("#A8C968"),
        0.22,
    )
    for dx, dy in ((-0.7, 0.1), (-0.35, 0.65), (0.3, 0.7), (0.72, 0.1), (0.45, -0.55)):
        _ligne(painter, x, y, x + dx * rx, y + dy * ry, _alpha("#C9DE8C", 120), 0.18)


def _lotus_rose(painter, x, y, r):
    """Lotus, fleur nationale de l'Inde."""

    def petale(angle, l, largeur, couleur):
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        forme = _courbe(
            (0, 0),
            (-largeur, -l * 0.25, -largeur * 0.75, -l * 0.7, 0, -l),
            (largeur * 0.75, -l * 0.7, largeur, -l * 0.25, 0, 0),
        )
        _forme(
            painter,
            forme,
            _degrade(
                0, -l, 0, 0, QColor(couleur), QColor("#FFC9DA"), QColor("#FFF4E4")
            ),
            _alpha("#B73F74", 170),
            0.18,
        )
        painter.restore()

    for a in (-80, 80, -55, 55):
        petale(a, r * 1.05, r * 0.38, "#D9477F")
    for a in (-30, 30, 0):
        petale(a, r * 1.2, r * 0.42, "#E8598F")
    _disque(painter, x, y - r * 0.38, r * 0.26, r * 0.16, QColor("#FFD34D"))
    for a in (-60, 60, -22, 22):
        petale(a, r * 0.75, r * 0.34, "#F27BA6")


def _coin_aux_lotus(painter):
    eau = _courbe((-2, 85), (10, 83, 27, 89, 29, 102))
    eau.lineTo(-2, 102)
    eau.closeSubpath()
    _forme(
        painter,
        eau,
        _degrade(0, 84, 0, 101, QColor("#6D86A8"), QColor("#173C52")),
        PIERRE,
        1.3,
    )
    for x, y, rx in ((6, 89, 4.6), (18, 92, 5.0), (5, 97.5, 6.0), (21, 98.5, 4.4)):
        _nenuphar(painter, x, y, rx)
    _ligne(painter, 22, 92, 22.5, 87.5, QColor("#3F7A45"), 0.6)
    _forme(
        painter,
        _bulbe(22.5, 88, 0.7, 1.5, 4.0),
        _degrade(21, 0, 24, 0, QColor("#FF9BBE"), QColor("#C73D74")),
    )
    _lotus_rose(painter, 9, 92, 5.4)
    _lotus_rose(painter, 17.5, 97.5, 3.8)


def _oeil_de_plume(painter, x, y, r, angle):
    painter.save()
    painter.translate(x, y)
    painter.rotate(angle)
    _disque(painter, 0, 0, r * 1.3, r, QColor("#B7A23E"))
    _disque(painter, 0, 0, r * 0.98, r * 0.76, QColor("#2F9C7A"))
    _disque(painter, -r * 0.1, 0, r * 0.66, r * 0.54, QColor("#C9822E"))
    _disque(painter, -r * 0.2, 0, r * 0.42, r * 0.38, QColor("#14A0C8"))
    _disque(painter, -r * 0.3, 0, r * 0.23, r * 0.23, QColor("#14235A"))
    painter.restore()


def _paon(painter, densite):
    """Paon bleu, oiseau national de l'Inde, perché sur une balustrade."""

    # Balustrade en grès ajouré
    _rect(painter, 68, 93, 34, 9, _degrade(0, 93, 0, 101, GRES, GRES_OMBRE))
    for i in range(7):
        x = 71 + i * 4.8
        _forme(painter, _arc_moghol(x, 101, 3.2, 6.2), QColor("#5F3540"), PIERRE, 0.25)
        _ligne(painter, x, 96, x, 101, PIERRE, 0.2)
        _ligne(painter, x - 1.5, 98.5, x + 1.5, 98.5, PIERRE, 0.2)
    _rect(painter, 66.5, 91.6, 36, 1.8, PIERRE, CONTOUR)

    # Pattes
    for x in (80.0, 83.5):
        _ligne(painter, x + 0.6, 87, x, 91.4, QColor("#A8917A"), 0.7)
        for dx in (-1.5, -0.6, 1.0):
            _ligne(painter, x, 91.2, x + dx, 92, QColor("#A8917A"), 0.35)

    # Traîne : une nappe puis des plumes ocellées
    traine = _courbe((82, 80), (91, 79, 97, 84, 103, 90))
    traine.lineTo(103, 102)
    traine.cubicTo(98, 103, 93, 102, 91, 99)
    traine.cubicTo(89, 93, 86, 89, 82, 87)
    traine.closeSubpath()
    _forme(
        painter,
        traine,
        _degrade(
            82, 80, 100, 101, QColor("#176C73"), QColor("#2C7A45"), QColor("#14483C")
        ),
    )
    painter.save()
    painter.setClipPath(traine, Qt.ClipOperation.IntersectClip)
    alea = random.Random(41)
    for _ in range(int(170 * densite) + 40):
        x, y = alea.uniform(82, 101), alea.uniform(79, 101)
        _trait(
            painter,
            _arc(x, y, x + 2.4, y + 0.6, x + 4, y + 3.2),
            alea.choice(("#4FA65A", "#1C8C86", "#8FA83E", "#0F3B46")),
            0.3,
        )
    painter.restore()
    for x, y, r in (
        (89.5, 83.5, 1.25),
        (94, 85.5, 1.35),
        (98.5, 89, 1.4),
        (89, 88.5, 1.35),
        (93.5, 90.5, 1.5),
        (98, 94.5, 1.6),
        (92.5, 95.5, 1.55),
        (96.5, 99, 1.7),
    ):
        _oeil_de_plume(painter, x, y, r, 42)

    # Corps
    corps = _courbe((76, 79), (76, 87, 84, 90.5, 88, 86), (90, 82, 84, 77.5, 79, 78))
    corps.closeSubpath()
    _forme(
        painter,
        corps,
        _degrade(
            76, 78, 87, 89, QColor("#1E78C8"), QColor("#14489A"), QColor("#123A5E")
        ),
    )
    aile = _courbe((80, 81), (85, 79, 91, 82.5, 93, 87.5), (87, 88.5, 81, 86.5, 80, 81))
    _forme(
        painter, aile, _degrade(80, 80, 92, 88, QColor("#D9C79E"), QColor("#8C6A45"))
    )
    painter.save()
    painter.setClipPath(aile, Qt.ClipOperation.IntersectClip)
    for i in range(9):
        x = 80 + i * 1.5
        _trait(
            painter, _arc(x, 79, x + 1.6, 83, x - 0.4, 89), _alpha("#3D2C22", 190), 0.45
        )
    painter.restore()

    # Cou en S
    cou = _courbe((76.5, 82), (73.5, 78, 77.5, 75, 74.6, 70.6))
    cou.cubicTo(75.5, 68.6, 78.2, 69.2, 77.8, 71.4)
    cou.cubicTo(79.8, 75, 78.2, 77.5, 82, 80.5)
    cou.cubicTo(81, 84, 78, 84, 76.5, 82)
    _forme(
        painter,
        cou,
        _degrade(74, 0, 80, 0, QColor("#22A0D8"), QColor("#1553B0"), QColor("#12306E")),
    )
    for i in range(int(22 * densite) + 6):
        x = 76.2 + (i % 3) * 1.1 + (i // 6) * 0.2
        y = 73 + (i % 8) * 1.15
        _trait(
            painter,
            _arc(x - 0.5, y, x, y + 0.7, x + 0.5, y),
            _alpha("#6FE0D8", 150),
            0.2,
        )

    # Tête, masque blanc, bec et aigrette
    for x, y in ((73.8, 65.6), (75.2, 64.8), (76.7, 64.7), (78.1, 65.3), (79.2, 66.5)):
        _ligne(painter, 76.4, 69.6, x, y, QColor("#1C3D6E"), 0.22)
        _disque(painter, x, y, 0.55, 0.55, QColor("#1A8CC0"))
    _disque(painter, 75.9, 71, 2.15, 1.8, QColor("#1761B5"))
    _polygone(
        painter,
        [(74.2, 70.4), (71.6, 71.9), (74.3, 72.0)],
        QColor("#C9B89A"),
        QColor("#6B5A48"),
        0.18,
    )
    _disque(painter, 75.5, 70.3, 1.15, 0.42, QColor("#FFFFFF"))
    _disque(painter, 75.7, 71.7, 1.0, 0.38, QColor("#FFFFFF"))
    _disque(painter, 75.4, 70.95, 0.48, 0.48, QColor("#120C0A"))
    _disque(painter, 75.25, 70.8, 0.15, 0.15, QColor("#FFFFFF"))


def _drapeau(painter):
    """Tiranga et ses 24 rayons du chakra d'Ashoka."""
    cadre = QPainterPath()
    cadre.addRoundedRect(QRectF(4, 4, 19.5, 13), 1.3, 1.3)
    painter.strokePath(cadre, _stylo(QColor("#FFF1D6"), 1.6))
    painter.save()
    painter.setClipPath(cadre, Qt.ClipOperation.IntersectClip)
    for i, couleur in enumerate(("#FF9933", "#FFFFFF", "#138808")):
        painter.fillRect(
            QRectF(4, 4 + i * 13 / 3, 19.5, 13 / 3 + 0.05), QColor(couleur)
        )
    painter.restore()
    cx, cy, r = 13.75, 10.5, 1.8
    bleu = QColor("#000080")
    painter.setPen(_stylo(bleu, 0.28))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawEllipse(QPointF(cx, cy), r, r)
    for i in range(24):
        a = math.radians(i * 15)
        _ligne(painter, cx, cy, cx + r * math.cos(a), cy + r * math.sin(a), bleu, 0.09)
    _disque(painter, cx, cy, 0.35, 0.35, bleu)


# 7 -- Fonction de création du dessin ------------------------------------------


def draw_india_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_ciel: bool = True,
):
    """
    Dessine une illustration de l'Inde dans une zone locale de 100 x 100.

    Le Taj Mahal à l'aube et son reflet, la mosquée et le jawab en grès rouge,
    les jardins, les lotus, le paon et le drapeau. La densité des détails suit
    la taille demandée. avec_ciel=False conserve la transparence du ciel.
    """

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)

        # Niveau de détail selon la taille réellement affichée (zoom compris)
        transformation = painter.worldTransform()
        pixels = 100 * math.hypot(transformation.m11(), transformation.m12())
        densite = max(0.25, min(1.0, pixels / 600))
        fin = pixels >= 260

        if avec_ciel:
            _ciel(painter)
        _lointains(painter, densite, fin)

        painter.save()
        _placer_monument(painter)
        _monument(painter, fin)
        painter.restore()

        _jardin(painter, densite, fin)
        _coin_aux_lotus(painter)
        _paon(painter, densite)
        _branche(painter, densite)
        _drapeau(painter)
    finally:
        painter.restore()
