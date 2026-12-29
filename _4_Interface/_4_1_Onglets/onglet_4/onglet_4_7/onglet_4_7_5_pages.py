################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_7                                #
# Onglet 4.7.5 – Pages du parchemin : accueil, portrait et message             #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import re
import unicodedata
from functools import lru_cache

import numpy as np
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QFont,
    QFontMetricsF,
    QImage,
    QPainter,
    QPen,
    QPolygonF,
    QRadialGradient,
    QTextLayout,
    QTextOption,
)

from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import _trouver_police_disponible
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_1_style_parchemin import (
    ENCRE,
    ENCRE_PRUNE,
    ENCRE_ROUSSE,
    LISSAGE,
    dessiner_lettrine,
    dessiner_sceau,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_2_mappemonde import (
    graticule_hemisphere,
    projeter_hemisphere,
    terres_hemisphere,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_26_attention import (
    _dessiner_icone_avertissement,
)

MARGE = 34.0  # entre le bord du papier et le texte
TAILLE_TEXTE = 19
INTERLIGNE = 31.0
COTE_LETTRINE = 66.0
RAYON_SCEAU = 25.0

# Routes tracées en pointillés sur la mappemonde (longitude, latitude)
ROUTES = {
    -110: (
        (-22, 40),
        (-52, 30),
        (-74, 12),
        (-79, 2),
        (-98, -12),
        (-125, -18),
        (-150, -17),
    ),
    70: (
        (-7, 41),
        (-16, 18),
        (4, -8),
        (14, -34),
        (38, -28),
        (52, -6),
        (73, 10),
        (92, 4),
        (106, -4),
        (128, -8),
        (153, -14),
    ),
}


# 1 -- Outils sur le texte -----------------------------------------------------


@lru_cache(maxsize=1)
def police_manuscrite() -> str:
    """Écriture du portrait, à l'encre et à la plume."""

    return _trouver_police_disponible(
        [
            "Segoe Script",
            "Lucida Handwriting",
            "Segoe Print",
            "Brush Script MT",
            "Bradley Hand",
            "Comic Sans MS",
        ]
    )


@lru_cache(maxsize=1)
def police_livre() -> str:
    """Caractères d'imprimerie des titres et des messages."""

    return _trouver_police_disponible(
        ["Palatino Linotype", "Georgia", "Times New Roman"]
    )


def creer_police(famille: str, pixels: int, gras=False, italique=False) -> QFont:
    """Police de taille donnée en pixels."""

    police = QFont(famille)
    police.setPixelSize(pixels)
    police.setBold(gras)
    police.setItalic(italique)

    return police


def est_vers_la_gauche(texte: str) -> bool:
    """Vrai si le texte commence par une écriture de droite à gauche."""

    for caractere in texte:
        sens = unicodedata.bidirectional(caractere)
        if sens in ("L", "R", "AL"):
            return sens != "L"

    return False


def nettoyer_texte(texte: str) -> list[str]:
    """Paragraphes du texte, sans les marques Markdown de certains modèles."""

    texte = re.sub(r"\*\*|__|`", "", texte)
    texte = re.sub(r"(?m)^\s*(#+|>)\s+", "", texte)

    # Espaces insécables : pas de « : » ni de « ? » seul en début de ligne
    texte = re.sub(r" +([:;!?»])", "\u00a0\\1", texte)
    texte = re.sub(r"« +", "«\u00a0", texte)

    return [ligne.strip() for ligne in texte.splitlines() if ligne.strip()]


def _accepte_lettrine(caractere: str) -> bool:
    """Vrai pour les alphabets dont les lettres ne sont pas liées entre elles."""

    nom = unicodedata.name(caractere, "")

    return caractere.isalpha() and nom.startswith(
        ("LATIN", "GREEK", "CYRILLIC", "ARMENIAN")
    )


# 2 -- Page --------------------------------------------------------------------


class Page:
    """Portion du parchemin : une partie imprimée et des lignes à écrire.

    Les ordonnées partent du haut de la page. Les deux parties sont gardées en
    image, pour que le défilement ne recompose jamais le texte.
    """

    def __init__(self, largeur: float, hauteur: float):

        self.largeur = largeur
        self.hauteur = hauteur
        self.imprimes = []  # fonctions de dessin
        self.textes = []  # couples (QTextLayout, couleur)
        self.lignes = []  # couples (rectangle, de droite à gauche)
        self.sceau = None
        self._images = {}

    def ajouter_texte(
        self,
        texte: str,
        police: QFont,
        y: float,
        *,
        x: float = MARGE,
        largeur: float | None = None,
        interligne: float = INTERLIGNE,
        couleur: str = ENCRE,
        a_droite: bool | None = None,
        retrait: tuple[int, float] = (0, 0.0),
    ) -> float:
        """Compose un paragraphe et renvoie l'ordonnée de sa fin.

        a_droite : aligne le texte à droite ; par défaut, selon son écriture.
        retrait : nombre de premières lignes décalées et largeur du décalage,
        pour laisser la place de la lettrine.
        """

        vers_la_gauche = est_vers_la_gauche(texte)
        largeur = self.largeur - 2 * MARGE if largeur is None else largeur

        a_droite = vers_la_gauche if a_droite is None else a_droite

        option = QTextOption(
            Qt.AlignmentFlag.AlignAbsolute
            | (Qt.AlignmentFlag.AlignRight if a_droite else Qt.AlignmentFlag.AlignLeft)
        )
        option.setWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
        option.setTextDirection(
            Qt.LayoutDirection.RightToLeft
            if vers_la_gauche
            else Qt.LayoutDirection.LeftToRight
        )

        composition = QTextLayout(texte, police)
        composition.setTextOption(option)
        composition.beginLayout()
        numero = 0
        while (ligne := composition.createLine()).isValid():
            decalage = retrait[1] if numero < retrait[0] else 0.0
            ligne.setLineWidth(largeur - decalage)
            hauteur = max(interligne, ligne.height() + 2)
            ligne.setPosition(QPointF(x + decalage, y + (hauteur - ligne.height()) / 2))
            encre = ligne.naturalTextRect()
            self.lignes.append(
                (
                    QRectF(encre.left() - 5, y, encre.width() + 12, hauteur),
                    vers_la_gauche,
                )
            )
            y += hauteur
            numero += 1
        composition.endLayout()
        self.textes.append((composition, couleur))

        return y

    def images(self, ratio: float) -> tuple[QImage, QImage]:
        """Images de la partie imprimée et des lignes, à la densité voulue."""

        if ratio not in self._images:
            couches = []
            for est_texte in (False, True):
                image = QImage(
                    math.ceil(self.largeur * ratio),
                    math.ceil(self.hauteur * ratio),
                    QImage.Format.Format_ARGB32_Premultiplied,
                )
                image.setDevicePixelRatio(ratio)
                image.fill(Qt.GlobalColor.transparent)
                painter = QPainter(image)
                painter.setRenderHints(LISSAGE)
                if est_texte:
                    for composition, couleur in self.textes:
                        painter.setPen(QColor(couleur))
                        composition.draw(painter, QPointF(0, 0))
                else:
                    for dessin in self.imprimes:
                        dessin(painter)
                painter.end()
                couches.append(image)
            self._images = {ratio: tuple(couches)}

        return self._images[ratio]

    def dessiner(
        self,
        painter: QPainter,
        origine: QPointF,
        ratio: float,
        n_lignes: int | None = None,
        part: float = 0.0,
        sceau: float = 1.0,
    ) -> None:
        """Dessine la page, éventuellement en cours d'écriture.

        n_lignes : nombre de lignes déjà écrites (None pour toutes).
        part : part déjà écrite de la ligne suivante.
        sceau : 0 avant la frappe du sceau, 1 une fois la cire en place.
        """

        imprime, texte = self.images(ratio)
        painter.drawImage(origine, imprime)

        if n_lignes is None or n_lignes >= len(self.lignes):
            painter.drawImage(origine, texte)
        else:
            zone, vers_la_gauche = self.lignes[n_lignes]
            visibles = [QRectF(0, 0, self.largeur, zone.top())]
            if part > 0:
                largeur = zone.width() * part
                gauche = zone.right() - largeur if vers_la_gauche else zone.left()
                visibles.append(QRectF(gauche, zone.top(), largeur, zone.height()))
            for visible in visibles:
                painter.save()
                painter.setClipRect(
                    visible.translated(origine), Qt.ClipOperation.IntersectClip
                )
                painter.drawImage(origine, texte)
                painter.restore()

        if self.sceau is not None and sceau > 0:
            painter.save()
            painter.setOpacity(min(1.0, sceau * 1.6))
            dessiner_sceau(
                painter,
                origine + self.sceau,
                RAYON_SCEAU * (1 + 0.45 * (1 - sceau) ** 2),
            )
            painter.restore()


# 3 -- Titre -------------------------------------------------------------------


def _dessiner_titre(painter: QPainter, titre: str, largeur: float, y: float) -> None:
    """Titre calligraphié, entre deux filets terminés par un losange.

    Les filets disparaissent si le papier est trop étroit pour eux.
    """

    place = largeur - 2 * MARGE - 84
    for pixels in range(25, 13, -1):
        police = creer_police(police_manuscrite(), pixels, gras=True)
        mesures = QFontMetricsF(police)
        if mesures.horizontalAdvance(titre) <= place:
            break
    else:
        place = largeur - MARGE
    titre = mesures.elidedText(titre, Qt.TextElideMode.ElideRight, place)
    longueur = mesures.horizontalAdvance(titre)

    painter.setFont(police)
    painter.setPen(QColor(ENCRE_PRUNE))
    painter.drawText(
        QRectF(0, y, largeur, 40), int(Qt.AlignmentFlag.AlignCenter), titre
    )

    if longueur > largeur - 2 * MARGE - 84:
        return

    milieu, h = largeur / 2, y + 22
    for sens in (-1, 1):
        debut = milieu + sens * (longueur / 2 + 14)
        fin = milieu + sens * (largeur / 2 - MARGE)
        painter.setPen(QPen(QColor(ENCRE_ROUSSE), 1.0))
        painter.drawLine(QPointF(debut + sens * 9, h), QPointF(fin, h))
        painter.setPen(QPen(QColor(138, 90, 51, 120), 0.6))
        painter.drawLine(
            QPointF(debut + sens * 13, h + 3), QPointF(fin - sens * 6, h + 3)
        )
        _dessiner_losange(painter, QPointF(debut + sens * 5, h + 1), 4.2)
        _dessiner_losange(painter, QPointF(fin, h + 1), 2.8)


def _dessiner_losange(painter: QPainter, centre: QPointF, rayon: float) -> None:
    """Petit losange plein à l'encre prune."""

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(ENCRE_PRUNE))
    painter.drawPolygon(
        QPolygonF(
            [
                centre + QPointF(-rayon, 0),
                centre + QPointF(0, -rayon),
                centre + QPointF(rayon, 0),
                centre + QPointF(0, rayon),
            ]
        )
    )


# 4 -- Page d'accueil ----------------------------------------------------------


def _dessiner_etoile(painter: QPainter, centre: QPointF, rayon: float) -> None:
    """Rose des vents à l'encre : une moitié pleine, une moitié vide."""

    painter.setPen(QPen(QColor(ENCRE), 0.7, join=Qt.PenJoinStyle.MiterJoin))
    for longueur, depart in ((0.62, 45), (1.0, 0)):
        for i in range(4):
            angle = math.radians(depart + 90 * i)
            pointe = QPointF(math.sin(angle), -math.cos(angle)) * rayon * longueur
            for cote, teinte in ((-1, ENCRE_PRUNE), (1, "#F6ECD0")):
                a = angle + cote * math.pi / 4
                creux = QPointF(math.sin(a), -math.cos(a)) * rayon * 0.24
                painter.setBrush(QColor(teinte))
                painter.drawPolygon(
                    QPolygonF([centre, centre + creux, centre + pointe])
                )


def _dessiner_hemisphere(
    painter: QPainter, centre: QPointF, rayon: float, lon_centre: float
) -> None:
    """Un hémisphère gravé, avec son échelle de degrés et une route maritime."""

    painter.save()
    painter.translate(centre)

    mer = QRadialGradient(QPointF(0, 0), rayon)
    mer.setColorAt(0.0, QColor(104, 128, 142, 26))
    mer.setColorAt(0.8, QColor(96, 118, 132, 50))
    mer.setColorAt(1.0, QColor(80, 84, 84, 105))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(mer)
    painter.drawEllipse(QPointF(0, 0), rayon, rayon)

    painter.save()
    painter.scale(rayon, rayon)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor(110, 72, 40, 95), 0.55 / rayon))
    painter.drawPath(graticule_hemisphere(lon_centre))

    terres = terres_hemisphere(lon_centre)
    painter.setPen(QPen(QColor(120, 78, 44, 60), 5.5 / rayon))
    painter.drawPath(terres)
    painter.setPen(QPen(QColor(ENCRE), 0.95 / rayon))
    painter.setBrush(QColor("#E3C48C"))
    painter.drawPath(terres)
    painter.restore()

    # Route en pointillés
    etapes = np.array(ROUTES[lon_centre], dtype=float)
    t = np.linspace(0, len(etapes) - 1, 200)
    lon = np.interp(t, range(len(etapes)), etapes[:, 0])
    lat = np.interp(t, range(len(etapes)), etapes[:, 1])
    noyau = np.hanning(33) / np.hanning(33).sum()
    lon, lat = (
        np.convolve(np.pad(v, 16, mode="edge"), noyau, "valid") for v in (lon, lat)
    )
    points, _ = projeter_hemisphere(lon, lat, lon_centre)
    trait = QPen(QColor("#A8322F"), 1.7, cap=Qt.PenCapStyle.RoundCap)
    trait.setDashPattern([0.1, 2.5])
    painter.setPen(trait)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPolyline(QPolygonF([QPointF(x, y) * rayon for x, y in points.tolist()]))

    # Couronne graduée : cases alternées, claires et foncées
    exterieur = rayon + max(4.0, rayon * 0.045)
    couronne = QRectF(-1, -1, 2, 2)
    milieu, epaisseur = (rayon + exterieur) / 2, exterieur - rayon
    zone = QRectF(couronne.x() * milieu, couronne.y() * milieu, 2 * milieu, 2 * milieu)
    painter.setPen(QPen(QColor("#F3E6C4"), epaisseur, cap=Qt.PenCapStyle.FlatCap))
    painter.drawEllipse(zone)
    painter.setPen(QPen(QColor(ENCRE), epaisseur * 0.62, cap=Qt.PenCapStyle.FlatCap))
    for i in range(0, 72, 2):
        painter.drawArc(zone, i * 80, 80)
    painter.setPen(QPen(QColor(ENCRE), 1.1))
    painter.drawEllipse(QPointF(0, 0), rayon, rayon)
    painter.drawEllipse(QPointF(0, 0), exterieur, exterieur)

    painter.restore()


