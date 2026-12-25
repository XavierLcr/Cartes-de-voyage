################################################################################
# Projet de cartes de voyage
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_2
# Onglet 4.2.2 – Partie classement des pays visités
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from functools import lru_cache
from hashlib import sha256
from math import cos, radians
from random import Random

from PyQt6.QtCore import Qt, QRectF, QPointF, QVariantAnimation, QEasingCurve, QTimer
from PyQt6.QtWidgets import QWidget, QSizePolicy, QDialog, QVBoxLayout, QApplication
from PyQt6.QtGui import (
    QPainter,
    QColor,
    QFont,
    QFontMetricsF,
    QLinearGradient,
    QPainterPath,
    QPen,
    QImage,
)

# Même palette que le podium, en version sobre.
OR = QColor("#C9A24B")
OR_SOMBRE = QColor("#8C6A24")
PAPIER_HAUT = QColor("#FFFEFA")
PAPIER_BAS = QColor("#F6EFDD")
ENCRE = QColor("#343A3A")  # gris anthracite
BORD = OR
PISTE = QColor("#E7DDC6")
POLICES = ["Cormorant Garamond", "Palatino Linotype", "Georgia"]

# Grille de masquage : 50 x 50 = 2 500 cases (0,04 point de pourcentage par case).
TAILLE_GRILLE_MASQUAGE = 50
NOMBRE_CASES_MASQUAGE = TAILLE_GRILLE_MASQUAGE**2


def _police(taille, gras=False):
    police = QFont()
    police.setFamilies(POLICES)
    police.setPixelSize(max(6, int(taille)))
    police.setBold(gras)
    return police


def _boiserie(rect, r):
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


def _texte(painter, rect, texte, taille, couleur, gras=False, minimum=7):
    """Texte centré dans rect : réduit, puis passé sur plusieurs lignes."""
    options = Qt.AlignmentFlag.AlignCenter.value | Qt.TextFlag.TextWordWrap.value
    taille = int(taille)
    while True:
        police = _police(taille, gras)
        occupe = QFontMetricsF(police).boundingRect(rect, options, texte)
        if (
            occupe.width() <= rect.width() and occupe.height() <= rect.height()
        ) or taille <= minimum:
            break
        taille -= 1
    painter.setFont(police)
    painter.setPen(couleur)
    painter.drawText(rect, options, texte)


def _fond_papier(painter, rect, rayon):
    """Papier ivoire dans un filet beige discret."""
    degrade = QLinearGradient(rect.topLeft(), rect.bottomLeft())
    degrade.setColorAt(0, PAPIER_HAUT)
    degrade.setColorAt(1, PAPIER_BAS)
    painter.setPen(QPen(BORD, max(1.0, min(rect.width(), rect.height()) * 0.012)))
    painter.setBrush(degrade)
    painter.drawPath(_boiserie(rect, rayon))


