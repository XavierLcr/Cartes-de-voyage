################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_4                                #
# Onglet 4.4.8 – Bloc de marbre                                                #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random
import re
from itertools import combinations

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QFontMetricsF, QPainter, QPainterPath, QPen

from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import _QColor_avec_alpha
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import (
    POLICES,
    degrade,
    degrade_vertical,
    dessiner_laurier,
    dessiner_tache,
    melanger,
    polygone,
    vers_point_fuite,
)


# 1 -- Classe de création d'un bloc de marbre ----------------------------------


class BlocMarbre:
    """
    Représente un piédestal de marbre veiné : socle, dé et corniche.

    Deux lignes de texte peuvent être gravées sur sa face avant. Le bloc n'est
    pas un QWidget : il est directement dessiné dans le QPainter du parent.
    """

    # Profondeur du bloc, en part de la distance au point de fuite
    RECUL = 0.075

    # Moulures, en part de la hauteur
    HAUTEUR_CORNICHE = 0.13
    HAUTEUR_SOCLE = 0.15
    RETRAIT = 0.055

    def __init__(
        self,
        texte: str | None = None,
        sous_texte: str | None = None,
        laurier: bool = False,
        graine: int = 42,
    ):
        """laurier : encadre la seconde ligne de deux rameaux dorés."""

        self.texte = texte
        self.sous_texte = sous_texte
        self.laurier = laurier
        self.graine = graine

    # 1.1 -- Couleurs ----------------------------------------------------------

    @staticmethod
    def _palette(theme) -> dict:
        """Nuances du marbre, un peu plus claires que celles du dallage."""

        claire = theme.couleur("pierre_claire")
        foncee = theme.couleur("pierre_foncee")
        base = melanger(claire, "#FFFFFF", 0.34)

        return {
            "lumiere": melanger(claire, "#FFFFFF", 0.80),
            "clair": melanger(claire, "#FFFFFF", 0.55),
            "base": base,
            "ombre": melanger(base, foncee, 0.42),
            "cote": melanger(base, foncee, 0.78),
            "joint": melanger(foncee, "#2E2A28", 0.30),
            "veine": melanger(foncee, theme.couleur("bleu"), 0.30),
            "encre": melanger("#332C28", foncee, 0.06),
            "ocre": melanger("#8A3420", foncee, 0.04),
            "or": melanger(theme.couleur("dore"), "#7A5416", 0.25),
        }

    # 1.2 -- Géométrie ---------------------------------------------------------

    def point_dessus(self, rect: QRectF, fuite: QPointF, x: float) -> QPointF:
        """Point du dessus du bloc situé à mi-profondeur, au-dessus de x."""

        return vers_point_fuite(QPointF(x, rect.top()), fuite, self.RECUL / 2)

    def _dessiner_boite(
        self, painter: QPainter, rect: QRectF, fuite: QPointF, couleurs: dict
    ) -> None:
        """Dessine un parallélépipède : côté visible, dessus, face avant."""

        def fond(point: QPointF) -> QPointF:
            return vers_point_fuite(point, fuite, self.RECUL)

        hg, hd = rect.topLeft(), rect.topRight()
        bg, bd = rect.bottomLeft(), rect.bottomRight()

        painter.setPen(QPen(couleurs["joint"], 0.7))

        # Côté tourné vers le centre de la scène
        if fuite.x() > rect.right():
            painter.setBrush(couleurs["cote"])
            painter.drawPolygon([hd, fond(hd), fond(bd), bd])
        elif fuite.x() < rect.left():
            # Éclairé de biais : moins sombre que le côté opposé au soleil
            painter.setBrush(melanger(couleurs["cote"], couleurs["base"], 0.35))
            painter.drawPolygon([hg, fond(hg), fond(bg), bg])

        painter.setBrush(
            degrade(
                QPointF(0, fond(hg).y()),
                QPointF(0, hg.y()),
                (0.0, melanger(couleurs["base"], couleurs["lumiere"], 0.35)),
                (1.0, couleurs["lumiere"]),
            )
        )
        painter.drawPolygon([hg, fond(hg), fond(hd), hd])

        painter.setBrush(
            degrade(
                rect.topLeft(),
                rect.bottomRight(),
                (0.0, couleurs["clair"]),
                (0.45, couleurs["base"]),
                (1.0, couleurs["ombre"]),
            )
        )
        painter.drawRect(rect)

        # Arête supérieure polie
        painter.setPen(QPen(couleurs["lumiere"], 0.9))
        painter.drawLine(hg + QPointF(0.8, 0.8), hd + QPointF(-0.8, 0.8))

    # 1.3 -- Veines du marbre --------------------------------------------------

    @staticmethod
    def _creer_veine(rect: QRectF, rng: random.Random) -> QPainterPath:
        """Crée une veine sinueuse qui traverse la face en diagonale."""

        x = rect.left() + rect.width() * rng.uniform(-0.15, 0.75)
        y = rect.top() - 2
        pente = rng.uniform(0.5, 1.5) * rng.choice((-1, 1))
        n = 7
        pas = (rect.height() + 4) / n

        veine = QPainterPath(QPointF(x, y))

        for _ in range(n):
            x_suivant = x + pente * pas + rng.uniform(-0.9, 0.9) * pas
            veine.quadTo(
                QPointF(x + rng.uniform(-0.5, 1.0) * pas * pente, y + pas * 0.6),
                QPointF(x_suivant, y + pas),
            )
            x, y = x_suivant, y + pas

        return veine

    def _dessiner_veines(self, painter: QPainter, rect: QRectF, couleurs: dict) -> None:
        """Dessine des veines fines, chacune entourée d'un halo diffus."""

        rng = random.Random(self.graine)

        painter.save()
        painter.setClipRect(rect)

        # Nuages minéraux
        for _ in range(5):
            dessiner_tache(
                painter,
                QPointF(
                    rng.uniform(rect.left(), rect.right()),
                    rng.uniform(rect.top(), rect.bottom()),
                ),
                rect.height() * rng.uniform(0.35, 0.8),
                rect.height() * rng.uniform(0.15, 0.35),
                _QColor_avec_alpha(
                    couleurs[rng.choice(("veine", "lumiere"))], rng.randint(16, 34)
                ),
            )

        # Une veine n'est qu'un trait : sans pinceau, sinon elle serait remplie
        painter.setBrush(Qt.BrushStyle.NoBrush)

        for i in range(max(3, round(rect.width() / rect.height() * 3))):
            veine = self._creer_veine(rect, rng)
            epaisseur = rng.uniform(0.45, 1.0) if i % 3 else rng.uniform(1.0, 1.5)

            for facteur, alpha in ((4.5, 16), (2.0, 24), (0.7, 62)):
                painter.setPen(
                    QPen(
                        _QColor_avec_alpha(couleurs["veine"], alpha),
                        epaisseur * facteur,
                        Qt.PenStyle.SolidLine,
                        Qt.PenCapStyle.RoundCap,
                        Qt.PenJoinStyle.RoundJoin,
                    )
                )
                painter.drawPath(veine)

        painter.restore()

    # 1.4 -- Textes gravés -----------------------------------------------------

    @staticmethod
    def _police(graisse: QFont.Weight) -> QFont:
        """Police des inscriptions, en grande taille pour des mesures précises."""

        police = QFont()
        police.setFamilies(POLICES)
        police.setWeight(graisse)
        police.setPixelSize(100)
        # Chiffres modernes : en chiffres anciens, « 11 » ressemble à un II romain
        police.setFeature(QFont.Tag("lnum"), 1)

        return police

    @staticmethod
    def _composer(
        texte: str,
        police: QFont,
        largeur: float,
        hauteur: float,
        taille_max: float,
        taille_min: float = 8.0,
        n_lignes_max: int = 3,
    ) -> tuple[list[str], float]:
        """
        Répartit un texte sur une à trois lignes, en gardant la plus grande taille.

        Une ligne supplémentaire n'est utilisée que si elle agrandit nettement
        le texte. Un texte encore trop long est abrégé.
        """

        mesures = QFontMetricsF(police)
        mots = [mot for mot in re.split(r"(?<=[\s-])", texte) if mot]
        choix = ([texte], 0.0)

        for n in range(1, min(n_lignes_max, len(mots)) + 1):
            for coupes in combinations(range(1, len(mots)), n - 1):
                bornes = [0, *coupes, len(mots)]
                lignes = [
                    "".join(mots[a:b]).strip() for a, b in zip(bornes, bornes[1:])
                ]
                plus_longue = max(mesures.horizontalAdvance(li) for li in lignes)
                taille = min(
                    taille_max,
                    100 * largeur / max(1.0, plus_longue),
                    # Une seconde ligne ne doit pas toucher le nombre de voyages
                    hauteur / (1.08 if n == 1 else 1.28 * n),
                )
                gain = 1.0 if n == len(choix[0]) else 1.15
                if taille > choix[1] * gain:
                    choix = (lignes, taille)

        lignes, taille = choix

        if taille >= taille_min:
            return lignes, taille

        # Trop long : lignes remplies l'une après l'autre à la taille minimale,
        # et la dernière abrégée
        place = 100 * largeur / taille_min
        n_lignes = min(n_lignes_max, max(1, int(hauteur / (1.05 * taille_min))))
        lignes = []

        while mots and len(lignes) < n_lignes - 1:
            ligne = mots.pop(0)
            while (
                mots and mesures.horizontalAdvance((ligne + mots[0]).strip()) <= place
            ):
                ligne += mots.pop(0)
            lignes.append(ligne.strip())

        lignes.append("".join(mots).strip())

        return [
            mesures.elidedText(ligne, Qt.TextElideMode.ElideRight, place)
            for ligne in lignes
            if ligne
        ], taille_min

    @staticmethod
    def _graver(
        painter: QPainter,
        lignes: list[str],
        police: QFont,
        taille: float,
        centre: QPointF,
        encre: QColor,
        reflet: QColor,
    ) -> float:
        """
        Grave des lignes centrées et renvoie la largeur de la plus longue.

        Le texte est converti en tracé pour rester net : le creux est sombre et
        son bord inférieur, tourné vers le soleil, accroche la lumière.
        """

        mesures = QFontMetricsF(police)
        echelle = taille / 100
        interligne = 108.0
        trace = QPainterPath()
        largeur_max = 0.0

        # Centrage sur la hauteur des capitales, et non sur la ligne de texte
        y = mesures.capHeight() / 2 - interligne * (len(lignes) - 1) / 2

        for ligne in lignes:
            largeur = mesures.horizontalAdvance(ligne)
            trace.addText(QPointF(-largeur / 2, y), police, ligne)
            largeur_max = max(largeur_max, largeur)
            y += interligne

        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)

        for decalage, couleur in ((0.75, reflet), (0.0, encre)):
            painter.save()
            painter.translate(centre + QPointF(decalage, decalage))
            painter.scale(echelle, echelle)
            painter.fillPath(trace, couleur)
            painter.restore()

        painter.restore()

        return largeur_max * echelle

    def _rect_de(self, rect: QRectF) -> QRectF:
        """Face du dé, entre la corniche et le socle : la partie gravée."""

        h = rect.height()
        retrait = min(rect.width(), h * 1.4) * self.RETRAIT

        return rect.adjusted(
            retrait, h * self.HAUTEUR_CORNICHE, -retrait, -h * self.HAUTEUR_SOCLE
        )

    def _composer_nom(self, zone: QRectF, taille_max: float) -> tuple[list[str], float]:
        """Met en page le nom du pays : ses lignes et leur taille."""

        # Les listes de pays, longues, se lisent mieux en minuscules
        texte = " ".join(str(self.texte or "").split())
        if len(texte) <= 26:
            texte = texte.upper()

        return self._composer(
            texte=texte,
            police=self._police(QFont.Weight.Bold),
            largeur=zone.width(),
            hauteur=zone.height() * (0.60 if self.sous_texte else 0.90),
            taille_max=taille_max,
        )

    @staticmethod
    def _zone_texte(de: QRectF) -> QRectF:
        """Zone des inscriptions, sous l'ombre de la corniche."""

        return de.adjusted(de.width() * 0.05, de.height() * 0.10, -de.width() * 0.05, 0)

    def taille_nom(self, rect: QRectF) -> float:
        """Plus grande taille possible pour le nom, dans un bloc donné."""

        de = self._rect_de(rect)

        return self._composer_nom(self._zone_texte(de), de.height() * 0.34)[1]

    def _dessiner_textes(
        self,
        painter: QPainter,
        rect: QRectF,
        couleurs: dict,
        taille_nom: float | None,
    ) -> None:
        """Grave les éventuelles inscriptions du bloc."""

        if not self.texte and not self.sous_texte:
            return

        reflet = _QColor_avec_alpha(melanger(couleurs["lumiere"], "#FFFFFF", 0.5), 220)
        zone = self._zone_texte(rect)
        part_nom = 0.60 if self.sous_texte else 0.90

        if self.texte:
            police = self._police(QFont.Weight.Bold)
            lignes, taille = self._composer_nom(
                zone, min(rect.height() * 0.34, taille_nom or math.inf)
            )
            self._graver(
                painter=painter,
                lignes=lignes,
                police=police,
                taille=taille,
                centre=QPointF(
                    zone.center().x(), zone.top() + zone.height() * part_nom / 2
                ),
                encre=couleurs["encre"],
                reflet=reflet,
            )

        if self.sous_texte:
            police = self._police(QFont.Weight.DemiBold)
            lignes, taille = self._composer(
                texte=str(self.sous_texte),
                police=police,
                largeur=zone.width() * 0.94,
                hauteur=zone.height() * 0.40,
                taille_max=rect.height() * 0.27,
                n_lignes_max=1,
            )
            centre = QPointF(zone.center().x(), zone.top() + zone.height() * 0.755)
            largeur = self._graver(
                painter=painter,
                lignes=lignes,
                police=police,
                taille=taille,
                centre=centre,
                encre=couleurs["ocre"],
                reflet=reflet,
            )

            # Rameaux dorés, seulement s'ils tiennent de chaque côté du texte
            place = (rect.width() * 0.97 - largeur) / 2 - taille * 0.30
            if self.laurier and place > taille * 0.8:
                longueur = min(place, taille * 2.1)
                for cote in (-1, 1):
                    depart = centre + QPointF(cote * (largeur / 2 + taille * 0.30), 0)
                    dessiner_laurier(
                        painter,
                        depart + QPointF(0, taille * 0.22),
                        depart + QPointF(cote * longueur * 0.6, taille * 0.30),
                        depart + QPointF(cote * longueur * 0.86, -taille * 0.28),
                        taille * 0.48,
                        couleurs["or"],
                        n_paires=4,
                    )

    # 1.5 -- Dessin principal --------------------------------------------------

    def dessiner(
        self,
        painter: QPainter,
        rect: QRectF,
        theme,
        fuite: QPointF | None = None,
        taille_nom: float | None = None,
    ) -> None:
        """
        Dessine le bloc complet.

        rect : face avant, moulures comprises. Le dessus et le côté visibles
        s'ajoutent en direction du point de fuite.
        taille_nom : taille maximale du nom, pour accorder plusieurs blocs.
        """

        if rect.width() <= 0 or rect.height() <= 0:
            return

        if fuite is None:
            fuite = QPointF(rect.center().x(), rect.top() - rect.height() * 2)

        couleurs = self._palette(theme)
        h = rect.height()
        socle = QRectF(
            rect.left(),
            rect.bottom() - h * self.HAUTEUR_SOCLE,
            rect.width(),
            h * self.HAUTEUR_SOCLE,
        )
        corniche = QRectF(
            rect.left(), rect.top(), rect.width(), h * self.HAUTEUR_CORNICHE
        )
        de = self._rect_de(rect)

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        # Ombre portée, à l'opposé du soleil
        dessiner_tache(
            painter,
            QPointF(rect.center().x() + h * 0.10, rect.bottom()),
            rect.width() * 0.60,
            h * 0.17,
            _QColor_avec_alpha(melanger(couleurs["joint"], "#15131A", 0.7), 150),
            coeur=0.55,
        )

        self._dessiner_boite(painter, socle, fuite, couleurs)
        self._dessiner_boite(painter, de, fuite, couleurs)
        self._dessiner_veines(painter, de, couleurs)

        # Ombre de la corniche sur le dé
        ombre = QRectF(de.left(), de.top(), de.width(), h * 0.10)
        painter.fillRect(
            ombre,
            degrade_vertical(
                ombre,
                (0.0, _QColor_avec_alpha(couleurs["joint"], 120)),
                (1.0, _QColor_avec_alpha(couleurs["joint"], 0)),
            ),
        )

        self._dessiner_boite(painter, corniche, fuite, couleurs)

        # Filet creusé dans la corniche
        y = corniche.top() + corniche.height() * 0.62
        painter.setPen(QPen(_QColor_avec_alpha(couleurs["joint"], 130), 0.7))
        painter.drawPolyline(polygone((corniche.left(), y), (corniche.right(), y)))

        self._dessiner_textes(painter, de, couleurs, taille_nom)

        painter.restore()