def page_accueil(titre: str, largeur: float, hauteur: float) -> Page:
    """Frontispice : le titre et une mappemonde en deux hémisphères."""

    page = Page(largeur, hauteur)

    libre = hauteur - 56
    rayon = min((largeur - 2 * MARGE) / 4.18, libre / 2.16)
    centre = QPointF(largeur / 2, 48 + libre / 2)
    ecart = rayon * 1.045

    def dessiner_mappemonde(painter):
        if rayon < 20:
            return
        for sens, lon_centre in ((-1, -110), (1, 70)):
            _dessiner_hemisphere(
                painter, centre + QPointF(sens * ecart, 0), rayon, lon_centre
            )
        for sens in (-1, 1):
            _dessiner_etoile(
                painter, centre + QPointF(0, sens * rayon * 0.70), rayon * 0.19
            )

    page.imprimes = [
        lambda painter: _dessiner_titre(painter, titre, largeur, 2),
        dessiner_mappemonde,
    ]

    return page


# 5 -- Page du portrait --------------------------------------------------------


def page_portrait(titre: str, texte: str, largeur: float, hauteur: float) -> Page:
    """Portrait du voyageur : titre, lettrine, texte manuscrit et sceau."""

    page = Page(largeur, hauteur)
    page.imprimes.append(lambda painter: _dessiner_titre(painter, titre, largeur, 2))

    police = creer_police(police_manuscrite(), TAILLE_TEXTE)
    y = 54.0

    for i, paragraphe in enumerate(nettoyer_texte(texte)):
        if i == 0 and len(paragraphe) > 60 and _accepte_lettrine(paragraphe[0]):
            initiale = paragraphe[0].upper()
            cadre = QRectF(MARGE, y + 1, COTE_LETTRINE, COTE_LETTRINE)
            page.imprimes.append(
                lambda painter: dessiner_lettrine(
                    painter, cadre, initiale, police_livre()
                )
            )
            bas = y + COTE_LETTRINE + 4
            y = page.ajouter_texte(
                paragraphe[1:].lstrip(),
                police,
                y,
                retrait=(
                    math.ceil(COTE_LETTRINE / INTERLIGNE - 0.2),
                    COTE_LETTRINE + 10,
                ),
            )
            y = max(y, bas)
        else:
            y = page.ajouter_texte(paragraphe, police, y)
        y += 8

    page.sceau = QPointF(largeur / 2, y + RAYON_SCEAU + 8)
    page.hauteur = max(hauteur, page.sceau.y() + RAYON_SCEAU * 1.8 + 12)

    return page