@lru_cache(maxsize=128)
def _creer_icone_partielle(
    fonction_icone,
    taille_px: int,
    nombre_cases_visibles: int,
    seed_pays: str,
):
    """Rasterise l'icône puis masque les cases non visitées d'une grille 50 x 50.

    La permutation des cases est déterministe : le nom du pays sert de graine.
    À mesure que pct augmente, les cases déjà révélées restent visibles.
    Les cases masquées deviennent totalement transparentes et laissent donc
    apparaître le fond ivoire de la toile.
    """
    image = QImage(
        taille_px,
        taille_px,
        QImage.Format.Format_ARGB32,
    )
    image.fill(Qt.GlobalColor.transparent)

    rendu = QPainter(image)
    rendu.setRenderHints(
        QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform
    )
    # Reprend les attributs de départ du painter de la toile : certaines
    # fonctions d'icône peuvent s'appuyer sur le pinceau ou le fond courant.
    rendu.setPen(QPen(BORD, max(0.6, taille_px * 0.005)))
    rendu.setBrush(QColor("#FBF8F0"))
    try:
        fonction_icone(
            rendu,
            QPointF(taille_px / 2.0, taille_px / 2.0),
            taille_px * 0.98,
        )
    finally:
        rendu.end()

    nombre_cases_visibles = max(
        0, min(int(nombre_cases_visibles), NOMBRE_CASES_MASQUAGE)
    )
    if nombre_cases_visibles >= NOMBRE_CASES_MASQUAGE:
        return image

    # Python hash() varie d'un lancement à l'autre : SHA-256 garantit une
    # graine stable entre les sessions pour un même nom de pays.
    graine = int.from_bytes(
        sha256(str(seed_pays).strip().casefold().encode("utf-8")).digest()[:8],
        byteorder="big",
    )
    ordre_cases = list(range(NOMBRE_CASES_MASQUAGE))
    Random(graine).shuffle(ordre_cases)
    cases_visibles = set(ordre_cases[:nombre_cases_visibles])

    # Efface les cases non visitées avec CompositionMode_Clear : contrairement
    # à un voile, le dessin disparaît réellement et le papier reste visible.
    effaceur = QPainter(image)
    effaceur.setCompositionMode(QPainter.CompositionMode.CompositionMode_Clear)
    effaceur.setRenderHint(QPainter.RenderHint.Antialiasing, False)

    for indice_case in range(NOMBRE_CASES_MASQUAGE):
        if indice_case in cases_visibles:
            continue

        ligne, colonne = divmod(indice_case, TAILLE_GRILLE_MASQUAGE)
        x0 = colonne * taille_px // TAILLE_GRILLE_MASQUAGE
        x1 = (colonne + 1) * taille_px // TAILLE_GRILLE_MASQUAGE
        y0 = ligne * taille_px // TAILLE_GRILLE_MASQUAGE
        y1 = (ligne + 1) * taille_px // TAILLE_GRILLE_MASQUAGE
        effaceur.fillRect(
            QRectF(x0, y0, x1 - x0, y1 - y0),
            QColor(0, 0, 0, 0),
        )

    effaceur.end()
    return image


def _dessiner_toile(
    painter,
    rect,
    fonction_icone,
    pct_visible=None,
    seed_masquage="",
):
    """Cadre doré carré + illustration, coupée aux bords de la toile.

    pct_visible permet de rendre transparente la partie non visitée du dessin.
    """
    cote = rect.width()
    painter.setPen(QPen(BORD, max(1.0, cote * 0.012)))
    painter.setBrush(PAPIER_HAUT)
    painter.drawRoundedRect(rect, cote * 0.03, cote * 0.03)

    toile = rect.adjusted(cote * 0.04, cote * 0.04, -cote * 0.04, -cote * 0.04)
    painter.setPen(QPen(BORD, max(0.6, cote * 0.005)))
    painter.setBrush(QColor("#FBF8F0"))
    painter.drawRect(toile)

    if fonction_icone is None:
        return

    painter.save()
    try:
        chemin = QPainterPath()
        chemin.addRect(toile)
        painter.setClipPath(chemin)

        if pct_visible is None or float(pct_visible) >= 1.0:
            # Mode classique : dessin vectoriel direct, sans rasterisation.
            fonction_icone(
                painter, toile.center(), min(toile.width(), toile.height()) * 0.98
            )
        else:
            # Une image mise en cache évite de recalculer le masque à chaque frame
            # de l'animation de retournement.
            taille_px = max(1, round(min(toile.width(), toile.height())))
            nombre_cases_visibles = round(
                max(0.0, min(float(pct_visible), 1.0)) * NOMBRE_CASES_MASQUAGE
            )
            image = _creer_icone_partielle(
                fonction_icone,
                taille_px,
                nombre_cases_visibles,
                str(seed_masquage),
            )
            painter.drawImage(toile, image)
    except Exception:
        pass
    finally:
        painter.restore()


# 1 -- Fenêtre d'affichage agrandi de l'illustration ---------------------------


