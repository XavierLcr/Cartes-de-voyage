################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_2                                #
# Onglet 4.2.5 – Décor : salle d'honneur et panneau des autres pays            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from math import ceil, cos, hypot, radians, sin
from random import Random

from PyQt6.QtCore import Qt, QPointF, QRectF, QSize
from PyQt6.QtGui import (
    QColor,
    QFont,
    QFontMetricsF,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
    QRadialGradient,
)
from PyQt6.QtWidgets import QGridLayout, QSizePolicy, QWidget

from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import _QColor_avec_alpha
from _4_Interface._4_4_Icones_pays._4_4_000_charger_icone_pays import (
    dessiner_icone_pays,
)

# Palette commune à tout l'onglet 4.2
OR = QColor("#C9A24B")
OR_CLAIR = QColor("#F3DC9A")
OR_SOMBRE = QColor("#8C6A24")
IVOIRE_HAUT = QColor("#FFFEFA")
IVOIRE_BAS = QColor("#F6EFDD")
BLEU = QColor("#24386B")
TENTURE_BLEUE = ("#1A2950", "#2A4180", "#1B2B57")
MOTIF_BLEU = QColor(190, 208, 255, 17)
POLICES = ["Cormorant Garamond", "Palatino Linotype", "Georgia"]

# La salle est dessinée sur une toile fixe, mise à l'échelle d'un seul bloc.
# Les murs et le parquet se prolongent au-delà si le widget est plus large.
LARGEUR, HAUTEUR = 480, 350
CENTRE_X = LARGEUR / 2
Y_SOL = 294  # rencontre du mur et du parquet

LISSAGE = (
    QPainter.RenderHint.Antialiasing
    | QPainter.RenderHint.TextAntialiasing
    | QPainter.RenderHint.SmoothPixmapTransform
)


# 1 -- Outils de dessin --------------------------------------------------------


## 1.1 -- Formes et dégradés ---------------------------------------------------


def degrade(debut, fin, *etapes):
    """Dégradé linéaire défini par des couples (position, couleur)."""
    resultat = QLinearGradient(debut, fin)
    for position, couleur in etapes:
        resultat.setColorAt(position, QColor(couleur))
    return resultat


def degrade_or(rect):
    """Or poli : reflet clair au tiers supérieur, ombre en bas."""
    return degrade(
        rect.topLeft(),
        rect.bottomLeft(),
        (0.0, "#E7C878"),
        (0.3, "#FBECB9"),
        (0.6, OR),
        (1.0, OR_SOMBRE),
    )


def boiserie(rect, r):
    """Contour aux angles creusés, comme un panneau de boiserie."""
    g, h, d, b = rect.left(), rect.top(), rect.right(), rect.bottom()
    p = QPainterPath()
    p.moveTo(g + r, h)
    p.lineTo(d - r, h)
    p.quadTo(d - r, h + r, d, h + r)
    p.lineTo(d, b - r)
    p.quadTo(d - r, b - r, d - r, b)
    p.lineTo(g + r, b)
    p.quadTo(g + r, b - r, g, b - r)
    p.lineTo(g, h + r)
    p.quadTo(g + r, h + r, g + r, h)
    return p


def losange(painter, x, y, rx, ry):
    """Losange centré, avec le pinceau et le stylo courants."""
    painter.drawPolygon(
        QPolygonF(
            [
                QPointF(x - rx, y),
                QPointF(x, y - ry),
                QPointF(x + rx, y),
                QPointF(x, y + ry),
            ]
        )
    )


def dessiner_soleil(painter, centre, rayon):
    """Soleil du Roi-Soleil, inscrit dans un cercle de ce rayon."""
    painter.save()
    painter.translate(centre)
    painter.setPen(QPen(OR, max(0.8, rayon * 0.05)))
    for i in range(24):
        longueur = rayon if i % 2 == 0 else rayon * 0.8
        painter.drawLine(QPointF(0, -rayon * 0.55), QPointF(0, -longueur))
        painter.rotate(15)
    painter.setPen(QPen(OR_SOMBRE, max(0.6, rayon * 0.035)))
    painter.setBrush(OR)
    painter.drawEllipse(QPointF(0, 0), rayon * 0.45, rayon * 0.45)
    painter.setBrush(OR_CLAIR)
    painter.drawEllipse(QPointF(0, 0), rayon * 0.26, rayon * 0.26)
    painter.restore()


## 1.2 -- Textes ---------------------------------------------------------------


