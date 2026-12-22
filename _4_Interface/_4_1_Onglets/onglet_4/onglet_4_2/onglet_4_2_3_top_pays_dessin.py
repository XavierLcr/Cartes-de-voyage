################################################################################
# Projet de cartes de voyage
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_2
# Onglet 4.2.3 – Dessin réutilisable des tableaux de pays
################################################################################


# 0 -- Initialisation ----------------------------------------------------------

from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import (
    QPainter,
    QColor,
    QFont,
    QFontMetricsF,
    QPen,
    QPixmap,
    QPainterPath,
    QLinearGradient,
)

try:
    from _4_Interface._4_4_Icones_pays._4_4_000_charger_icone_pays import (
        charger_icone_pays,
    )
except ImportError:  # sans module d'icônes : drapeau, puis initiales
    charger_icone_pays = None

# Le tableau est dessiné dans un repère fixe de 144 x 204, puis mis à
# l'échelle pour tenir dans le rectangle demandé, sans jamais se déformer.
LARGEUR, HAUTEUR = 144.0, 204.0

OR = QColor("#C9A24B")
OR_CLAIR = QColor("#F3DC9A")
OR_SOMBRE = QColor("#8C6A24")
PAPIER_HAUT = QColor("#FFFEFA")
PAPIER_BAS = QColor("#F6EFDD")
BLEU = QColor("#24386B")
CHIFFRES = {1: "I", 2: "II", 3: "III"}
ANNEAUX = {  # liseré du médaillon : (clair, foncé)
    1: (QColor("#FFE9A8"), QColor("#C9A24B")),
    2: (QColor("#F4F6F7"), QColor("#9AA5AC")),
    3: (QColor("#F6D3C3"), QColor("#C0806B")),
}
ANNEAU_DEFAUT = (OR_CLAIR, OR)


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


# 1 -- Classe de dessin --------------------------------------------------------


