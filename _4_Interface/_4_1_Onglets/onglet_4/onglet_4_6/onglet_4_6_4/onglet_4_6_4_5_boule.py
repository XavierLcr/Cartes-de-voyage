################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_4                   #
# Onglet 4.6.4.5 – Boule à neige                                               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QImage,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QRadialGradient,
)

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_2_scene import (
    LumiereDuSalon,
    Places,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_3_dehors import (
    Paysage,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_7_bois import (
    dessiner_ombre_posee,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    crayon,
    degrade_haut_bas,
    melanger,
    translucide,
)
from _4_Interface._4_4_Icones_pays._4_4_000_charger_icone_pays import (
    charger_icone_pays,
    dessiner_icone_pays,
)

# Laiton de la bague et de la plaque, de l'ombre à la lumière
LAITON = ("#8F5A22", "#DE9F48", "#FFE6B0")

PLEIN_JOUR = {"nuit": 0.0, "aube": 0.0, "jour": 1.0, "crepuscule": 0.0}


# 1 -- Scène du pays -----------------------------------------------------------


def image_du_pays(pays: str | None, cote: int) -> QImage:
    """
    Image ronde de la scène d'un pays, avec de la neige au sol.

    cote : côté de l'image, en pixels. Sans pays, un village sous la neige.
    """

    image = QImage(cote, cote, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    rond = QPainterPath()
    rond.addEllipse(QRectF(0, 0, cote, cote))
    painter.setClipPath(rond)

    n, icone = float(cote), charger_icone_pays(pays) if pays else None
    if icone is None:
        Paysage(LumiereDuSalon(PLEIN_JOUR), "hiver").dessiner(
            painter, QRectF(0, 0, n, n), n / 180
        )
    else:
        dessiner_icone_pays(
            painter, QRectF(-0.01 * n, -0.035 * n, 1.02 * n, 1.02 * n), icone
        )

        # Le verre coupe le drapeau du coin : le ciel voisin le recouvre
        ciel = image.pixelColor(int(n * 0.40), int(n * 0.05))
        coin = QPointF(n * 0.17, n * 0.10)
        voile = QRadialGradient(coin, n * 0.24)
        voile.setColorAt(0, ciel)
        voile.setColorAt(0.62, translucide(ciel, 250))
        voile.setColorAt(1, translucide(ciel, 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(voile)
        painter.drawEllipse(coin, n * 0.24, n * 0.24)

    # Neige tombée au fond de la boule
    neige = QPainterPath(QPointF(0, n * 0.905))
    neige.cubicTo(n * 0.20, n * 0.83, n * 0.34, n * 0.92, n * 0.50, n * 0.885)
    neige.cubicTo(n * 0.68, n * 0.84, n * 0.80, n * 0.92, n, n * 0.86)
    neige.lineTo(n, n)
    neige.lineTo(0, n)
    neige.closeSubpath()
    painter.fillPath(
        neige,
        degrade_haut_bas(n * 0.85, n, (0, "#FFFFFF"), (0.5, "#DCE6F8"), (1, "#A9BBDF")),
    )
    painter.end()
    return image


# 2 -- Verre et socle ----------------------------------------------------------


class Boule:
    """Verre et socle de la boule à neige, autour de la scène d'un pays."""

    def __init__(self, places: Places, lumiere: LumiereDuSalon) -> None:
        self.places = places
        self.lumiere = lumiere
        self.c = places.boule
        self.r = places.rayon

        # Haut du socle, juste sous la bague
        self.col = self.c.y() + 0.8 * self.r

    def dessiner_ombre(self, painter: QPainter) -> None:
        """Ombre de la boule sur le bois et, la nuit, la lueur qu'elle répand."""

        c, r, u = self.c, self.r, self.places.unite
        pied = QPointF(c.x() + 8 * u, self.col + self.places.socle - u)
        dessiner_ombre_posee(painter, pied, 1.35 * r, 0.23 * r, 150)

        nuit = self.lumiere.nuit
        lueur = QRadialGradient(c, 1.75 * r)
        lueur.setColorAt(0, translucide("#FFDDA0", round(120 * nuit)))
        lueur.setColorAt(0.55, translucide("#FFD08A", round(66 * nuit)))
        lueur.setColorAt(1, translucide("#FFD08A", 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(lueur)
        painter.drawEllipse(c, 1.75 * r, 1.75 * r)

    def dessiner(self, painter: QPainter) -> None:
        """Dessine le verre, puis le socle devant lui."""

        self._verre(painter)
        self._socle(painter)

    # 2.1 -- Verre -------------------------------------------------------------

    def _verre(self, painter: QPainter) -> None:
        """Épaisseur du verre sur les bords, et reflets."""

        c, r, nuit = self.c, self.r, self.lumiere.nuit
        rond = QPainterPath()
        rond.addEllipse(c, r, r)

        bord = QRadialGradient(c, r)
        for part, couleur, alpha in (
            (0.0, "#FFFFFF", 0),
            (0.74, "#BFD4F5", 0),
            (0.90, "#A9C2EE", 70),
            (0.97, "#5F79B5", 120),
            (1.0, "#3F568F", 175),
        ):
            bord.setColorAt(part, translucide(couleur, alpha))
        painter.fillPath(rond, bord)

        haut = QRadialGradient(c + QPointF(0, 0.25 * r), 1.25 * r)
        haut.setColorAt(0.62, translucide("#0F1B45", 0))
        haut.setColorAt(1, translucide("#0F1B45", round(95 - 25 * nuit)))
        painter.fillPath(rond, haut)

        # Deux carreaux de la fenêtre se reflètent, courbés par le verre
        painter.save()
        painter.setClipPath(rond, Qt.ClipOperation.IntersectClip)
        painter.translate(c)
        painter.rotate(-38)
        grand, petit = 0.90 * r, 0.60 * r
        reflet = QLinearGradient(0, -grand, 0, -petit)
        reflet.setColorAt(0, translucide("#FFFFFF", 175))
        reflet.setColorAt(1, translucide("#FFFFFF", 45))
        for gauche, droite in ((-0.34, -0.035), (0.035, 0.34)):
            depart, arrivee = (
                90 - math.degrees(math.asin(x / 0.75)) * 1.15 for x in (gauche, droite)
            )
            carreau = QPainterPath()
            cercle = QRectF(-grand, -grand, 2 * grand, 2 * grand)
            carreau.arcMoveTo(cercle, depart)
            carreau.arcTo(cercle, depart, arrivee - depart)
            cercle = QRectF(-petit, -petit, 2 * petit, 2 * petit)
            carreau.arcTo(cercle, arrivee, depart - arrivee)
            carreau.closeSubpath()
            painter.fillPath(carreau, reflet)
        painter.restore()

        # Éclats du bord
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for part, epaisseur, alpha, depart, arc in (
            (0.93, 0.028 * r, 130, -20, -42),
            (0.993, 0.010 * r, 150, 60, 110),
        ):
            cote = part * r
            painter.setPen(crayon(translucide("#FFFFFF", alpha), epaisseur))
            painter.drawArc(
                QRectF(c.x() - cote, c.y() - cote, 2 * cote, 2 * cote),
                depart * 16,
                arc * 16,
            )

    # 2.2 -- Socle -------------------------------------------------------------

    def _anneau(
        self, haut: float, bas: float, large: float, large_bas: float, creux: float = 0
    ) -> QPainterPath:
        """
        Tranche d'un objet rond vue de face.

        haut et bas : parts de la hauteur du socle ; large et large_bas : parts du
        rayon de la boule ; creux : galbe des côtés.
        """

        x, h = self.c.x(), self.places.socle
        y1, y2 = self.col + haut * h, self.col + bas * h
        l1, l2, creux = large * self.r, large_bas * self.r, creux * self.r
        milieu, y = (l1 + l2) / 2 - creux, (y1 + y2) / 2

        chemin = QPainterPath(QPointF(x - l1, y1))
        chemin.quadTo(x - milieu, y, x - l2, y2)
        chemin.quadTo(x, y2 + 0.075 * l2, x + l2, y2)
        chemin.quadTo(x + milieu, y, x + l1, y1)
        chemin.quadTo(x, y1 + 0.075 * l1, x - l1, y1)
        return chemin

    def _tourne(self, demi_largeur: float, *etapes) -> QLinearGradient:
        """Lumière sur un objet rond, de gauche à droite."""

        x, demi = self.c.x(), demi_largeur * self.r
        degrade = QLinearGradient(x - demi, 0, x + demi, 0)
        for part, couleur in etapes:
            degrade.setColorAt(part, QColor(couleur))
        return degrade

    def _socle(self, painter: QPainter) -> None:
        """Socle de bois tourné, bague et plaque de laiton."""

        clair, moyen, sombre = (
            self.lumiere[nom] for nom in ("socle_clair", "socle", "socle_ombre")
        )
        eclat = melanger(clair, "#FFE7CB", 0.28)
        etapes = (
            (0, sombre),
            (0.16, moyen),
            (0.34, clair),
            (0.46, eclat),
            (0.62, clair),
            (0.84, moyen),
            (1, sombre),
        )
        painter.fillPath(
            self._anneau(0.16, 0.78, 0.66, 0.88, 0.05), self._tourne(0.88, *etapes)
        )
        painter.fillPath(
            self._anneau(0.76, 0.95, 0.92, 0.95), self._tourne(0.95, *etapes)
        )
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(crayon(translucide("#FFE4C4", 70), 0.009 * self.r))
        painter.drawPath(self._anneau(0.77, 0.77, 0.915, 0.915))

        ombre, laiton, lueur = (self.lumiere(c, 0.12) for c in LAITON)
        bague = self._anneau(0, 0.17, 0.64, 0.68)
        painter.fillPath(
            bague,
            self._tourne(
                0.66,
                (0, ombre),
                (0.22, laiton),
                (0.42, lueur),
                (0.60, laiton),
                (0.86, melanger(laiton, ombre, 0.6)),
                (1, ombre),
            ),
        )
        painter.setPen(crayon(translucide("#5B3413", 160), 0.008 * self.r))
        painter.drawPath(bague)

        zone, u = self.places.plaque(), self.places.unite
        plaque = QPainterPath()
        plaque.addRoundedRect(zone, 3 * u, 3 * u)
        painter.fillPath(plaque.translated(0, 1.2 * u), translucide("#1A0C08", 110))
        painter.fillPath(
            plaque,
            degrade_haut_bas(
                zone.top(),
                zone.bottom(),
                *(
                    (part, self.lumiere(couleur, 0.10))
                    for part, couleur in (
                        (0, "#FFF0CC"),
                        (0.2, "#F6D493"),
                        (0.6, "#E8B768"),
                        (1, "#C08A42"),
                    )
                ),
            ),
        )
        painter.setPen(crayon(ombre, 0.8 * u))
        painter.drawPath(plaque)


# 3 -- Flocons -----------------------------------------------------------------


class Flocons:
    """
    Flocons dans la boule : ils tombent doucement, et tourbillonnent si on la secoue.

    Les places sont en parts du rayon de la boule, depuis son centre.
    """

    NOMBRE = 170

    # Flocons encore en l'air quand la boule est calme ; les autres se sont posés
    EN_L_AIR = 62

    # Hauteur de la neige au sol, et bord du verre
    SOL, VERRE = 0.765, 0.955

    # Temps que met un tourbillon à faiblir, en secondes
    REPOS_S = 1.15

    def __init__(self) -> None:
        self._hasard = random.Random(12)
        self._temps = 0.0
        self.agitation = 0.0

        self._flocons = []
        for rang in range(self.NOMBRE):
            x, y = self._place_libre()
            self._flocons.append(
                {
                    "x": x,
                    "y": y,
                    "vx": 0.0,
                    "vy": 0.0,
                    "pose": rang >= self.EN_L_AIR,
                    "age": 9.0,
                    "taille": self._hasard.choice((0.010, 0.012, 0.013, 0.016, 0.022)),
                    "chute": self._hasard.uniform(0.07, 0.15),
                    "elan": self._hasard.uniform(1.2, 3.4),
                    "phase": self._hasard.uniform(0, math.tau),
                }
            )

    def _place_libre(self) -> tuple[float, float]:
        """Place au hasard dans la boule, au-dessus de la neige."""

        while True:
            x, y = self._hasard.uniform(-1, 1), self._hasard.uniform(-1, self.SOL)
            if math.hypot(x, y) < 0.92:
                return x, y

    def secouer(self) -> None:
        """Soulève toute la neige."""

        self.agitation = 1.0
        for flocon in self._flocons:
            if flocon["pose"]:
                flocon["pose"], flocon["age"] = False, 0.0
                flocon["x"] = self._hasard.uniform(-0.55, 0.55)
                flocon["y"] = self.SOL - self._hasard.uniform(0, 0.08)
                flocon["vx"] = self._hasard.uniform(-0.8, 0.8)
                flocon["vy"] = -self._hasard.uniform(0.8, 2.6)

    def avancer(self, delta_s: float) -> None:
        """Fait avancer les flocons du temps écoulé."""

        self._temps += delta_s
        self.agitation *= math.exp(-delta_s / self.REPOS_S)
        if self.agitation < 0.004:
            self.agitation = 0.0

        force, t = self.agitation, self._temps
        inertie = min(1.0, 3.5 * delta_s)
        en_l_air = sum(not flocon["pose"] for flocon in self._flocons)

        for f in self._flocons:
            if f["pose"]:
                continue

            # Le tourbillon tourne autour du centre ; sans lui, le flocon descend
            # en se balançant
            x, y, phase = f["x"], f["y"], f["phase"]
            vx = 0.045 * math.sin(0.9 * t + phase)
            vy = f["chute"]
            if force:
                vx += force * (-y * f["elan"] + 0.9 * math.sin(4.3 * t + phase))
                vy += force * (x * f["elan"] + 0.9 * math.cos(3.7 * t + 2 * phase))
            f["vx"] += (vx - f["vx"]) * inertie
            f["vy"] += (vy - f["vy"]) * inertie
            f["x"] = x = x + f["vx"] * delta_s
            f["y"] = y = y + f["vy"] * delta_s
            f["age"] += delta_s

            distance = math.hypot(x, y)
            if distance > self.VERRE:
                f["x"] = x = x * self.VERRE / distance
                f["y"] = y = y * self.VERRE / distance

            if y > self.SOL:
                if force > 0.2:
                    f["y"], f["vy"] = self.SOL, -abs(f["vy"]) * 0.6
                elif en_l_air > self.EN_L_AIR:
                    f["pose"] = True
                    en_l_air -= 1
                else:
                    # Un nouveau flocon apparaît peu à peu en haut de la boule
                    f["x"] = x = self._hasard.uniform(-0.80, 0.80)
                    f["y"] = -math.sqrt(self.VERRE**2 - x * x)
                    f["vx"], f["vy"], f["age"] = 0.0, f["chute"], 0.0

    def dessiner(self, painter: QPainter, centre: QPointF, rayon: float) -> None:
        """Dessine les flocons en l'air."""

        painter.setPen(Qt.PenStyle.NoPen)
        for f in self._flocons:
            if f["pose"]:
                continue
            visible = min(1.0, f["age"] / 0.7)

            # Les gros flocons, tout près du verre, sont plus transparents
            alpha = 235 - 5500 * max(0.0, f["taille"] - 0.010)
            painter.setBrush(QColor(255, 255, 255, round(alpha * visible)))
            r = f["taille"] * rayon
            painter.drawEllipse(
                QPointF(centre.x() + f["x"] * rayon, centre.y() + f["y"] * rayon), r, r
            )


def dessiner_voile(
    painter: QPainter, centre: QPointF, rayon: float, force: float, nuit: float
) -> None:
    """
    Neige soulevée si épaisse qu'elle cache la scène.

    force : de 0 à 1 ; nuit : part de la nuit, où le blanc éblouirait.
    """

    if force <= 0.003:
        return
    voile = QRadialGradient(centre, rayon)
    for part, blanc in ((0, "#F7FAFF"), (0.80, "#E6EEFC"), (1, "#C3D2EE")):
        teinte = melanger(blanc, "#7F8CC8", 0.50 * nuit)
        voile.setColorAt(part, translucide(teinte, round(255 * force)))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(voile)
    painter.drawEllipse(centre, rayon, rayon)