def ecrire(
    painter,
    rect,
    texte,
    taille,
    couleur,
    gras=True,
    italique=False,
    minimum=8,
    lignes=False,
    alignement=Qt.AlignmentFlag.AlignCenter,
):
    """Écrit un texte dans rect en réduisant la police s'il dépasse.

    lignes : autorise le passage à la ligne. Sinon, un texte encore trop long
    à la taille minimale est abrégé par des points de suspension.
    """
    police = QFont()
    police.setFamilies(POLICES)
    police.setBold(gras)
    police.setItalic(italique)

    options = alignement.value
    if lignes:
        options |= Qt.TextFlag.TextWordWrap.value

    for taille_temp in range(max(int(taille), minimum), minimum - 1, -1):
        police.setPixelSize(taille_temp)
        mesures = QFontMetricsF(police)
        if lignes:
            occupe = mesures.boundingRect(rect, options, texte)
            tient = occupe.width() <= rect.width() and occupe.height() <= rect.height()
        else:
            tient = mesures.horizontalAdvance(texte) <= rect.width()
        if tient:
            break

    if not lignes:
        texte = mesures.elidedText(texte, Qt.TextElideMode.ElideRight, rect.width())

    painter.setFont(police)
    painter.setPen(QColor(couleur))
    painter.drawText(rect, options, texte)


def graver(painter, centre, texte, taille, couleur, largeur_max=None):
    """Écrit un nombre dont le tracé, et non la ligne de texte, est centré.

    Les chiffres montent ou descendent selon les cas : centrer la ligne les
    ferait paraître décalés dans une médaille.
    """
    police = QFont()
    police.setFamilies(POLICES)
    police.setBold(True)
    police.setPixelSize(100)  # taille élevée, réduite ensuite sans arrondi
    # Chiffres modernes : en chiffres anciens, « 11 » ressemble à un II romain.
    police.setFeature(QFont.Tag("lnum"), 1)

    trace = QPainterPath()
    trace.addText(QPointF(0, 0), police, texte)
    cadre = trace.boundingRect()
    echelle = taille / 100
    if largeur_max is not None and cadre.width() * echelle > largeur_max:
        echelle = largeur_max / cadre.width()

    painter.save()
    painter.translate(centre)
    painter.scale(echelle, echelle)
    painter.translate(-cadre.center())
    painter.fillPath(trace, QColor(couleur))
    painter.restore()


## 1.3 -- Illustration d'un pays -----------------------------------------------


def dessiner_illustration(
    painter, zone, fonction_icone, pct_visible=None, seed_masquage=""
):
    """Dessine l'icône d'un pays à la résolution réelle de l'écran.

    La mosaïque des pays partiellement visités est une image : sans cette
    conversion, elle serait floue une fois agrandie.
    """
    # L'échelle verticale ignore l'écrasement horizontal des retournements.
    transformation = painter.deviceTransform()
    echelle = hypot(transformation.m21(), transformation.m22()) or 1.0

    painter.save()
    painter.translate(zone.topLeft())
    painter.scale(1 / echelle, 1 / echelle)
    dessiner_icone_pays(
        painter,
        QRectF(0, 0, zone.width() * echelle, zone.height() * echelle),
        fonction_icone,
        pct_visible=pct_visible,
        seed_masquage=seed_masquage,
    )
    painter.restore()


# 2 -- Éléments de la salle d'honneur ------------------------------------------


## 2.1 -- Mur ------------------------------------------------------------------


def _motif_damas():
    """Fleur stylisée répétée sur la tenture."""
    motif = QPainterPath(QPointF(0, -14))
    motif.cubicTo(5, -8, 5, -3, 0, 1)
    motif.cubicTo(-5, -3, -5, -8, 0, -14)
    for s in (-1, 1):
        motif.moveTo(0, 3)
        motif.cubicTo(s * 9, -7, s * 14, 0, s * 9, 6)
        motif.cubicTo(s * 7, 9, s * 2, 8, 0, 3)
    motif.moveTo(0, 6)
    motif.lineTo(2.5, 11)
    motif.lineTo(0, 16)
    motif.lineTo(-2.5, 11)
    motif.closeSubpath()
    return motif