class TableauPays:
    """Dessine un tableau de pays dans le rectangle fourni.

    Cette classe n'hérite pas de QWidget : elle sert au podium comme à une
    éventuelle galerie. L'illustration est cherchée dans cet ordre :
        1. fonction d'icône de charger_icone_pays(nom_pays) ;
        2. drapeau PNG fourni ;
        3. initiales du pays.

    Les ressources sont préparées dans __init__, jamais pendant la peinture.
    """

    def __init__(self, pays, rang=None, chemin_drapeau=None):
        self.pays = dict(pays or {})
        self.nom = str(self.pays.get("nom_pays") or "Pays inconnu")
        self.rang = rang
        self.pourcentage = self._nombre(self.pays.get("pct_superficie_pays"))
        self.pourcentage_label = str(
            self.pays.get("pct_superficie_pays_label")
            or f"{self.pourcentage:g} %".replace(".", ",")
        )

        self.fonction_icone = None
        if charger_icone_pays is not None:
            try:
                self.fonction_icone = charger_icone_pays(self.pays.get("nom_pays", ""))
            except Exception:
                self.fonction_icone = None

        chemin = chemin_drapeau or self.pays.get("chemin_drapeau")
        self.chemin_drapeau = str(chemin) if chemin else None
        self.pixmap_drapeau = (
            QPixmap(self.chemin_drapeau) if self.chemin_drapeau else QPixmap()
        )

    # -- API de dessin ----------------------------------------------------

    def dessiner_dans(self, painter, rect, afficher_rang=True, alpha=1.0):
        """Dessine le tableau dans rect ; l'état du painter est préservé."""
        rect = QRectF(rect)
        if rect.width() < 8 or rect.height() < 8:
            return

        painter.save()
        try:
            painter.setRenderHints(
                QPainter.RenderHint.Antialiasing
                | QPainter.RenderHint.TextAntialiasing
                | QPainter.RenderHint.SmoothPixmapTransform
            )
            painter.setOpacity(painter.opacity() * max(0.0, min(1.0, alpha)))

            echelle = min(rect.width() / LARGEUR, rect.height() / HAUTEUR)
            painter.translate(rect.center())
            painter.scale(echelle, echelle)
            painter.translate(-LARGEUR / 2, -HAUTEUR / 2)

            self._dessiner_cadre(painter)
            self._dessiner_nom(painter, QRectF(22, 22, 100, 48))
            self._dessiner_medaillon(painter, QPointF(72, 121), 45)
            if afficher_rang and self.rang is not None:
                self._dessiner_rang(painter)
        finally:
            painter.restore()

    # -- Cadre et ornements -----------------------------------------------

    def _dessiner_cadre(self, painter):
        # Ombre légère, puis papier ivoire dans un double filet doré.
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(80, 60, 20, 28))
        painter.drawPath(_boiserie(QRectF(3, 4.5, 140, 200), 10))

        papier = QLinearGradient(0, 0, 0, HAUTEUR)
        papier.setColorAt(0, PAPIER_HAUT)
        papier.setColorAt(1, PAPIER_BAS)
        painter.setPen(QPen(OR, 1.5))
        painter.setBrush(papier)
        painter.drawPath(_boiserie(QRectF(2, 2, 140, 200), 10))
        painter.setPen(QPen(OR, 0.6))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(_boiserie(QRectF(7, 7, 130, 190), 8))

        for x, sx in ((2, 1), (142, -1)):
            for y, sy in ((2, 1), (202, -1)):
                painter.save()
                painter.translate(x, y)
                painter.scale(sx, sy)
                self._dessiner_dorure(painter)
                painter.restore()

    @staticmethod
    def _dessiner_dorure(painter):
        """Petite volute et palmette d'angle (angle haut gauche)."""
        volute = QPainterPath(QPointF(8, 8))
        volute.cubicTo(13, 5, 18, 5, 23, 7.5)
        volute.cubicTo(26, 9.5, 24.5, 13, 21.5, 11)
        volute.moveTo(8, 8)
        volute.cubicTo(5, 13, 5, 18, 7.5, 23)
        volute.cubicTo(9.5, 26, 13, 24.5, 11, 21.5)
        painter.setPen(QPen(OR, 1.1, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(volute)

        painter.setPen(QPen(OR_SOMBRE, 0.4))
        painter.setBrush(OR_CLAIR)
        for angle, longueur in ((12, 6.5), (45, 9.5), (78, 6.5)):
            painter.save()
            painter.translate(8, 8)
            painter.rotate(angle)
            painter.drawEllipse(QRectF(1.2, -1.3, longueur, 2.6))
            painter.restore()
        painter.setBrush(OR)
        painter.drawEllipse(QPointF(8, 8), 1.9, 1.9)

    # -- Nom, médaillon, rang ----------------------------------------------

    def _dessiner_nom(self, painter, rect):
        """Nom du pays, sur plusieurs lignes si besoin, centré dans rect."""
        police = QFont()
        police.setFamilies(["Cormorant Garamond", "Palatino Linotype", "Georgia"])
        police.setBold(True)
        options = Qt.AlignmentFlag.AlignCenter.value | Qt.TextFlag.TextWordWrap.value
        for taille in range(17, 8, -1):
            police.setPixelSize(taille)
            occupe = QFontMetricsF(police).boundingRect(rect, options, self.nom)
            if occupe.width() <= rect.width() and occupe.height() <= rect.height():
                break
        painter.setFont(police)
        painter.setPen(BLEU)
        painter.drawText(rect, options, self.nom)

    def _dessiner_medaillon(self, painter, centre, rayon):
        clair, fonce = ANNEAUX.get(self.rang, ANNEAU_DEFAUT)

        # Ombre, puis anneau métallique (dégradé du clair vers le foncé).
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(80, 60, 20, 35))
        painter.drawEllipse(centre + QPointF(0.8, 2.2), rayon, rayon)
        anneau = QLinearGradient(
            centre.x() - rayon,
            centre.y() - rayon,
            centre.x() + rayon,
            centre.y() + rayon,
        )
        anneau.setColorAt(0, clair)
        anneau.setColorAt(0.5, fonce)
        anneau.setColorAt(1, clair)
        painter.setBrush(anneau)
        painter.drawEllipse(centre, rayon, rayon)

        # Fond ivoire, filet doré, puis zone de l'illustration.
        fond = rayon - 4.5
        painter.setBrush(PAPIER_HAUT)
        painter.drawEllipse(centre, fond, fond)
        painter.setPen(QPen(OR, 0.7))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(centre, fond - 2.5, fond - 2.5)

        zone = fond - 4.5
        cercle = QPainterPath()
        cercle.addEllipse(centre, zone, zone)
        painter.save()
        try:
            painter.setClipPath(cercle)
            self._dessiner_illustration(painter, centre, zone)
        finally:
            painter.restore()

    def _dessiner_illustration(self, painter, centre, zone):
        # 1. Icône vectorielle du pays.
        if self.fonction_icone is not None:
            painter.save()
            try:
                self.fonction_icone(painter, centre, zone * 1.5)
                return
            except Exception:
                pass
            finally:
                painter.restore()

        # 2. Drapeau : entier (jamais rogné), avec un fin contour.
        if not self.pixmap_drapeau.isNull():
            pix = self.pixmap_drapeau
            largeur = zone * 1.7
            hauteur = largeur * pix.height() / max(1, pix.width())
            if hauteur > zone * 1.7:
                hauteur = zone * 1.7
                largeur = hauteur * pix.width() / max(1, pix.height())
            cible = QRectF(
                centre.x() - largeur / 2, centre.y() - hauteur / 2, largeur, hauteur
            )
            painter.drawPixmap(cible, pix, QRectF(pix.rect()))
            painter.setPen(QPen(QColor(60, 45, 20, 70), 0.6))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(cible)
            return

        # 3. Initiales.
        mots = self.nom.replace("-", " ").split()
        initiales = "".join(m[0] for m in mots[:2]).upper() or "?"
        police = QFont()
        police.setFamilies(["Cormorant Garamond", "Palatino Linotype", "Georgia"])
        police.setBold(True)
        police.setPixelSize(int(zone * 0.9))
        painter.setFont(police)
        painter.setPen(OR_SOMBRE)
        painter.drawText(
            QRectF(centre.x() - zone, centre.y() - zone, 2 * zone, 2 * zone),
            Qt.AlignmentFlag.AlignCenter,
            initiales,
        )

    def _dessiner_rang(self, painter):
        """Chiffre romain entre deux filets dorés, en bas du tableau."""
        painter.setPen(QPen(OR, 0.8))
        for x1, x2 in ((22, 54), (90, 122)):
            painter.drawLine(QPointF(x1, 183), QPointF(x2, 183))
        painter.setBrush(OR)
        for x in (58, 86):
            painter.drawEllipse(QPointF(x, 183), 1.3, 1.3)

        police = QFont()
        police.setFamilies(["Cormorant Garamond", "Palatino Linotype", "Georgia"])
        police.setBold(True)
        police.setPixelSize(20)
        painter.setFont(police)
        painter.setPen(OR_SOMBRE)
        painter.drawText(
            QRectF(54, 168, 36, 30),
            Qt.AlignmentFlag.AlignCenter,
            CHIFFRES.get(self.rang, str(self.rang)),
        )

    @staticmethod
    def _nombre(valeur):
        try:
            return float(valeur or 0)
        except (TypeError, ValueError):
            return 0.0