class FenetreIllustrationPays(QDialog):
    """Fenêtre indépendante affichant l'illustration d'un pays en grand."""

    def __init__(
        self,
        nom_pays: str,
        fonction_icone,
        parent=None,
        pct_visible=None,
        seed_masquage: str = "",
    ):
        super().__init__(parent)
        self.nom_pays = nom_pays
        self.fonction_icone = fonction_icone
        self.pct_visible = pct_visible
        self.seed_masquage = str(seed_masquage)

        self.setWindowTitle(f"Illustration — {nom_pays}")
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.WindowCloseButtonHint
            | Qt.WindowType.WindowMinMaxButtonsHint
        )
        self.setMinimumSize(500, 500)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(0)
        self.illustration = QWidgetIllustration(
            nom_pays,
            fonction_icone,
            self,
            pct_visible=pct_visible,
            seed_masquage=self.seed_masquage,
        )
        layout.addWidget(self.illustration)


# 1.1 -- Widget de dessin de la grande illustration ----------------------------


class QWidgetIllustration(QWidget):
    """Dessine l'illustration agrandie dans un cadre carré."""

    def __init__(
        self,
        nom_pays,
        fonction_icone,
        parent=None,
        pct_visible=None,
        seed_masquage: str = "",
    ):
        super().__init__(parent)
        self.nom_pays = nom_pays
        self.fonction_icone = fonction_icone
        self.pct_visible = pct_visible
        self.seed_masquage = str(seed_masquage)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHints(
            QPainter.RenderHint.Antialiasing
            | QPainter.RenderHint.TextAntialiasing
            | QPainter.RenderHint.SmoothPixmapTransform
        )
        w, h = float(self.width()), float(self.height())
        fond = QLinearGradient(0, 0, 0, h)
        fond.setColorAt(0, PAPIER_HAUT)
        fond.setColorAt(1, PAPIER_BAS)
        painter.fillRect(self.rect(), fond)

        marge = min(w, h) * 0.045
        hauteur_nom = min(h * 0.12, 100)
        taille = max(10.0, min(w - 2 * marge, h - 2 * marge - hauteur_nom))
        cadre = QRectF((w - taille) / 2, (h - hauteur_nom - taille) / 2, taille, taille)
        _dessiner_toile(
            painter,
            cadre,
            self.fonction_icone,
            pct_visible=self.pct_visible,
            seed_masquage=self.seed_masquage,
        )

        _texte(
            painter,
            QRectF(
                marge,
                cadre.bottom() + hauteur_nom * 0.1,
                w - 2 * marge,
                hauteur_nom * 0.8,
            ),
            self.nom_pays,
            min(w, h) * 0.05,
            ENCRE,
            gras=True,
            minimum=10,
        )


# 2 -- Carte d'un pays du classement -------------------------------------------