def dessiner_mur(painter, rect, teintes=TENTURE_BLEUE, motif=MOTIF_BLEU):
    """Tenture à motifs de damas, éclairée par le haut.

    teintes : couleurs du haut, du milieu et du bas du mur.
    """
    painter.fillRect(
        rect,
        degrade(
            rect.topLeft(),
            rect.bottomLeft(),
            (0.0, teintes[0]),
            (0.45, teintes[1]),
            (1.0, teintes[2]),
        ),
    )

    painter.save()
    painter.setClipRect(rect, Qt.ClipOperation.IntersectClip)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(motif)
    fleur = _motif_damas()
    pas_x, pas_y = 38.0, 25.0
    n_x = ceil(rect.width() / 2 / pas_x) + 1
    for j in range(ceil(rect.height() / pas_y) + 1):
        for i in range(-n_x, n_x + 1):
            painter.save()
            painter.translate(
                rect.center().x() + (i + (j % 2) / 2) * pas_x, rect.top() + j * pas_y
            )
            painter.drawPath(fleur)
            painter.restore()
    painter.restore()

    # Lumière chaude au centre, pénombre sur les côtés
    halo = QRadialGradient(
        QPointF(rect.center().x(), rect.top() + rect.height() * 0.3),
        max(rect.width() * 0.5, rect.height() * 0.8),
    )
    halo.setColorAt(0.0, QColor(255, 226, 165, 70))
    halo.setColorAt(0.55, QColor(255, 226, 165, 12))
    halo.setColorAt(1.0, QColor(6, 10, 30, 90))
    painter.fillRect(rect, halo)


def _dessiner_corniche(painter, rect):
    """Corniche dorée et ses denticules, en haut du mur."""
    bandeau = QRectF(rect.left(), rect.top(), rect.width(), 8)
    painter.fillRect(bandeau, degrade_or(bandeau))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(OR)
    n = ceil(rect.width() / 2 / 8)
    for i in range(-n, n + 1):
        painter.drawRect(
            QRectF(rect.center().x() + i * 8 - 2.2, rect.top() + 8, 4.4, 4)
        )
    ombre = QRectF(rect.left(), rect.top() + 12, rect.width(), 10)
    painter.fillRect(
        ombre,
        degrade(
            ombre.topLeft(),
            ombre.bottomLeft(),
            (0.0, QColor(0, 0, 0, 75)),
            (1.0, QColor(0, 0, 0, 0)),
        ),
    )


## 2.2 -- Parquet --------------------------------------------------------------


def _dessiner_parquet(painter, rect):
    """Parquet ciré : lames fuyant vers le centre et reflet du mur."""
    painter.save()
    painter.setClipRect(rect, Qt.ClipOperation.IntersectClip)
    painter.fillRect(
        rect,
        degrade(rect.topLeft(), rect.bottomLeft(), (0.0, "#6B4326"), (1.0, "#A8713F")),
    )

    # Lames : elles s'écartent en approchant du spectateur.
    alea = Random(42)
    centre, haut, h = rect.center().x(), rect.top(), rect.height()
    ouverture = 1.7
    n = ceil(rect.width() / 2 / 26) + 1
    joint = QPen(QColor(50, 27, 12, 120), 0.8)
    for i in range(-n, n + 1):
        x1, x2 = centre + i * 26, centre + (i + 1) * 26
        b1, b2 = centre + i * 26 * ouverture, centre + (i + 1) * 26 * ouverture
        painter.setPen(joint)
        painter.setBrush(
            QColor(255, 214, 150, alea.randint(0, 26))
            if alea.random() < 0.5
            else QColor(40, 18, 4, alea.randint(0, 34))
        )
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(x1, haut),
                    QPointF(x2, haut),
                    QPointF(b2, haut + h),
                    QPointF(b1, haut + h),
                ]
            )
        )
        # Raccord entre deux lames, à une hauteur propre à chaque rangée
        t = alea.uniform(0.2, 0.85)
        painter.drawLine(
            QPointF(x1 + (b1 - x1) * t, haut + h * t),
            QPointF(x2 + (b2 - x2) * t, haut + h * t),
        )

    reflet = QRadialGradient(QPointF(centre, haut), rect.width() * 0.42)
    reflet.setColorAt(0.0, QColor(255, 232, 180, 80))
    reflet.setColorAt(1.0, QColor(255, 232, 180, 0))
    painter.fillRect(rect, reflet)
    painter.restore()


