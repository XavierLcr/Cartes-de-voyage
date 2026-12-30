################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_3                   #
# Onglet 4.6.3.4 – Route, bornes des saisons et plaque du total                #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_2_lumiere import (
    Lumiere,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_1_calculs import (
    NOMS_MOIS_INITIALES,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_2_trace import (
    Trace,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_3_paysages import (
    SOLS,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_41_badge_saison import BadgeSaison
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    crayon,
    melanger,
    translucide,
)
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_7_voilier import (
    _forme_texte,
    ecrire_dans,
)

# Ce qui traîne au bord de la route selon la saison
_BORDS = {
    "hiver": ("#FFFFFF", "#E3EDF9"),
    "printemps": ("#7FC253", "#5A9C3E"),
    "ete": ("#BDB058", "#93903E"),
    "automne": ("#D9762F", "#B98A3E"),
}


# 1 -- Route -------------------------------------------------------------------


def dessiner_route(painter: QPainter, trace: Trace, palette: dict) -> None:
    """
    Dessine la route qui relie les saisons.

    L'initiale de chaque mois est peinte sur la chaussée, entre les tirets de
    l'axe ; celle du mois en cours est jaune.
    """

    lumiere, rect, h = Lumiere(palette), trace.rect, trace.rect.height()
    haut, bas = (trace.y(v) for v in trace.ROUTE)

    # Bas-côté au premier plan, puis chaussée
    painter.setPen(Qt.PenStyle.NoPen)
    for etape in trace.etapes:
        gauche, largeur = etape.cadre
        sombre = melanger(SOLS[etape.saison][1], "#26304A", 0.10)
        herbe = QLinearGradient(0, bas, 0, rect.bottom())
        herbe.setColorAt(0.0, lumiere(SOLS[etape.saison][1]))
        herbe.setColorAt(1.0, lumiere(sombre))
        painter.fillRect(QRectF(gauche, bas, largeur, rect.bottom() - bas), herbe)

    asphalte = QLinearGradient(0, haut, 0, bas)
    asphalte.setColorAt(0.0, lumiere("#6A7286"))
    asphalte.setColorAt(0.5, lumiere("#5B6378"))
    asphalte.setColorAt(1.0, lumiere("#4C5368"))
    painter.fillRect(QRectF(rect.left(), haut, rect.width(), bas - haut), asphalte)

    # Lignes de rive
    peinture = translucide(lumiere.toile("#FFFFFF"), 225)
    for y in (haut + h * 0.010, bas - h * 0.016):
        painter.fillRect(QRectF(rect.left(), y, rect.width(), h * 0.0062), peinture)

    # Bords irréguliers : neige, herbe ou feuilles, qui gagnent la chaussée
    hasard = random.Random(8)
    for etape in trace.etapes:
        gauche, largeur = etape.cadre
        painter.save()
        painter.setClipRect(
            QRectF(gauche, rect.top(), largeur, rect.height()),
            Qt.ClipOperation.IntersectClip,
        )
        for y, sens in ((haut, -1), (bas, 1)):
            x = gauche
            while x < gauche + largeur:
                demi = h * hasard.uniform(0.012, 0.030)
                painter.setBrush(lumiere(hasard.choice(_BORDS[etape.saison])))
                painter.drawEllipse(
                    QPointF(x, y + sens * h * 0.003),
                    demi,
                    h * hasard.uniform(0.004, 0.0085),
                )
                x += demi * 1.35
        painter.restore()

    # Initiales des mois et tirets de l'axe
    milieu = (haut + bas) / 2 - h * 0.002
    jaune = lumiere.toile("#FFD23F")
    for rang, mois in enumerate(trace.mois):
        x = trace.pied(rang).x()
        lettre = min((bas - haut) * 0.50, trace.pas * 0.58)
        ecrire_dans(
            painter,
            QRectF(x - trace.pas / 2, milieu - lettre / 2, trace.pas, lettre),
            NOMS_MOIS_INITIALES[mois - 1],
            jaune if rang == len(trace.mois) - 1 else lumiere.toile("#FFFFFF"),
            graisse=QFont.Weight.Black,
        )
        if rang and abs(x - trace.pied(rang - 1).x()) < trace.pas * 1.2:
            painter.fillRect(
                QRectF(
                    x - trace.pas * 0.62,
                    milieu - h * 0.0045,
                    trace.pas * 0.24,
                    h * 0.0090,
                ),
                peinture,
            )


def dessiner_limites(painter: QPainter, trace: Trace, palette: dict) -> None:
    """
    Dessine la limite entre deux saisons.

    Un filet blanc sépare les paysages ; la route, qui les relie, passe
    par-dessus et n'est barrée que d'une bande de peinture.
    """

    lumiere, h, rect = Lumiere(palette), trace.rect.height(), trace.rect
    haut, bas = (trace.y(v) for v in trace.ROUTE)
    blanc, epaisseur = lumiere.toile("#FFFFFF"), max(2.0, h * 0.0105)

    for etape in trace.etapes[1:]:
        x = etape.gauche
        for y0, y1 in ((rect.top(), haut), (bas, rect.bottom())):
            painter.fillRect(
                QRectF(x + epaisseur / 2, y0, h * 0.010, y1 - y0),
                QColor(20, 30, 60, 26),
            )
            painter.fillRect(QRectF(x - epaisseur / 2, y0, epaisseur, y1 - y0), blanc)
        painter.fillRect(
            QRectF(
                x - epaisseur / 2,
                haut + h * 0.0162,
                epaisseur,
                bas - haut - h * 0.0322,
            ),
            translucide(blanc, 225),
        )


# 2 -- Bornes ------------------------------------------------------------------


def _dessiner_poteau(
    painter: QPainter, pied: QPointF, sommet: float, h: float, lumiere: Lumiere
) -> None:
    """Poteau de fonte, avec son socle et sa boule."""

    e = h * 0.0125
    fonte = QLinearGradient(pied.x() - e / 2, 0, pied.x() + e / 2, 0)
    fonte.setColorAt(0.0, lumiere("#7F8CA6"))
    fonte.setColorAt(0.45, lumiere("#4A556E"))
    fonte.setColorAt(1.0, lumiere("#2B3347"))

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(12, 24, 48, 50))
    painter.drawEllipse(pied + QPointF(e * 0.8, 0), e * 2.2, e * 0.55)
    painter.setBrush(fonte)
    painter.drawRoundedRect(
        QRectF(pied.x() - e / 2, sommet, e, pied.y() - sommet), e * 0.3, e * 0.3
    )
    painter.drawRoundedRect(
        QRectF(pied.x() - e, pied.y() - e * 1.7, 2 * e, e * 1.9), e * 0.4, e * 0.4
    )
    painter.drawEllipse(QPointF(pied.x(), sommet), e * 0.85, e * 0.85)


def dessiner_bornes(painter: QPainter, trace: Trace, palette: dict) -> None:
    """
    Dessine, au début de chaque saison, une borne qui en porte le badge.

    La première est aussi le poteau de la plaque : il monte plus haut.
    """

    lumiere, h = Lumiere(palette), trace.rect.height()
    cote = trace.taille_badge

    for i, etape in enumerate(trace.etapes):
        pied = trace.borne(etape)
        centre = QPointF(pied.x(), pied.y() - h * 0.115)
        _dessiner_poteau(
            painter,
            pied,
            trace.y(0.045) if i == 0 else centre.y() - cote * 0.62,
            h,
            lumiere,
        )
        # Cadre blanc : le badge se détache de tous les paysages
        cadre = QRectF(0, 0, cote * 1.16, cote * 1.16)
        cadre.moveCenter(centre + QPointF(0, cote * 0.05))
        painter.setBrush(QColor(12, 24, 48, 46))
        painter.drawRoundedRect(cadre, cote * 0.36, cote * 0.36)
        cadre.moveCenter(centre)
        painter.setBrush(lumiere.toile("#FFFFFF"))
        painter.drawRoundedRect(cadre, cote * 0.36, cote * 0.36)
        BadgeSaison(etape.saison)(painter, centre, cote, eclairer=lumiere.toile)


# 3 -- Plaque ------------------------------------------------------------------


def dessiner_plaque(
    painter: QPainter,
    trace: Trace,
    palette: dict,
    nombre: str,
    lignes: tuple[str, str],
) -> None:
    """Dessine la plaque émaillée du total, accrochée au premier poteau."""

    lumiere, h = Lumiere(palette), trace.rect.height()
    poteau = trace.borne(trace.etapes[0]).x()
    plaque = trace.plaque
    rayon = h * 0.022

    # Attaches de fonte
    painter.setPen(crayon(lumiere("#4A556E"), h * 0.0085))
    for part in (0.20, 0.80):
        y = plaque.top() + plaque.height() * part
        painter.drawLine(QPointF(poteau, y), QPointF(plaque.left() + h * 0.01, y))

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(12, 24, 48, 50))
    painter.drawRoundedRect(plaque.translated(h * 0.004, h * 0.009), rayon, rayon)

    # Émail bleu, brillant en haut, et son filet blanc
    email = QLinearGradient(plaque.topLeft(), plaque.bottomLeft())
    for position, couleur in ((0.0, "#3E7CD0"), (0.45, "#235CB0"), (1.0, "#173F86")):
        email.setColorAt(position, lumiere.toile(couleur))
    painter.setBrush(email)
    painter.drawRoundedRect(plaque, rayon, rayon)

    blanc = lumiere.toile("#FFFFFF")
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(blanc, h * 0.0062))
    marge = h * 0.0115
    painter.drawRoundedRect(
        plaque.adjusted(marge, marge, -marge, -marge), rayon * 0.62, rayon * 0.62
    )

    reflet = QPainterPath(plaque.topLeft() + QPointF(plaque.width() * 0.62, 0))
    reflet.lineTo(plaque.left() + plaque.width() * 0.78, plaque.top())
    reflet.lineTo(plaque.left() + plaque.width() * 0.66, plaque.bottom())
    reflet.lineTo(plaque.left() + plaque.width() * 0.50, plaque.bottom())
    reflet.closeSubpath()
    painter.fillPath(reflet, QColor(255, 255, 255, 20))

    # Le nombre à gauche, ce qu'il compte à droite
    interieur = plaque.adjusted(h * 0.030, h * 0.030, -h * 0.030, -h * 0.030)
    place = interieur.width() * (0.30 if len(nombre) < 3 else 0.36)
    ecrire_dans(
        painter,
        QRectF(interieur.left(), interieur.top(), place, interieur.height()),
        nombre,
        blanc,
        graisse=QFont.Weight.Black,
    )
    texte = interieur.adjusted(place + h * 0.022, 0, 0, 0)

    # La seconde ligne reste plus petite que la première, même traduite
    premier, second = (
        _forme_texte(ligne, "Segoe UI", QFont.Weight.Bold)[1] for ligne in lignes
    )
    echelle = min(
        texte.width() / max(1.0, premier.width()),
        texte.height() * 0.42 / max(1.0, premier.height()),
    )
    hauteur = min(texte.height() * 0.28, second.height() * echelle * 0.80)
    ecrire_dans(
        painter,
        QRectF(
            texte.left(),
            texte.top() + texte.height() * 0.10,
            texte.width(),
            texte.height() * 0.42,
        ),
        lignes[0],
        blanc,
    )
    ecrire_dans(
        painter,
        QRectF(
            texte.left(),
            texte.top() + texte.height() * 0.76 - hauteur / 2,
            texte.width(),
            hauteur,
        ),
        lignes[1],
        translucide(blanc, 215),
        graisse=QFont.Weight.DemiBold,
    )
