################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_2                                #
# Onglet 4.2.3 – Dessin réutilisable des tableaux de pays                       #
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
except ImportError:  # Sans module d'icônes : drapeau, puis initiales.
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
ANNEAUX = {  # Liseré du médaillon : (clair, foncé).
    1: (QColor("#FFE9A8"), QColor("#C9A24B")),
    2: (QColor("#F4F6F7"), QColor("#9AA5AC")),
    3: (QColor("#F6D3C3"), QColor("#C0806B")),
}
ANNEAU_DEFAUT = (OR_CLAIR, OR)

# Géométrie du contenu : le nom est légèrement remonté et l'illustration
# prend place dans un cadre carré à pans coupés, plus généreux qu'un médaillon.
RECT_NOM = QRectF(13, 8, 118, 48)
RECT_CADRE_ILLUSTRATION = QRectF(17, 61, 110, 110)
RECT_ZONE_ILLUSTRATION = QRectF(24, 68, 96, 96)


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

    Cette classe n'hérite pas de QWidget : elle sert aussi bien au podium
    qu'à la galerie. L'illustration est cherchée dans cet ordre :
        1. fonction d'icône de charger_icone_pays(nom_pays) ;
        2. drapeau PNG fourni ;
        3. initiales du pays.

    Les ressources sont préparées dans __init__, jamais pendant la peinture.
    L'illustration est présentée dans un cadre carré doré, sans masque circulaire.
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

        # L'icône est indexée par le nom d'origine du pays, et non par son
        # éventuel nom traduit affiché sur le tableau.
        self.fonction_icone = None
        if charger_icone_pays is not None:
            try:
                self.fonction_icone = charger_icone_pays(self.pays.get("pays", ""))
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

            # Mise à l'échelle uniforme : aucune déformation du tableau.
            echelle = min(
                rect.width() / LARGEUR,
                rect.height() / HAUTEUR,
            )
            painter.translate(rect.center())
            painter.scale(echelle, echelle)
            painter.translate(-LARGEUR / 2, -HAUTEUR / 2)

            self._dessiner_cadre(painter)
            self._dessiner_nom(painter, RECT_NOM)
            self._dessiner_cadre_illustration(painter)

            if afficher_rang and self.rang is not None:
                self._dessiner_rang(painter)

        finally:
            painter.restore()

    # -- Cadre et ornements -----------------------------------------------

    def _dessiner_cadre(self, painter):
        """Dessine le papier ivoire, le double filet et les ornements."""

        # Ombre légère.
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(80, 60, 20, 28))
        painter.drawPath(_boiserie(QRectF(3, 4.5, 140, 200), 10))

        # Fond papier en léger dégradé.
        papier = QLinearGradient(0, 0, 0, HAUTEUR)
        papier.setColorAt(0, PAPIER_HAUT)
        papier.setColorAt(1, PAPIER_BAS)

        painter.setPen(QPen(OR, 1.5))
        painter.setBrush(papier)
        painter.drawPath(_boiserie(QRectF(2, 2, 140, 200), 10))

        # Filet intérieur.
        painter.setPen(QPen(OR, 0.6))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(_boiserie(QRectF(7, 7, 130, 190), 8))

        # Ornements symétriques dans les quatre angles.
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

        painter.setPen(
            QPen(
                OR,
                1.1,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
            )
        )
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

        # Réduit progressivement la taille pour les noms longs.
        for taille in range(17, 8, -1):
            police.setPixelSize(taille)
            occupe = QFontMetricsF(police).boundingRect(
                rect,
                options,
                self.nom,
            )
            if occupe.width() <= rect.width() and occupe.height() <= rect.height():
                break

        painter.setFont(police)
        painter.setPen(BLEU)
        painter.drawText(rect, options, self.nom)

    def _dessiner_cadre_illustration(self, painter):
        """Dessine un cadre carré à pans coupés, avec des dorures."""

        rect = QRectF(RECT_CADRE_ILLUSTRATION)
        zone = QRectF(RECT_ZONE_ILLUSTRATION)
        clair, fonce = ANNEAUX.get(self.rang, ANNEAU_DEFAUT)

        # 1. Ombre légère sous le cadre.
        chemin_exterieur = self._chemin_cadre(rect, coupe=9)
        painter.save()
        painter.translate(0, 1.8)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(80, 60, 20, 34))
        painter.drawPath(chemin_exterieur)
        painter.restore()

        # 2. Large bordure métallique : sa teinte rappelle le rang
        #    (or, argent ou bronze) lorsque le tableau appartient au podium.
        metal = QLinearGradient(
            rect.topLeft(),
            rect.bottomRight(),
        )
        metal.setColorAt(0.0, clair)
        metal.setColorAt(0.48, fonce)
        metal.setColorAt(1.0, clair)

        painter.setPen(QPen(OR_SOMBRE, 0.8))
        painter.setBrush(metal)
        painter.drawPath(chemin_exterieur)

        # 3. Intérieur ivoire, séparé du métal par un filet doré.
        interieur = rect.adjusted(3.5, 3.5, -3.5, -3.5)
        chemin_interieur = self._chemin_cadre(interieur, coupe=6)

        papier = QLinearGradient(
            interieur.topLeft(),
            interieur.bottomLeft(),
        )
        papier.setColorAt(0.0, PAPIER_HAUT)
        papier.setColorAt(1.0, PAPIER_BAS)

        painter.setPen(QPen(OR, 0.65))
        painter.setBrush(papier)
        painter.drawPath(chemin_interieur)

        # 4. Zone de l'illustration. Les pans coupés sont assez discrets
        #    pour ne pas masquer les éléments importants du dessin.
        chemin_image = self._chemin_cadre(zone, coupe=4)

        fond_image = QLinearGradient(
            zone.topLeft(),
            zone.bottomLeft(),
        )
        fond_image.setColorAt(0.0, QColor("#FFFEFA"))
        fond_image.setColorAt(1.0, QColor("#F8F3E8"))

        painter.setPen(QPen(OR_SOMBRE, 0.55))
        painter.setBrush(fond_image)
        painter.drawPath(chemin_image)

        # 5. Dessin dans une zone rectangulaire : contrairement au médaillon,
        #    l'illustration n'est plus rognée en cercle.
        painter.save()
        try:
            painter.setClipPath(chemin_image)
            self._dessiner_illustration(painter, zone)
        finally:
            painter.restore()

        # 6. Petites gravures aux quatre coins du cadre.
        self._dessiner_ornements_cadre(painter, rect)

    @staticmethod
    def _chemin_cadre(rect, coupe=6):
        """Renvoie un rectangle aux quatre coins légèrement coupés."""

        rect = QRectF(rect)
        gauche = rect.left()
        haut = rect.top()
        droite = rect.right()
        bas = rect.bottom()
        coupe = min(coupe, rect.width() / 4, rect.height() / 4)

        chemin = QPainterPath()
        chemin.moveTo(gauche + coupe, haut)
        chemin.lineTo(droite - coupe, haut)
        chemin.lineTo(droite, haut + coupe)
        chemin.lineTo(droite, bas - coupe)
        chemin.lineTo(droite - coupe, bas)
        chemin.lineTo(gauche + coupe, bas)
        chemin.lineTo(gauche, bas - coupe)
        chemin.lineTo(gauche, haut + coupe)
        chemin.closeSubpath()
        return chemin

    @staticmethod
    def _dessiner_ornements_cadre(painter, rect):
        """Ajoute un petit motif gravé, répété symétriquement aux angles."""

        for x, y, sx, sy in (
            (rect.left(), rect.top(), 1, 1),
            (rect.right(), rect.top(), -1, 1),
            (rect.left(), rect.bottom(), 1, -1),
            (rect.right(), rect.bottom(), -1, -1),
        ):
            painter.save()
            painter.translate(x, y)
            painter.scale(sx, sy)

            painter.setPen(
                QPen(
                    OR_SOMBRE,
                    0.65,
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.RoundCap,
                )
            )
            painter.setBrush(Qt.BrushStyle.NoBrush)

            motif = QPainterPath(QPointF(3.5, 10))
            motif.lineTo(3.5, 3.5)
            motif.lineTo(10, 3.5)
            painter.drawPath(motif)

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(OR_CLAIR)
            painter.drawEllipse(QPointF(3.5, 3.5), 1.25, 1.25)

            painter.restore()

    def _dessiner_illustration(self, painter, rect):
        """Dessine l'icône, le drapeau ou les initiales dans la zone carrée."""

        rect = QRectF(rect)
        centre = rect.center()
        cote = min(rect.width(), rect.height())

        # 1. Icône vectorielle du pays.
        if self.fonction_icone is not None:
            painter.save()
            try:
                # La taille transmise est proche de la largeur disponible.
                # Le clip rectangulaire empêche tout débordement visuel.
                taille_icone = cote * 0.92
                self.fonction_icone(
                    painter,
                    centre,
                    taille_icone,
                )
                return
            except Exception:
                # Une icône défaillante ne doit pas empêcher le fallback.
                pass
            finally:
                painter.restore()

        # 2. Drapeau PNG : conserve ses proportions et utilise toute la zone
        #    disponible sans être rogné.
        if not self.pixmap_drapeau.isNull():
            pix = self.pixmap_drapeau
            marge = 5.0
            facteur = min(
                (rect.width() - 2 * marge) / max(1, pix.width()),
                (rect.height() - 2 * marge) / max(1, pix.height()),
            )
            largeur = pix.width() * facteur
            hauteur = pix.height() * facteur

            cible = QRectF(
                centre.x() - largeur / 2,
                centre.y() - hauteur / 2,
                largeur,
                hauteur,
            )

            painter.drawPixmap(
                cible,
                pix,
                QRectF(pix.rect()),
            )
            painter.setPen(QPen(QColor(60, 45, 20, 75), 0.65))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(cible)
            return

        # 3. Initiales du pays : dernier recours.
        mots = self.nom.replace("-", " ").split()
        initiales = "".join(mot[0] for mot in mots[:2]).upper() or "?"

        police = QFont()
        police.setFamilies(["Cormorant Garamond", "Palatino Linotype", "Georgia"])
        police.setBold(True)
        police.setPixelSize(int(cote * 0.56))

        painter.setFont(police)
        painter.setPen(OR_SOMBRE)
        painter.drawText(
            rect,
            Qt.AlignmentFlag.AlignCenter,
            initiales,
        )

    def _dessiner_rang(self, painter):
        """Chiffre romain entre deux filets dorés, en bas du tableau."""

        painter.setPen(QPen(OR, 0.8))
        for x1, x2 in ((22, 54), (90, 122)):
            painter.drawLine(
                QPointF(x1, 183),
                QPointF(x2, 183),
            )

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

    # -- Utilitaires -------------------------------------------------------

    @staticmethod
    def _nombre(valeur):
        try:
            return float(valeur or 0)
        except (TypeError, ValueError):
            return 0.0