def _dessiner_plinthe(painter, rect, y):
    """Plinthe moulurée entre le mur et le parquet."""
    plinthe = QRectF(rect.left(), y - 9, rect.width(), 9)
    painter.fillRect(
        plinthe,
        degrade(
            plinthe.topLeft(), plinthe.bottomLeft(), (0.0, "#22356A"), (1.0, "#111C3D")
        ),
    )
    filet = QRectF(rect.left(), y - 10.5, rect.width(), 2)
    painter.fillRect(filet, degrade_or(filet))
    painter.fillRect(QRectF(rect.left(), y, rect.width(), 3), QColor(0, 0, 0, 70))


## 2.3 -- Accessoires ----------------------------------------------------------


def dessiner_oranger(painter, x, y_base, taille):
    """Oranger en caisse de Versailles, posé sur le parquet."""
    painter.save()
    painter.translate(x, y_base)
    painter.scale(taille / 100, taille / 100)

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(0, 0, 0, 60))
    painter.drawEllipse(QPointF(0, 0), 27, 5)

    # Tronc
    painter.setPen(QPen(QColor("#5B3C22"), 4.5))
    painter.drawLine(QPointF(0, -30), QPointF(0, -52))

    # Feuillage en boule, au contour irrégulier, éclairé en haut à gauche
    centre = QPointF(0, -74)
    alea = Random(7)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#28492A"))
    painter.drawEllipse(centre, 25, 25)
    for i in range(190):
        angle, distance = alea.uniform(0, 360), 26 * alea.random() ** 0.5
        x_f = centre.x() + distance * cos(radians(angle))
        y_f = centre.y() + distance * sin(radians(angle))
        # Les feuilles proches de la lumière sont plus claires.
        ombre = hypot(x_f + 10, y_f - centre.y() + 12) / 42
        teinte = QColor("#8DB565") if alea.random() < 0.25 else QColor("#5F9150")
        painter.setBrush(teinte.darker(round(100 + 95 * min(1.0, ombre))))
        painter.save()
        painter.translate(x_f, y_f)
        painter.rotate(alea.uniform(-60, 60))
        painter.drawEllipse(QPointF(0, 0), 3.6, 1.7)
        painter.restore()

    # Oranges
    for ox, oy in ((-13, -82), (3, -90), (14, -77), (-4, -68), (11, -61), (-17, -65)):
        orange = QRadialGradient(QPointF(ox - 1.2, oy - 1.3), 5)
        orange.setColorAt(0.0, QColor("#FFC867"))
        orange.setColorAt(1.0, QColor("#E17A17"))
        painter.setBrush(orange)
        painter.drawEllipse(QPointF(ox, oy), 3.5, 3.5)

    # Caisse : panneaux ivoire, montants et boules dorés
    caisse = QRectF(-19, -32, 38, 30)
    painter.setPen(QPen(OR_SOMBRE, 0.9))
    painter.setBrush(
        degrade(
            caisse.topLeft(), caisse.topRight(), (0.0, IVOIRE_HAUT), (1.0, "#D9CDB0")
        )
    )
    painter.drawRect(caisse)
    painter.setPen(QPen(OR, 1))
    painter.drawLine(caisse.topLeft(), caisse.bottomRight())
    painter.drawLine(caisse.topRight(), caisse.bottomLeft())
    painter.setPen(QPen(OR_SOMBRE, 0.6))
    painter.setBrush(OR)
    for s in (-1, 1):
        painter.drawRect(QRectF(s * 19 - 2.2, -34, 4.4, 34))
        painter.drawEllipse(QPointF(s * 19, -37), 3.2, 3.2)
    painter.restore()


