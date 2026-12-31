################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_4                   #
# Onglet 4.6.4.4 – Vieille fenêtre de cottage, à petits carreaux               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QLinearGradient, QPainter, QPainterPath, QRadialGradient

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_2_scene import (
    LumiereDuSalon,
    Places,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_7_bois import (
    Noeud,
    dessiner_fente,
    planche,
    veiner_bois,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    courbe,
    crayon,
    degrade_haut_bas,
    melanger,
    translucide,
)


# 1 -- Fenêtre -----------------------------------------------------------------


class Fenetre:
    """
    Fenêtre d'un vieux cottage anglais.

    Rien n'y est tout à fait droit : la poutre, les croisillons repeints cent fois et
    le verre soufflé ont pris de l'âge.
    """

    # Hauteur de la poutre et du bas de la fenêtre, largeur des croisillons
    POUTRE, APPUI, CROISILLON = 16.5, 13, 3.4

    # Petits carreaux de chaque battant : colonnes, puis rangées
    CARREAUX = (4, 3)

    def __init__(self, places: Places, lumiere: LumiereDuSalon, saison: str) -> None:
        self.places = places
        self.lumiere = lumiere
        self.saison = saison

        rect, u = places.rect, places.unite
        haut, bas = rect.top() + self.POUTRE * u, places.rebord - self.APPUI * u
        self.battants = [
            QRectF(gauche, haut, droite - gauche, bas - haut)
            for gauche, droite in (
                (rect.left() - 3 * u, places.montant.left()),
                (places.montant.right(), rect.right() + 3 * u),
            )
        ]

    def dessiner(self, painter: QPainter) -> None:
        """Dessine les vitres, la boiserie et la poutre."""

        for battant in self.battants:
            self._vitres(painter, battant)
        self._boiserie(painter)
        self._ferrures(painter)
        self._poutre(painter)

    # 1.1 -- Vitres ------------------------------------------------------------

    def _carreaux(self, battant: QRectF) -> list[QRectF]:
        """Petits carreaux d'un battant, rangée par rangée."""

        colonnes, rangees = self.CARREAUX
        l, h = battant.width() / colonnes, battant.height() / rangees
        return [
            QRectF(battant.left() + c * l, battant.top() + r * h, l, h)
            for r in range(rangees)
            for c in range(colonnes)
        ]

    def _vitres(self, painter: QPainter, battant: QRectF) -> None:
        """Vieux verre : chaque carreau renvoie la lumière à sa façon."""

        u, jour = self.places.unite, 1 - 0.55 * self.lumiere.nuit
        hasard = random.Random(round(battant.width() / u) + 5)
        for carreau in self._carreaux(battant):
            painter.save()
            painter.setClipRect(carreau, Qt.ClipOperation.IntersectClip)

            # Teinte légère, puis un ou deux reflets ondulés
            teinte = hasard.choice(("#FFFFFF", "#CFE3FF", "#BFD9F2"))
            painter.fillRect(
                carreau, translucide(teinte, round(hasard.uniform(6, 30) * jour))
            )
            for _ in range(hasard.choice((0, 1, 1, 2))):
                x = carreau.left() + hasard.uniform(0.15, 0.95) * carreau.width()
                large = hasard.uniform(4, 15) * u
                fuite = hasard.uniform(0.35, 0.55) * carreau.height()
                bords = []
                for ecart in (0, large):
                    bords.append(
                        [
                            (
                                x + ecart - fuite * t + hasard.uniform(-1.3, 1.3) * u,
                                carreau.top() + t * carreau.height(),
                            )
                            for t in (0, 0.25, 0.5, 0.75, 1)
                        ]
                    )
                reflet = courbe(bords[0])
                reflet.connectPath(courbe(bords[1][::-1]))
                reflet.closeSubpath()
                alpha = hasard.uniform(22, 48) * jour
                painter.fillPath(reflet, translucide("#FFFFFF", round(alpha)))

            if self.saison == "hiver":
                self._neige_du_carreau(painter, carreau, hasard)
            painter.restore()

    def _neige_du_carreau(
        self, painter: QPainter, carreau: QRectF, hasard: random.Random
    ) -> None:
        """Givre dans les coins, et neige amassée dehors au bas du carreau."""

        u, nuit = self.places.unite, self.lumiere.nuit
        bas = carreau.bottom() - 0.4 * self.CROISILLON * u

        givre = QRadialGradient(QPointF(0, 0), 1)
        force = 135 - 60 * nuit
        for part, reste in ((0, 1), (0.35, 0.5), (0.7, 0.13), (1, 0)):
            givre.setColorAt(part, translucide("#FFFFFF", round(force * reste)))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(givre)
        for x in (carreau.left(), carreau.right()):
            painter.save()
            painter.translate(x, bas)
            painter.scale(hasard.uniform(15, 24) * u, hasard.uniform(14, 24) * u)
            painter.drawEllipse(QPointF(0, 0), 1, 1)
            painter.restore()

        # Le vent pousse la neige dans un coin
        coins = [hasard.uniform(6.5, 10), hasard.uniform(4, 6.5)]
        hauteurs = [coins[0], coins[0] * 0.62, 3.0, 2.6, coins[1] * 0.7, coins[1]]
        points = [
            (
                carreau.left() + carreau.width() * i / 5,
                bas - (h + hasard.uniform(-0.4, 0.4)) * u,
            )
            for i, h in enumerate(hauteurs)
        ]
        tas = courbe(points)
        tas.lineTo(carreau.right(), carreau.bottom())
        tas.lineTo(carreau.left(), carreau.bottom())
        tas.closeSubpath()
        blanc = self.lumiere.dehors("#FFFFFF", 0.42)
        ombre = self.lumiere.dehors("#A3BAE4", 0.50)
        painter.fillPath(tas.translated(0, -1.1 * u), translucide(ombre, 70))
        painter.fillPath(
            tas, degrade_haut_bas(bas - 9 * u, bas + u, (0, blanc), (1, ombre))
        )

    # 1.2 -- Boiserie peinte ---------------------------------------------------

    def _piece(
        self, painter: QPainter, zone: QRectF, graine: int, ecart: float = 0.42
    ) -> None:
        """Pièce de bois peint, éclairée par le haut ou par la gauche."""

        u, nuit = self.places.unite, self.lumiere.nuit
        debout = zone.height() > zone.width()
        clair, sombre = self.lumiere["cadre"], self.lumiere["cadre_ombre"]
        forme = planche(zone, ecart * u, graine, pas=17 * u)
        painter.fillPath(forme.translated(1.3 * u, 1.7 * u), translucide("#1A2350", 52))
        degrade = QLinearGradient(
            zone.topLeft(), zone.topRight() if debout else zone.bottomLeft()
        )
        degrade.setColorAt(0, melanger(clair, "#FFFFFF", 0.55 - 0.40 * nuit))
        degrade.setColorAt(0.40, clair)
        degrade.setColorAt(0.70, melanger(clair, sombre, 0.30))
        degrade.setColorAt(1, sombre)
        painter.fillPath(forme, degrade)

        # Coups de pinceau dans l'épaisseur de la peinture
        if min(zone.width(), zone.height()) > 5 * u:
            painter.save()
            painter.setClipPath(forme, Qt.ClipOperation.IntersectClip)
            veiner_bois(painter, zone, u, sombre, graine, debout=debout)
            painter.restore()

    def _boiserie(self, painter: QPainter) -> None:
        """Croisillons, cadres des deux battants, montant central et appui."""

        p, u = self.places, self.places.unite
        demi = self.CROISILLON * u / 2
        colonnes, rangees = self.CARREAUX
        hasard = random.Random(6)

        for rang, b in enumerate(self.battants):
            for i in range(1, rangees):
                y = b.top() + b.height() * i / rangees + hasard.uniform(-0.8, 0.8) * u
                zone = QRectF(b.left(), y - demi, b.width(), 2 * demi)
                self._piece(painter, zone, 60 + 10 * rang + i, 0.5)
            for i in range(1, colonnes):
                x = b.left() + b.width() * i / colonnes
                x += hasard.uniform(-0.8, 0.8) * u
                zone = QRectF(x - demi, b.top(), 2 * demi, b.height())
                self._piece(painter, zone, 80 + 10 * rang + i, 0.5)
            cote = b.right() - 5.4 * u if rang == 0 else b.left()
            self._piece(painter, QRectF(cote, b.top(), 5.4 * u, b.height()), 30 + rang)
            self._piece(
                painter,
                QRectF(b.left(), b.bottom() - 5 * u, b.width(), 5 * u),
                34 + rang,
            )

        self._piece(painter, p.montant, 40)
        self._piece(
            painter,
            QRectF(
                p.rect.left() - 4 * u,
                p.rebord - self.APPUI * u,
                p.rect.width() + 8 * u,
                (self.APPUI + 1) * u,
            ),
            41,
            0.6,
        )
        self._ecailles(painter)

    def _ecailles(self, painter: QPainter) -> None:
        """Peinture partie par endroits : le bois gris réapparaît."""

        p, u, hasard = self.places, self.places.unite, random.Random(77)
        bois, creux = self.lumiere("#B9A99E", 0.55), self.lumiere("#7C6B68", 0.55)
        droite, bas = self.battants[1].left(), p.rebord
        for x, y, longueur, debout in (
            (p.montant.left() + 0.8 * u, bas - 74 * u, 5.0, True),
            (p.montant.right() - 0.9 * u, bas - 22 * u, 6.5, True),
            (p.montant.right() - 0.8 * u, p.rect.top() + 37 * u, 5.5, True),
            (droite + 100 * u, bas - 0.6 * u, 9.0, False),
            (droite + 151 * u, bas - 12.4 * u, 7.0, False),
            (p.montant.left() - 21 * u, bas - 0.7 * u, 6.5, False),
        ):
            # Un éclat s'allonge dans le sens du bois, au bord de la pièce
            points = []
            for i in range(10):
                angle, r = math.tau * i / 10, hasard.uniform(0.65, 1.2) * u
                long, large = longueur * r * math.cos(angle), 0.8 * r * math.sin(angle)
                points.append(
                    (x + large, y + long) if debout else (x + long, y + large)
                )
            eclat = courbe(points, fermee=True)
            painter.fillPath(eclat.translated(0.3 * u, 0.4 * u), creux)
            painter.fillPath(eclat, bois)

    # 1.3 -- Ferrures ----------------------------------------------------------

    def _ferrures(self, painter: QPainter) -> None:
        """Poignée en queue de singe et bras de fer forgé."""

        p, u = self.places, self.places.unite
        fer, reflet = self.lumiere("#2C2F3E", 0.3), self.lumiere("#8D94AC", 0.4)
        x, y = p.montant.center().x(), p.rebord - 50 * u

        def forger(points: list, epaisseur: float) -> None:
            """Fer rond : son ombre, son trait et son reflet."""

            trait = courbe([(x + a * u, y + b * u) for a, b in points])
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(crayon(translucide("#1A2350", 80), epaisseur * u))
            painter.drawPath(trait.translated(1.2 * u, 1.6 * u))
            painter.setPen(crayon(fer, epaisseur * u))
            painter.drawPath(trait)
            painter.setPen(crayon(translucide(reflet, 190), 0.28 * epaisseur * u))
            painter.drawPath(trait.translated(-0.25 * u, -0.45 * u))

        platine = QPainterPath()
        platine.addRoundedRect(QRectF(x - 2.6 * u, y - 7 * u, 5.2 * u, 14 * u), u, u)
        painter.fillPath(platine.translated(u, 1.3 * u), translucide("#1A2350", 70))
        painter.fillPath(platine, fer)
        spirale = [(0, 0), (-1.2, 5), (-3.2, 11), (-5.4, 16)]
        for i in range(9):
            angle, r = 0.2 + i * 0.62, 3.6 - 0.34 * i
            spirale.append((-7.6 + r * math.cos(angle), 18.6 + r * math.sin(angle)))
        forger(spirale, 1.9)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(reflet)
        for dy in (-5, 5):
            painter.drawEllipse(QPointF(x, y + dy * u), 0.7 * u, 0.7 * u)

        # Bras percé de trous, posé sur l'appui
        x, y = p.montant.right() + 14 * u, p.rebord - 5.5 * u
        forger([(0, 0), (22, -0.4), (45, 0.3), (68, 0), (74, -1.6), (75, -4.2)], 1.9)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(self.lumiere("#DCE2F2", 0.5))
        for dx in (14, 26, 38, 50):
            painter.drawEllipse(QPointF(x + dx * u, y), 0.62 * u, 0.62 * u)

    # 1.4 -- Poutre ------------------------------------------------------------

    def _poutre(self, painter: QPainter) -> None:
        """Poutre de chêne noircie, au-dessus de la fenêtre."""

        rect, u = self.places.rect, self.places.unite
        clair, moyen, sombre = (
            self.lumiere[nom] for nom in ("poutre_clair", "poutre", "poutre_ombre")
        )
        zone = QRectF(
            rect.left() - 10 * u,
            rect.top() - 9 * u,
            rect.width() + 20 * u,
            (self.POUTRE + 10) * u,
        )
        forme = planche(zone, 1.5 * u, 14, pas=34 * u)
        for decalage, alpha in ((1.5, 60), (4, 38), (7.5, 20)):
            painter.fillPath(
                forme.translated(0, decalage * u), translucide("#141A3C", alpha)
            )
        painter.fillPath(
            forme,
            degrade_haut_bas(
                rect.top(),
                zone.bottom(),
                (0, melanger(moyen, sombre, 0.5)),
                (0.35, moyen),
                (0.78, clair),
                (0.90, melanger(moyen, sombre, 0.4)),
                (1, sombre),
            ),
        )
        painter.save()
        painter.setClipPath(forme, Qt.ClipOperation.IntersectClip)
        y = rect.top()
        veiner_bois(
            painter,
            zone,
            u,
            self.lumiere("#1D100E", 0.3),
            5,
            (
                Noeud(rect.left() + 0.29 * rect.width(), y + 9 * u, 3.6 * u),
                Noeud(rect.left() + 0.69 * rect.width(), y + 7 * u, 4.6 * u),
            ),
        )
        for part, longueur, dy in ((0.36, 84, 11), (0.55, 60, 6), (0.77, 52, 12)):
            x = rect.left() + part * rect.width()
            points = [
                (x + i * longueur * u / 4, y + (dy + 1.2 * math.sin(i * 1.7)) * u)
                for i in range(5)
            ]
            dessiner_fente(painter, points, 1.5 * u, clair)

        # Chevilles de l'assemblage
        for part in (0.505, 0.535):
            centre = QPointF(rect.left() + part * rect.width(), y + 9 * u)
            painter.setPen(crayon(translucide("#160B0A", 190), 0.8 * u))
            painter.setBrush(melanger(clair, "#FFFFFF", 0.08))
            painter.drawEllipse(centre, 2.1 * u, 2.1 * u)
        painter.restore()
