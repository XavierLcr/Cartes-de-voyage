################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_4                   #
# Onglet 4.6.4.3 – Campagne anglaise derrière la fenêtre                       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random
from collections.abc import Callable

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QImage,
    QPainter,
    QPainterPath,
    QRadialGradient,
)

from _0_Utilitaires._0_02_couleurs import avec_alpha, degrade_haut_bas, melanger
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_2_scene import (
    LumiereDuSalon,
)
from _4_Interface._4_3_Dessins._4_3_0_outils import (
    courbe,
    crayon,
    poser_tache,
    tache_floue,
)

# Couleurs de plein jour. « prés » : du plus lointain au plus proche ; « champs » :
# parcelles des collines ; « chute » : ce qui tombe du ciel (couleurs, nombre, vitesse
# en hauteurs de fenêtre par seconde)
SAISONS = {
    "hiver": {
        "prés": ("#C3D2EC", "#D9E4F6", "#EDF3FC"),
        "champs": ("#CFDCF2", "#E4ECF9", "#DCE6F6"),
        "haies": "#7F97B4",
        "arbres": ("#8B93AE", "#7B86A6"),
        "neige": True,
        "chute": (("#FFFFFF",), 46, 0.050),
    },
    "printemps": {
        "prés": ("#9CC3A6", "#9CCB82", "#B2DB88"),
        "champs": ("#B8DB8E", "#8FC47E", "#E9DC7C"),
        "haies": "#5E9468",
        "arbres": ("#F2B4CE", "#F8D0DF", "#8CC47A", "#A9D48A"),
        "neige": False,
        "chute": (("#F9C9DB", "#FFE4EE"), 12, 0.040),
    },
    "ete": {
        "prés": ("#8FBB98", "#8ABA68", "#A9CF70"),
        "champs": ("#E6D27C", "#9CC76C", "#7FB264"),
        "haies": "#437C54",
        "arbres": ("#5E9F58", "#76B262", "#4C8C54"),
        "neige": False,
        "chute": (("#FFFFFF",), 0, 0.0),
    },
    "automne": {
        "prés": ("#B4B088", "#BFAE68", "#CDBE74"),
        "champs": ("#D8B66C", "#B08A58", "#C9C47C"),
        "haies": "#7E7444",
        "arbres": ("#C8602E", "#E09A3C", "#A8442C", "#E8B64C"),
        "neige": False,
        "chute": (("#D9782F", "#E8B04A", "#B84E2C"), 14, 0.055),
    },
}

# Plante qui grimpe autour de la fenêtre : feuilles, puis fleurs ou baies
GRIMPANTE = {
    "hiver": (("#6E8B7A", "#58776A"), ("#C9405A", "#DE5C70")),
    "printemps": (("#8FC07A", "#A9D28C", "#74AC6C"), ("#A58BE0", "#C3AEF0", "#8A6FCB")),
    "ete": (("#4F8F58", "#6BA765", "#3F7A4E"), ("#F2A0B8", "#F9C6D4", "#DB6F92")),
    "automne": (("#C4472F", "#E0743A", "#A5322E", "#E9A046"), ()),
}

# Le paysage est dessiné plus petit puis agrandi : cela le rend flou, comme vu de
# l'intérieur d'une pièce. La plante, contre la vitre, l'est beaucoup moins ; dans la
# boule, au contraire, tout est net
FLOU_PAYSAGE, FLOU_PLANTE, NET = 1.7, 1.0, 0.5


# 1 -- Paysage -----------------------------------------------------------------