def dessiner_cordon(painter, rect, y=338, ecart=118.0):
    """Potelets dorés reliés par un cordon de velours, devant les tableaux."""
    n = int((rect.width() / 2 - 14 - ecart / 2) // ecart) + 1
    positions = [CENTRE_X + (i + 0.5) * ecart for i in range(-n, n)]
    haut = y - 33

    painter.save()
    painter.setBrush(Qt.BrushStyle.NoBrush)

    # Le cordon part des bords de la salle et passe d'un potelet à l'autre.
    points = [positions[0] - ecart, *positions, positions[-1] + ecart]
    for couleur, epaisseur, decalage in (
        (QColor(0, 0, 0, 55), 4.6, 2.2),
        (QColor("#7A1428"), 4.6, 0),
        (QColor("#C24A5E"), 1.3, -1.1),
    ):
        painter.setPen(
            QPen(couleur, epaisseur, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        )
        for x1, x2 in zip(points, points[1:]):
            cordon = QPainterPath(QPointF(x1, haut + 5 + decalage))
            cordon.cubicTo(
                QPointF(x1 + ecart * 0.25, haut + 23 + decalage),
                QPointF(x2 - ecart * 0.25, haut + 23 + decalage),
                QPointF(x2, haut + 5 + decalage),
            )
            painter.drawPath(cordon)

    for x in positions:
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(0, 0, 0, 70))
        painter.drawEllipse(QPointF(x + 1.5, y + 1.5), 10, 3)

        fut = QRectF(x - 1.9, haut + 2, 3.8, y - haut - 3)
        painter.setPen(QPen(OR_SOMBRE, 0.5))
        painter.setBrush(
            degrade(
                fut.topLeft(),
                fut.topRight(),
                (0.0, OR_SOMBRE),
                (0.35, "#FFF1C2"),
                (1.0, OR_SOMBRE),
            )
        )
        painter.drawRect(fut)
        socle = QRectF(x - 8.5, y - 3.5, 17, 5)
        painter.setBrush(degrade_or(socle))
        painter.drawEllipse(socle)
        boule = QRadialGradient(QPointF(x - 1.3, haut - 1.5), 5)
        boule.setColorAt(0.0, QColor("#FFF6D6"))
        boule.setColorAt(1.0, OR)
        painter.setBrush(boule)
        painter.drawEllipse(QPointF(x, haut), 3.8, 3.8)
    painter.restore()


def dessiner_separateur(painter, y=52):
    """Filet sous le titre : losange central et deux perles."""
    painter.setPen(QPen(OR, 1.1))
    for s in (-1, 1):
        painter.drawLine(QPointF(CENTRE_X + s * 10, y), QPointF(CENTRE_X + s * 90, y))
    painter.setPen(QPen(OR_SOMBRE, 0.6))
    painter.setBrush(OR_CLAIR)
    losange(painter, CENTRE_X, y, 6, 4)
    for s in (-1, 1):
        painter.drawEllipse(QPointF(CENTRE_X + s * 93, y), 2, 2)


# 3 -- Salle d'honneur ---------------------------------------------------------


class SalleHonneur(QWidget):
    """Décor commun au podium et à la galerie des pays entièrement visités.

    Les classes filles dessinent leurs éléments fixes dans _dessiner_decor et
    le reste dans _dessiner_contenu, toujours dans le repère de la toile. Les
    éléments fixes sont conservés dans une image tant que la taille ne change
    pas.
    """

    HAUTEUR_MAX = 275  # hauteur maximale dans l'onglet, à ajuster

    def __init__(self, titre="", parent=None, agrandie=False):
        super().__init__(parent)
        self.titre = str(titre)
        self.agrandie = agrandie

        politique = QSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding if agrandie else QSizePolicy.Policy.Preferred,
        )
        # Dans l'onglet, la hauteur découle de la largeur disponible.
        politique.setHeightForWidth(not agrandie)
        self.setSizePolicy(politique)
        self.setMinimumSize(260, 190)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self._fond = None
        self._images = {}

    # 3.1 -- Dimensions --------------------------------------------------------

    def heightForWidth(self, largeur):
        """Proportions de la toile, puis simple élargissement du décor."""
        return max(190, min(self.HAUTEUR_MAX, round(largeur * HAUTEUR / LARGEUR)))

    def sizeHint(self):
        return QSize(LARGEUR, self.heightForWidth(LARGEUR))

    def _echelle(self):
        return min(self.width() / LARGEUR, self.height() / HAUTEUR)

    def _rect_toile(self):
        """Surface visible, exprimée dans le repère de la toile."""
        echelle = self._echelle()
        rect = QRectF(0, 0, self.width() / echelle, self.height() / echelle)
        rect.moveCenter(QPointF(LARGEUR / 2, HAUTEUR / 2))
        return rect

    def _position_logique(self, position):
        """Convertit une position de la souris dans le repère de la toile."""
        rect = self._rect_toile()
        return rect.topLeft() + QPointF(position) / self._echelle()

    # 3.2 -- Peinture ----------------------------------------------------------

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHints(LISSAGE)
        painter.drawPixmap(0, 0, self._image_fond())
        self._placer_repere(painter)
        self._dessiner_contenu(painter)

    def _placer_repere(self, painter):
        echelle = self._echelle()
        painter.scale(echelle, echelle)
        painter.translate(-self._rect_toile().topLeft())

    def _image_fond(self):
        """Mur, parquet, titre et éléments fixes, à la résolution de l'écran."""
        ratio = self.devicePixelRatioF()
        taille = QSize(ceil(self.width() * ratio), ceil(self.height() * ratio))
        if self._fond is None or self._fond.size() != taille:
            fond = QPixmap(taille)
            fond.setDevicePixelRatio(ratio)
            fond.fill(Qt.GlobalColor.transparent)
            painter = QPainter(fond)
            painter.setRenderHints(LISSAGE)
            self._placer_repere(painter)
            self._dessiner_salle(painter)
            painter.end()
            self._fond = fond
        return self._fond

    def _dessiner_salle(self, painter):
        rect = self._rect_toile().adjusted(1.5, 1.5, -1.5, -1.5)
        contour = QPainterPath()
        contour.addRoundedRect(rect, 9, 9)

        painter.save()
        painter.setClipPath(contour)
        dessiner_mur(painter, QRectF(rect.left(), rect.top(), rect.width(), Y_SOL))
        _dessiner_corniche(painter, rect)
        _dessiner_parquet(
            painter, QRectF(rect.left(), Y_SOL, rect.width(), rect.bottom() - Y_SOL)
        )
        _dessiner_plinthe(painter, rect, Y_SOL)
        self._dessiner_decor(painter, rect)
        ecrire(painter, QRectF(30, 17, 420, 30), self.titre, 23, OR_CLAIR)
        dessiner_separateur(painter)
        painter.restore()

        # Encadrement doré de la salle
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(OR_SOMBRE, 3))
        painter.drawPath(contour)
        painter.setPen(QPen(OR_CLAIR, 1))
        painter.drawPath(contour)

    def _dessiner_decor(self, painter, rect):
        """Éléments fixes propres à la classe fille."""

    def _dessiner_contenu(self, painter):
        """Éléments animés propres à la classe fille."""

    # 3.3 -- Tableaux ----------------------------------------------------------

    def _image_tableau(self, tableau, largeur, hauteur, afficher_rang):
        """Image d'un tableau : les icônes sont trop lentes à redessiner."""
        echelle = self._echelle() * self.devicePixelRatioF()
        taille = QSize(ceil(largeur * echelle), ceil(hauteur * echelle))
        image = self._images.get(id(tableau))
        if image is None or image.size() != taille:
            image = QPixmap(taille)
            image.fill(Qt.GlobalColor.transparent)
            painter = QPainter(image)
            tableau.dessiner_dans(
                painter, QRectF(image.rect()), afficher_rang=afficher_rang
            )
            painter.end()
            self._images[id(tableau)] = image
        return image