# 6 -- Page de message ---------------------------------------------------------


def page_message(
    message: str,
    categories: list[tuple[str, list[str]]],
    largeur: float,
    hauteur: float,
) -> Page:
    """Message imprimé, suivi le cas échéant des modèles conseillés.

    Les caractères d'imprimerie remplacent ici l'écriture manuscrite : les noms
    des modèles doivent pouvoir être recopiés sans erreur.
    """

    page = Page(largeur, hauteur)
    cote = 46.0
    vers_la_gauche = est_vers_la_gauche(message)
    x_icone = largeur - MARGE - cote / 2 if vers_la_gauche else MARGE + cote / 2
    page.imprimes.append(
        lambda painter: _dessiner_icone_avertissement(
            painter, QPointF(x_icone, 34), cote
        )
    )

    y = 12.0
    for paragraphe in nettoyer_texte(message) or [""]:
        y = page.ajouter_texte(
            paragraphe,
            creer_police(police_livre(), 16),
            y,
            x=MARGE + (0 if vers_la_gauche else cote + 14),
            largeur=largeur - 2 * MARGE - cote - 14,
            interligne=23,
        )
    y = max(y, 60.0) + 12

    if categories:
        filet = y
        page.imprimes.append(
            lambda painter: (
                painter.setPen(QPen(QColor(138, 90, 51, 150), 0.9)),
                painter.drawLine(
                    QPointF(MARGE, filet), QPointF(largeur - MARGE, filet)
                ),
                _dessiner_losange(painter, QPointF(largeur / 2, filet), 4),
            )
        )
        y += 14

    # Deux colonnes, dans le sens de lecture
    colonne = (largeur - 2 * MARGE - 24) / 2
    for i in range(0, len(categories), 2):
        bas = y
        for j, (titre, modeles) in enumerate(categories[i : i + 2]):
            place = 1 - j if vers_la_gauche else j
            reglages = {
                "x": MARGE + place * (colonne + 24),
                "largeur": colonne,
                "a_droite": vers_la_gauche,
            }
            h = page.ajouter_texte(
                titre,
                creer_police(police_livre(), 15, gras=True),
                y,
                interligne=23,
                couleur=ENCRE_PRUNE,
                **reglages,
            )
            for modele in modeles:
                h = page.ajouter_texte(
                    modele, creer_police("Consolas", 15), h, interligne=20, **reglages
                )
            bas = max(bas, h)
        y = bas + 12

    page.hauteur = max(hauteur, y)

    return page