class CarteClassementPays(QWidget):
    """Carte compacte pour une ligne du classement (hors podium).

    Face avant : rang, nom, pourcentage et fine barre de progression.
    Face arrière : illustration et nom du pays. Si masquer_partie_non_visitee
    est activé, seule la proportion visitée de l'illustration reste visible,
    sous forme d'une mosaïque aléatoire de 50 x 50 cases propre au pays.

    Survol : retournement vers l'illustration. Clic : verrouillage, puis
    retour automatique après duree_affichage_icone secondes. Double-clic :
    illustration en grand.
    """

    def __init__(
        self,
        classement: str,
        nom_pays: str,
        pct: float,
        pct_label: str,
        parent=None,
        fonction_icone=None,
        autoriser_rotation: bool = True,
        duree_affichage_icone: float | None = 5.0,
        masquer_partie_non_visitee: bool = False,
    ) -> None:
        super().__init__(parent)

        self.classement = str(classement)
        self.nom_pays = str(nom_pays)
        self.pct_label = str(pct_label)
        self.fonction_icone = fonction_icone
        self.autoriser_rotation = bool(
            autoriser_rotation and fonction_icone is not None
        )
        self.duree_affichage_icone = duree_affichage_icone
        self.masquer_partie_non_visitee = bool(masquer_partie_non_visitee)
        # Le nom du pays sert de graine : la mosaïque reste identique entre
        # les rafraîchissements, les cartes et la fenêtre agrandie.
        self._seed_masquage = self.nom_pays

        self._angle_rotation = 0.0
        self._retour_verrouille = False
        self._pct_valeur = max(min(float(pct), 1.0), 0.0)
        self._fenetre_illustration = None

        self.setMinimumSize(80, 95)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        if self.autoriser_rotation:
            self.setCursor(Qt.CursorShape.PointingHandCursor)

        self._animation_rotation = QVariantAnimation(self)
        self._animation_rotation.setDuration(400)
        self._animation_rotation.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self._animation_rotation.valueChanged.connect(self._actualiser_angle)

        self._minuteur_retour = QTimer(self)
        self._minuteur_retour.setSingleShot(True)
        self._minuteur_retour.timeout.connect(self._retourner_face_avant)

        # Le simple clic est différé pour le distinguer du double-clic.
        self._minuteur_clic = QTimer(self)
        self._minuteur_clic.setSingleShot(True)
        self._minuteur_clic.setInterval(QApplication.doubleClickInterval())
        self._minuteur_clic.timeout.connect(self._traiter_clic_simple)

    # 2.1 -- Animation --------------------------------------------------------

    def _actualiser_angle(self, valeur):
        if valeur is not None:
            self._angle_rotation = float(valeur)
            self.update()

    def _animer_rotation(self, angle_cible: float):
        # Repart de l'angle affiché : aucun saut si l'on bouge en cours de route.
        self._animation_rotation.stop()
        self._animation_rotation.setStartValue(self._angle_rotation)
        self._animation_rotation.setEndValue(float(angle_cible))
        self._animation_rotation.start()

    def _retourner_face_avant(self):
        self._retour_verrouille = False
        self._animer_rotation(0)

    def _demarrer_minuteur_retour(self):
        self._minuteur_retour.stop()
        if self.duree_affichage_icone is not None:
            self._minuteur_retour.start(max(0, int(self.duree_affichage_icone * 1000)))

    # 2.2 -- Souris -----------------------------------------------------------

    def enterEvent(self, event):
        if self.autoriser_rotation and not self._retour_verrouille:
            self._animer_rotation(180)
        super().enterEvent(event)

    def leaveEvent(self, event):
        if self.autoriser_rotation and not self._retour_verrouille:
            self._animer_rotation(0)
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if self.autoriser_rotation and event.button() == Qt.MouseButton.LeftButton:
            self._minuteur_clic.start()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        if self.autoriser_rotation and event.button() == Qt.MouseButton.LeftButton:
            self._minuteur_clic.stop()
            self._minuteur_retour.stop()
            self._ouvrir_illustration_agrandie()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def _traiter_clic_simple(self):
        self._retour_verrouille = not self._retour_verrouille
        if self._retour_verrouille:
            self._animer_rotation(180)
            self._demarrer_minuteur_retour()
        else:
            self._minuteur_retour.stop()
            self._animer_rotation(0)

    def _ouvrir_illustration_agrandie(self):
        self._retour_verrouille = True
        self._animer_rotation(180)

        if (
            self._fenetre_illustration is not None
            and self._fenetre_illustration.isVisible()
        ):
            self._fenetre_illustration.raise_()
            self._fenetre_illustration.activateWindow()
            return

        self._fenetre_illustration = FenetreIllustrationPays(
            self.nom_pays,
            self.fonction_icone,
            parent=self.window(),
            pct_visible=(self._pct_valeur if self.masquer_partie_non_visitee else None),
            seed_masquage=self._seed_masquage,
        )
        self._fenetre_illustration.finished.connect(
            lambda _: setattr(self, "_fenetre_illustration", None)
        )
        self._fenetre_illustration.show()

    # 2.3 -- Dessin -----------------------------------------------------------

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHints(
            QPainter.RenderHint.Antialiasing
            | QPainter.RenderHint.TextAntialiasing
            | QPainter.RenderHint.SmoothPixmapTransform
        )
        w, h = float(self.width()), float(self.height())

        # Largeur réduite autour du centre : effet de retournement.
        painter.translate(w / 2, h / 2)
        painter.scale(max(0.015, abs(cos(radians(self._angle_rotation)))), 1)
        painter.translate(-w / 2, -h / 2)

        if self._angle_rotation < 90:
            self._dessiner_face_avant(painter, w, h)
        else:
            self._dessiner_face_arriere(painter, w, h)

    def _dessiner_face_avant(self, painter, w, h):
        cote = min(w, h)
        _fond_papier(painter, QRectF(2, 2, w - 4, h - 4), min(10.0, cote * 0.09))

        # Rang : anneau doré, chiffre doré foncé.
        r = min(w * 0.18, h * 0.155)
        centre = QPointF(w / 2, h * 0.22)
        rect_rang = QRectF(centre.x() - r, centre.y() - r, 2 * r, 2 * r)
        painter.setPen(QPen(OR, max(1.0, r * 0.09)))
        painter.setBrush(PAPIER_HAUT)
        painter.drawEllipse(rect_rang)
        _texte(
            painter,
            rect_rang.adjusted(r * 0.15, r * 0.15, -r * 0.15, -r * 0.15),
            self.classement,
            r * 1.25,
            OR_SOMBRE,
            gras=True,
        )

        # Nom, sur plusieurs lignes si besoin.
        _texte(
            painter,
            QRectF(w * 0.06, h * 0.40, w * 0.88, h * 0.26),
            self.nom_pays,
            cote * 0.135,
            ENCRE,
            gras=True,
        )

        # Filet doré avec point central.
        y = h * 0.69
        painter.setPen(QPen(BORD, max(0.8, cote * 0.008)))
        painter.drawLine(QPointF(w * 0.29, y), QPointF(w * 0.71, y))
        painter.setBrush(OR)
        painter.drawEllipse(
            QPointF(w / 2, y), max(1.2, cote * 0.015), max(1.2, cote * 0.015)
        )

        # Pourcentage.
        _texte(
            painter,
            QRectF(w * 0.06, h * 0.71, w * 0.88, h * 0.16),
            self.pct_label,
            cote * 0.175,
            ENCRE,
            gras=True,
        )

        # Barre de progression fine.
        largeur = w * 0.66
        epaisseur = max(2.8, h * 0.026)
        barre = QRectF((w - largeur) / 2, h * 0.9, largeur, epaisseur)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(PISTE)
        painter.drawRoundedRect(barre, epaisseur / 2, epaisseur / 2)
        remplie = largeur * self._pct_valeur
        if remplie > 0:
            painter.setBrush(OR)
            painter.drawRoundedRect(
                QRectF(barre.left(), barre.top(), max(epaisseur, remplie), epaisseur),
                epaisseur / 2,
                epaisseur / 2,
            )

    def _dessiner_face_arriere(self, painter, w, h):
        cote = min(w, h)
        _fond_papier(painter, QRectF(2, 2, w - 4, h - 4), min(10.0, cote * 0.09))

        taille = min(w * 0.84, h * 0.72)
        cadre = QRectF((w - taille) / 2, h * 0.07, taille, taille)
        _dessiner_toile(
            painter,
            cadre,
            self.fonction_icone,
            pct_visible=(self._pct_valeur if self.masquer_partie_non_visitee else None),
            seed_masquage=self._seed_masquage,
        )

        _texte(
            painter,
            QRectF(
                w * 0.08,
                cadre.bottom() + h * 0.02,
                w * 0.84,
                h - cadre.bottom() - h * 0.06,
            ),
            self.nom_pays,
            cote * 0.125,
            ENCRE,
            gras=True,
        )