class Paysage:
    """Collines, champs bordés de haies, village et moutons, derrière les carreaux."""

    def __init__(self, lumiere: LumiereDuSalon, saison: str) -> None:
        self.lumiere = lumiere
        self.reglages = SAISONS[saison]
        self.plante = GRIMPANTE[saison]
        self.enneige = self.reglages["neige"]

    def dessiner(
        self, painter: QPainter, zone: QRectF, unite: float, fenetre: bool = False
    ) -> None:
        """
        Dessine le paysage dans la zone ; unite : échelle de la scène.

        fenetre : le paysage est vu du salon, flou, avec la plante qui grimpe contre
        la vitre ; sinon, il est dans la boule.
        """

        # Le repère du paysage a toujours la même échelle
        self.h = zone.height() / unite
        self.l = zone.width() / unite
        self._poser(painter, zone, FLOU_PAYSAGE if fenetre else NET, self._campagne)
        if fenetre:
            self._poser(painter, zone, FLOU_PLANTE, self._grimpante)

    def _poser(
        self, painter: QPainter, zone: QRectF, flou: float, dessin: Callable
    ) -> None:
        """Dessine dans une petite image, puis l'agrandit pour la rendre floue."""

        image = QImage(
            math.ceil(self.l / flou),
            math.ceil(self.h / flou),
            QImage.Format.Format_ARGB32_Premultiplied,
        )
        image.fill(Qt.GlobalColor.transparent)
        p = QPainter(image)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.scale(image.width() / self.l, image.height() / self.h)
        p.setPen(Qt.PenStyle.NoPen)
        dessin(p)
        p.end()

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.drawImage(zone, image, QRectF(image.rect()))
        painter.restore()

    def _campagne(self, p: QPainter) -> None:
        """Du ciel jusqu'au muret de pierre du jardin."""

        self._ciel(p)
        self._colline(p, 0, 0.60, 16, 1)
        self._champs(p, 0.62)
        self._colline(p, 1, 0.72, 9, 2)
        self._village(p, self.l * 0.488, self.h * 0.872)
        self._colline(p, 2, 0.862, 3, 3)
        self._muret(p, self.h * 0.880)
        for part, y, sens in (
            (0.185, 0.905, 1),
            (0.450, 0.915, -1),
            (0.592, 0.924, 1),
            (0.665, 0.918, -1),
            (0.735, 0.926, 1),
            (0.800, 0.920, -1),
        ):
            self._mouton(p, self.l * part, self.h * y, sens)

    # 1.1 -- Ciel --------------------------------------------------------------

    def _halo(
        self, p: QPainter, centre: QPointF, rayon: float, couleur: str, alpha: float
    ) -> None:
        """Lueur ronde et douce."""

        degrade = QRadialGradient(centre, rayon)
        degrade.setColorAt(0, avec_alpha(couleur, round(alpha)))
        degrade.setColorAt(0.35, avec_alpha(couleur, round(alpha * 0.42)))
        degrade.setColorAt(1, avec_alpha(couleur, 0))
        p.setBrush(degrade)
        p.drawEllipse(centre, rayon, rayon)

    def _ciel(self, p: QPainter) -> None:
        """Ciel de l'heure, avec le soleil et les nuages, ou la lune et les étoiles."""

        l, h, nuit = self.l, self.h, self.lumiere.nuit
        haut, milieu, bas = self.lumiere.ciel()
        p.fillRect(
            QRectF(0, 0, l, h),
            degrade_haut_bas(0, h * 0.72, (0, haut), (0.55, milieu), (1, bas)),
        )

        hasard = random.Random(5)
        for _ in range(60):
            x, y = hasard.uniform(0, l), hasard.uniform(0, h * 0.45)
            eclat, r = hasard.uniform(90, 240), hasard.uniform(0.5, 1.2)
            p.setBrush(avec_alpha("#FFFFFF", round(eclat * nuit)))
            p.drawEllipse(QPointF(x, y), r, r)

        astre = QPointF(l * 0.80, h * 0.155)
        jour = 1 - nuit - 0.55 * self.lumiere.rasante
        self._halo(p, astre, 72, "#FFF3CF", 230 * jour)
        self._halo(p, astre, 80, "#FFF3D0", 150 * nuit)
        p.setBrush(avec_alpha("#FFF6DE", round(255 * nuit)))
        p.drawEllipse(astre, 11, 11)

        blanc = self.lumiere.dehors("#FFFFFF", 0.75)
        p.setBrush(avec_alpha(blanc, round(190 - 110 * nuit)))
        for x, y, taille in ((0.10, 0.20, 1.0), (0.60, 0.15, 0.8), (0.40, 0.34, 0.7)):
            for dx, dy, r in ((-16, 2, 9), (0, -2, 13), (15, 2, 10), (28, 4, 7)):
                centre = QPointF(l * x + dx * taille, h * y + dy * taille)
                p.drawEllipse(centre, r * taille * 1.4, r * taille * 0.8)

    # 1.2 -- Collines et champs ------------------------------------------------

    def _crete(self, part: float, sommet: float, bosse: float, graine: int) -> float:
        """Hauteur d'une colline à cette part de la largeur."""

        x = part * self.l / 480
        onde = math.sin(x * 7.4 + graine * 2.1) + 0.5 * math.sin(x * 15 + graine)
        return self.h * sommet - bosse * onde

    def _colline(
        self, p: QPainter, rang: int, sommet: float, bosse: float, graine: int
    ) -> None:
        """Colline, arbres isolés et haie qui la borde ; rang : 0 au loin, 2 devant."""

        couleur = self.lumiere.dehors(self.reglages["prés"][rang])
        points = [
            (self.l * i / 24, self._crete(i / 24, sommet, bosse, graine))
            for i in range(-1, 26)
        ]
        forme = courbe(points)
        forme.lineTo(self.l + 20, self.h + 5)
        forme.lineTo(-20, self.h + 5)
        forme.closeSubpath()
        clair = melanger(couleur, "#FFFFFF", 0.16 * (1 - self.lumiere.nuit))
        y = self.h * sommet
        p.fillPath(forme, degrade_haut_bas(y - bosse, y + 45, (0, clair), (1, couleur)))

        # La haie suit la crête, avec quelques grands arbres
        hasard = random.Random(graine + 20)
        haie = self._teinte(self.reglages["haies"], rang)
        x = -5.0
        while x < self.l + 5 and rang < 2:
            crete = self._crete(x / self.l, sommet, bosse, graine)
            r = hasard.uniform(1.3, 2.4) * (1 + 0.7 * rang)
            p.setBrush(melanger(haie, couleur, hasard.uniform(0, 0.25)))
            p.drawEllipse(QPointF(x, crete - 0.3 * r), 1.35 * r, r)
            if self.enneige:
                p.setBrush(avec_alpha(self.lumiere.dehors("#FFFFFF"), 200))
                p.drawEllipse(QPointF(x, crete - 0.95 * r), 1.1 * r, 0.42 * r)
            x += 1.7 * r
        for _ in range((15, 12, 0)[rang]):
            part = hasard.random()
            pied = QPointF(
                part * self.l, self._crete(part, sommet, bosse, graine) + 1.5
            )
            taille = hasard.uniform(11, 19) * (1 + 0.55 * rang)
            teinte = self._teinte(hasard.choice(self.reglages["arbres"]), rang)
            if self.enneige:
                self._arbre_nu(p, pied, taille * 1.15, teinte, hasard)
            else:
                self._feuillu(p, pied, taille, teinte, hasard)

    def _teinte(self, couleur: str, rang: int) -> QColor:
        """Couleur d'un arbre ou d'une haie, bleuie par la distance."""

        lointain = self.lumiere.dehors(couleur, 0.74)
        brume = self.lumiere.dehors("#A9C3E4", 0.70)
        return melanger(lointain, brume, 0.34 * (1 - rang) if rang < 2 else 0)

    def _champs(self, p: QPainter, sommet: float) -> None:
        """Parcelles bordées de haies, sur le flanc de la colline du fond."""

        hasard, couleurs = random.Random(9), self.reglages["champs"]
        haie = avec_alpha(self._teinte(self.reglages["haies"], 0), 190)
        n = 13
        for i in range(-1, n + 1):
            gauche, droite = self.l * i / n, self.l * (i + 1) / n
            penche = hasard.uniform(8, 26)
            haut_g = self._crete(gauche / self.l, sommet, 16, 1) + 2
            haut_d = self._crete(droite / self.l, sommet, 16, 1) + 2
            coupe = hasard.uniform(9, 16)
            for rang, (debut, fin) in enumerate(((0, coupe), (coupe, 48))):
                champ = QPainterPath(
                    QPointF(gauche + penche * debut / 40, haut_g + debut)
                )
                champ.lineTo(droite + penche * debut / 40, haut_d + debut)
                champ.lineTo(droite + penche * fin / 40, haut_d + fin)
                champ.lineTo(gauche + penche * fin / 40, haut_g + fin)
                champ.closeSubpath()
                teinte = self.lumiere.dehors(couleurs[(i + 2 * rang) % len(couleurs)])
                p.fillPath(champ, avec_alpha(teinte, 210))
                p.setPen(crayon(haie, 1.3))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawPath(champ)
                p.setPen(Qt.PenStyle.NoPen)

    # 1.3 -- Arbres ------------------------------------------------------------

    def _feuillu(
        self,
        p: QPainter,
        pied: QPointF,
        taille: float,
        teinte: QColor,
        hasard: random.Random,
    ) -> None:
        """Grand arbre au feuillage touffu, éclairé par le haut."""

        tronc = self.lumiere.dehors("#7A5A48", 0.75)
        p.setPen(crayon(tronc, taille * 0.09))
        p.drawLine(pied, pied - QPointF(0, taille * 0.45))
        p.setPen(Qt.PenStyle.NoPen)
        clair = melanger(teinte, "#FFFFFF", 0.24 * (1 - self.lumiere.nuit))
        sombre = melanger(teinte, "#23365C", 0.20)
        for couleur, leve, resserre in (
            (sombre, 0.0, 1.0),
            (teinte, 0.06, 0.88),
            (clair, 0.16, 0.52),
        ):
            p.setBrush(couleur)
            for dx, dy, r in (
                (-0.30, -0.46, 0.21),
                (0.30, -0.48, 0.20),
                (-0.16, -0.66, 0.24),
                (0.17, -0.67, 0.24),
                (0.0, -0.82, 0.20),
            ):
                r *= resserre * hasard.uniform(0.9, 1.1)
                centre = pied + QPointF(dx * resserre, dy - leve) * taille
                p.drawEllipse(centre, r * taille * 1.12, r * taille)

    def _arbre_nu(
        self,
        p: QPainter,
        pied: QPointF,
        taille: float,
        teinte: QColor,
        hasard: random.Random,
    ) -> None:
        """Arbre d'hiver : ses branches, poudrées de neige."""

        blanc = avec_alpha(self.lumiere.dehors("#FFFFFF", 0.55), 215)

        def branche(depart: QPointF, angle: float, longueur: float, rang: int) -> None:
            bout = depart + QPointF(math.cos(angle), math.sin(angle)) * longueur
            p.setPen(crayon(teinte, max(0.5, taille * 0.075 * 0.62**rang)))
            p.drawLine(depart, bout)
            if rang:
                p.setPen(crayon(blanc, max(0.4, taille * 0.030 * 0.8**rang)))
                p.drawLine(depart - QPointF(0, 0.5), bout - QPointF(0, 0.5))
            if rang < 4:
                for ecart in (-0.46, 0.44) if rang else (-0.62, -0.05, 0.58):
                    branche(
                        bout,
                        angle + ecart * hasard.uniform(0.7, 1.25),
                        longueur * hasard.uniform(0.66, 0.80),
                        rang + 1,
                    )

        branche(pied, -math.pi / 2, taille * 0.30, 0)
        p.setPen(Qt.PenStyle.NoPen)

    # 1.4 -- Village -----------------------------------------------------------

    def _village(self, p: QPainter, x: float, y: float) -> None:
        """Église au clocher crénelé, entourée de cottages."""

        self._eglise(p, x, y)
        for dx, dy, taille, chaume in (
            (-160, 1, 1.15, True),
            (-62, 0, 0.95, False),
            (-94, 2, 1.05, True),
            (36, 0, 1.0, False),
            (74, 2, 1.1, True),
            (128, 1, 0.95, False),
        ):
            self._cottage(p, x + dx, y + dy, taille, chaume)

    def _fenetre_eclairee(self, p: QPainter, zone: QRectF) -> None:
        """Petite fenêtre, dont la lampe s'allume le soir."""

        soir = min(1.0, self.lumiere.nuit + 0.35 * self.lumiere.rasante)
        self._halo(p, zone.center(), 11, "#FFD27A", 150 * soir)
        p.fillRect(zone, melanger("#6F88B0", "#FFDC8C", soir))

    def _eglise(self, p: QPainter, x: float, y: float) -> None:
        """Vieille église de pierre ; x : milieu du clocher, y : son pied."""

        pierre = self.lumiere.dehors("#C2BBB4", 0.62)
        ombre = self.lumiere.dehors("#968F96", 0.66)
        toit = self.lumiere.dehors("#F2F6FE" if self.enneige else "#7D7484", 0.6)

        # Nef et son toit
        p.fillRect(QRectF(x - 27, y - 12, 24, 12), pierre)
        faite = QPainterPath(QPointF(x - 29, y - 11))
        for dx, dy in ((-25, -20), (-5, -20), (-5, -11)):
            faite.lineTo(x + dx, y + dy)
        faite.closeSubpath()
        p.fillPath(faite, toit)
        for dx in (-23, -16.5, -10):
            self._fenetre_eclairee(p, QRectF(x + dx, y - 9, 2.4, 6))

        # Clocher carré, à créneaux
        p.fillRect(QRectF(x - 6, y - 31, 12, 31), pierre)
        p.fillRect(QRectF(x + 2.6, y - 31, 3.4, 31), ombre)
        for dx in (-6.8, -2.8, 1.2, 5.0):
            p.fillRect(QRectF(x + dx, y - 34.5, 2.4, 4), pierre)
        p.fillRect(QRectF(x - 6.8, y - 31.5, 13.6, 1.6), ombre)
        if self.enneige:
            p.fillRect(QRectF(x - 6.8, y - 35.2, 13.6, 1.4), toit)
        p.fillRect(QRectF(x - 2.4, y - 27, 3.4, 5.5), self.lumiere.dehors("#5B5A70"))
        p.setBrush(self.lumiere.dehors("#F4EFE2", 0.2))
        p.drawEllipse(QPointF(x - 0.8, y - 17), 2.3, 2.3)

    def _cottage(
        self, p: QPainter, x: float, y: float, taille: float, chaume: bool
    ) -> None:
        """Maison basse aux murs clairs, coiffée de chaume ou d'ardoise."""

        p.save()
        p.translate(x, y)
        p.scale(taille, taille)
        mur = self.lumiere.dehors("#F1E9DF" if chaume else "#C8B4A6", 0.62)
        p.fillRect(QRectF(-12, -9, 24, 9), mur)
        p.fillRect(QRectF(5.5, -20, 3.4, 8), self.lumiere.dehors("#A2705F", 0.62))
        couvert = "#C9A873" if chaume else "#7A7C94"
        if self.enneige:
            couvert = "#F2F6FE"
        toit = QPainterPath(QPointF(-14.5, -7.5))
        toit.quadTo(-12, -12, -9, -17)
        toit.quadTo(0, -18.6, 9, -17)
        toit.quadTo(12, -12, 14.5, -7.5)
        toit.quadTo(0, -9.6, -14.5, -7.5)
        p.fillPath(toit, self.lumiere.dehors(couvert, 0.6))
        for dx in (-8.6, 4.8):
            self._fenetre_eclairee(p, QRectF(dx, -6.6, 3.6, 3.4))
        p.fillRect(QRectF(-1.6, -6.4, 3.2, 6.4), self.lumiere.dehors("#5F7FA8", 0.6))
        p.restore()

    # 1.5 -- Jardin ------------------------------------------------------------

    def _muret(self, p: QPainter, y: float) -> None:
        """Muret de pierres sèches, au bout du pré."""

        hasard = random.Random(12)
        pierres = [
            self.lumiere.dehors(c, 0.64) for c in ("#B4B0B6", "#C2BDC0", "#A4A0AB")
        ]
        for rang in range(2):
            x = -4.0
            while x < self.l + 4:
                large = hasard.uniform(4, 8)
                pied = y + 1.4 * math.sin(x / 47) - 3.1 * rang
                p.setBrush(hasard.choice(pierres))
                p.drawRoundedRect(QRectF(x, pied - 3, large - 0.5, 2.9), 1.1, 1.1)
                if rang and self.enneige:
                    p.setBrush(self.lumiere.dehors("#FFFFFF"))
                    p.drawEllipse(QRectF(x - 0.5, pied - 4.4, large + 0.6, 2.5))
                x += large

    def _mouton(self, p: QPainter, x: float, y: float, sens: int) -> None:
        """Mouton à tête noire ; sens : 1 s'il regarde à droite."""

        p.save()
        p.translate(x, y)
        p.scale(1.25 * sens, 1.25)
        noir = self.lumiere.dehors("#4A4654", 0.5)
        # Sur la neige, sa laine paraît plus crème
        laine = self.lumiere.dehors("#EFE4D2" if self.enneige else "#FBF8F2", 0.55)
        p.setPen(crayon(noir, 0.9))
        for dx in (-3.0, -1.4, 1.6, 3.1):
            p.drawLine(QPointF(dx, -2), QPointF(dx, 1.0))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(melanger(laine, noir, 0.22))
        p.drawEllipse(QPointF(0, -3.6), 5.0, 3.2)
        p.setBrush(laine)
        for dx, dy, r in (
            (-3, -4.4, 2.2),
            (0, -5.0, 2.5),
            (2.8, -4.5, 2.2),
            (0, -3.6, 3),
        ):
            p.drawEllipse(QPointF(dx, dy), r * 1.15, r)
        p.setBrush(noir)
        p.drawEllipse(QPointF(5.7, -4.9), 1.9, 1.35)
        p.restore()

    # 1.6 -- Plante grimpante --------------------------------------------------

    def _grimpante(self, p: QPainter) -> None:
        """Glycine, rosier ou vigne vierge qui encadre la fenêtre, au-dehors."""

        hasard = random.Random(19)
        feuilles = [self.lumiere.dehors(c, 0.70) for c in self.plante[0]]
        fleurs = [self.lumiere.dehors(c, 0.62) for c in self.plante[1]]
        tige = self.lumiere.dehors("#7C6656", 0.70)

        # Une guirlande court en haut ; elle descend plus bas dans les coins
        def bas(part: float) -> float:
            coin = max(0.0, 1 - part / 0.17) + max(0.0, (part - 0.86) / 0.14)
            onde = math.sin(part * 41) + 0.6 * math.sin(part * 87 + 1)
            return 21 + 13 * coin + 3.4 * onde

        p.setBrush(Qt.BrushStyle.NoBrush)
        for decalage in (0, 2.4):
            points = [
                (self.l * i / 26, bas(i / 26) - 6 + decalage * math.sin(i * 1.9))
                for i in range(27)
            ]
            p.setPen(crayon(tige, 1.7 - 0.3 * decalage))
            p.drawPath(courbe(points))
        p.setPen(Qt.PenStyle.NoPen)

        nombre = 95 if self.enneige else 300
        for _ in range(round(nombre * self.l / 480)):
            part = hasard.random()
            limite = bas(part)
            x, y = part * self.l, hasard.triangular(8, limite + 3, limite - 3)
            self._feuille(p, x, y, hasard.uniform(2.6, 4.3), hasard, feuilles)
            if self.enneige and hasard.random() < 0.75:
                p.setBrush(avec_alpha(self.lumiere.dehors("#FFFFFF", 0.45), 235))
                p.drawEllipse(QPointF(x, y - 1.5), hasard.uniform(2.4, 4.2), 1.6)

        for i in range(round(19 * self.l / 480)):
            part = (i + hasard.uniform(0.2, 0.8)) / 19
            x, y = part * self.l, bas(part)
            if self.enneige:
                for _ in range(3):
                    p.setBrush(hasard.choice(fleurs))
                    p.drawEllipse(
                        QPointF(x + hasard.uniform(-3, 3), y - hasard.uniform(0, 5)),
                        1.5,
                        1.5,
                    )
            elif self.plante is GRIMPANTE["printemps"]:
                self._grappe(p, x, y - 5, hasard.uniform(13, 21), hasard, fleurs)
            elif fleurs:
                self._rose(
                    p, x, y - hasard.uniform(1, 8), hasard.uniform(3, 4.6), fleurs
                )

    @staticmethod
    def _feuille(
        p: QPainter,
        x: float,
        y: float,
        taille: float,
        hasard: random.Random,
        couleurs: list[QColor],
    ) -> None:
        """Feuille pointue, tournée au hasard."""

        p.save()
        p.translate(x, y)
        p.rotate(hasard.uniform(20, 160))
        forme = QPainterPath(QPointF(-taille, 0))
        forme.quadTo(-0.1 * taille, -0.95 * taille, taille, 0)
        forme.quadTo(-0.1 * taille, 0.95 * taille, -taille, 0)
        p.fillPath(forme, hasard.choice(couleurs))
        p.restore()

    @staticmethod
    def _grappe(
        p: QPainter,
        x: float,
        y: float,
        longueur: float,
        hasard: random.Random,
        couleurs: list[QColor],
    ) -> None:
        """Grappe de glycine, qui s'affine vers le bas."""

        n = round(longueur * 2.1)
        for i in range(n):
            t = i / n
            large = 4.3 * (1 - t) ** 0.7
            p.setBrush(couleurs[min(2, int(3 * (0.25 + 0.6 * t) * hasard.random()))])
            p.drawEllipse(
                QPointF(x + hasard.uniform(-large, large), y + t * longueur), 1.7, 1.4
            )

    @staticmethod
    def _rose(
        p: QPainter, x: float, y: float, taille: float, couleurs: list[QColor]
    ) -> None:
        """Rose ancienne, aux pétales serrés."""

        moyen, clair, sombre = couleurs
        for i in range(6):
            angle = math.tau * i / 6
            p.setBrush(clair if i % 2 else moyen)
            centre = QPointF(math.cos(angle), math.sin(angle)) * (0.48 * taille)
            p.drawEllipse(QPointF(x, y) + centre, 0.56 * taille, 0.56 * taille)
        for part, couleur in ((0.52, moyen), (0.36, clair), (0.20, sombre)):
            p.setBrush(couleur)
            p.drawEllipse(QPointF(x, y), part * taille, part * taille)