# 4 -- Panneau des autres pays -------------------------------------------------


class PanneauAutresPays(QWidget):
    """Panneau clair et titré qui regroupe les pays hors podium ou galerie."""

    HAUTEUR_TITRE = 40
    MARGE = 12

    def __init__(self, titre="", parent=None):
        super().__init__(parent)
        self.titre = str(titre)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.grille = QGridLayout(self)
        self.grille.setContentsMargins(
            self.MARGE, self.HAUTEUR_TITRE, self.MARGE, self.MARGE
        )
        self.grille.setSpacing(8)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHints(LISSAGE)
        w, h = float(self.width()), float(self.height())

        painter.setPen(QPen(QColor("#DDD0B3"), 1))
        painter.setBrush(QColor("#F1EADA"))
        painter.drawRoundedRect(QRectF(0.5, 0.5, w - 1, h - 1), 9, 9)

        # Titre centré entre deux filets qui s'estompent vers les bords
        y = self.HAUTEUR_TITRE / 2
        rect = QRectF(w * 0.2, 0, w * 0.6, self.HAUTEUR_TITRE)
        ecrire(painter, rect, self.titre, 18, BLEU, minimum=11)
        demi = QFontMetricsF(painter.font()).horizontalAdvance(self.titre) / 2
        demi = min(demi, rect.width() / 2) + 12
        for s in (-1, 1):
            debut, fin = QPointF(w / 2 + s * demi, y), QPointF(
                w / 2 + s * (w / 2 - self.MARGE), y
            )
            filet = degrade(debut, fin, (0.0, OR), (1.0, _QColor_avec_alpha(OR, 0)))
            painter.setPen(QPen(filet, 1.2))
            painter.drawLine(debut, fin)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(OR)
            losange(painter, debut.x(), y, 3.6, 2.6)