# 2 -- Ce qui tombe du ciel ----------------------------------------------------


class Chute:
    """
    Neige, pétales ou feuilles qui passent dehors, derrière les carreaux.

    Ils sont flous et pâles, comme le paysage : la netteté est réservée aux flocons
    de la boule.
    """

    def __init__(self) -> None:
        hasard = random.Random(31)

        # Place de départ, taille, vitesse et balancement de chaque élément
        self._elements = [
            (
                hasard.random(),
                hasard.random(),
                hasard.uniform(1.6, 3.4),
                hasard.uniform(0.75, 1.25),
                hasard.uniform(0, math.tau),
                hasard.random(),
            )
            for _ in range(max(s["chute"][1] for s in SAISONS.values()))
        ]

    @staticmethod
    def existe(saison: str) -> bool:
        """Indique si quelque chose tombe en cette saison."""

        return SAISONS[saison]["chute"][1] > 0

    def dessiner(
        self,
        painter: QPainter,
        zone: QRectF,
        unite: float,
        saison: str,
        lumiere: LumiereDuSalon,
        temps: float,
    ) -> None:
        """Dessine les éléments à leur place au bout de ce temps, en secondes."""

        couleurs, nombre, vitesse = SAISONS[saison]["chute"]
        neige = saison == "hiver"
        # Un flocon est plus fondu qu'un pétale ou qu'une feuille
        taches = [
            tache_floue(lumiere.dehors(couleur, 0.40).rgb(), 0.62 if neige else 0.85)
            for couleur in couleurs
        ]

        painter.save()
        painter.setOpacity(0.85)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        for x, y, taille, allure, phase, choix in self._elements[:nombre]:
            # Les plus gros flocons, plus proches, tombent plus vite
            allure *= 0.7 + 0.12 * taille
            tombe = (y + temps * vitesse * allure) % 1.0
            balance = math.sin(temps * 0.6 * allure + phase) * 8 * unite
            centre = QPointF(
                zone.left() + x * zone.width() + balance,
                zone.top() + (1.06 * tombe - 0.03) * zone.height(),
            )
            tache, rayon = taches[int(choix * len(taches))], taille * unite
            if neige:
                poser_tache(painter, tache, centre, rayon, rayon)
            else:
                # Un pétale ou une feuille tourne en tombant
                painter.save()
                painter.translate(centre)
                painter.rotate(math.degrees(phase + temps * 0.8 * allure))
                largeur = 0.6 + 0.35 * math.sin(temps * allure + phase)
                poser_tache(
                    painter, tache, QPointF(0, 0), 1.35 * rayon, rayon * largeur
                )
                painter.restore()
        painter.restore()
