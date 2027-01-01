################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_8_Fetes                                       #
# 4.3.8.3 – Père Noël, son traîneau et ses rennes                              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random
from collections.abc import Callable

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath

from _0_Utilitaires._0_02_couleurs import avec_alpha, degrade_haut_bas
from _4_Interface._4_3_Dessins._4_3_0_outils import (
    courbe,
    crayon,
    nageoire,
    poser_tache,
    ruban,
    tache_floue,
)

# Tout est dessiné vers la droite, dans un repère dont l'origine est le milieu du
# traîneau. L'attelage va de -22 à 100 environ.
ARRIERE, AVANT = -24.0, 102.0


# 1 -- Rennes ------------------------------------------------------------------


def _patte(
    p: QPainter,
    hanche: QPointF,
    cuisse: float,
    jarret: float,
    arriere: bool,
    poil: QColor,
    sabot: QColor,
) -> None:
    """
    Patte à trois articulations.

    cuisse : angle avec la verticale, positif vers l'avant ; jarret : pli du bas de
    la patte, toujours vers l'arrière ; en degrés.
    """

    def suivant(depart: QPointF, angle: float, longueur: float) -> QPointF:
        rad = math.radians(angle)
        return depart + QPointF(math.sin(rad), math.cos(rad)) * longueur

    genou = suivant(hanche, cuisse, 4.0)
    # Le jarret d'une patte arrière est cassé vers l'arrière, même tendu
    cheville = suivant(genou, cuisse - jarret - (16 if arriere else 0), 4.0)
    bout = suivant(cheville, cuisse - 0.75 * jarret + (6 if arriere else 0), 1.7)
    points = [(q.x(), q.y()) for q in (hanche, genou, cheville, bout)]
    p.fillPath(ruban(points, [3.4 if arriere else 2.7, 1.7, 1.15, 1.2]), poil)
    p.setPen(crayon(sabot, 1.5))
    p.drawLine(cheville + (bout - cheville) * 0.65, bout + (bout - cheville) * 0.25)
    p.setPen(Qt.PenStyle.NoPen)


def _renne(
    p: QPainter,
    x: float,
    y: float,
    phase: float,
    teinte: Callable,
    loin: bool = False,
    nez_rouge: bool = False,
) -> None:
    """Renne au galop dans les airs ; x, y : milieu du corps."""

    p.save()
    p.translate(x, y + 0.9 * math.sin(phase))
    p.rotate(2.6 * math.cos(phase))
    poil = teinte("#7E5438" if loin else "#A06E49")
    sombre = teinte("#5E3D2B" if loin else "#7A5137")
    clair = teinte("#B08C6C" if loin else "#E3C6A2")
    bois = teinte("#B89A74" if loin else "#EBD3A6")
    sabot = teinte("#33252B")

    # Galop : les pattes avant se tendent quand les pattes arrière poussent
    for decalage, couleur in ((0.55, sombre), (0.0, poil)):
        a, b = math.sin(phase + decalage), math.sin(phase + 2.5 + decalage)
        _patte(p, QPointF(5.4, 2.0), 26 + 40 * a, 42 - 34 * a, False, couleur, sabot)
        _patte(p, QPointF(-6.0, 1.4), -8 + 40 * b, 30 - 22 * b, True, couleur, sabot)

    # Bois, derrière la tête
    for dx, dy in ((1.1, 0.5), (0, 0)):
        for chemin in (
            [(12.0, -8.6), (10.0, -12.0), (10.6, -16.4), (13.2, -18.6)],
            [(10.1, -12.6), (7.8, -14.2), (7.2, -16.8)],
            [(10.5, -15.4), (8.8, -17.6), (9.0, -19.4)],
            [(11.0, -10.4), (13.6, -12.0), (14.6, -14.0)],
        ):
            p.setPen(crayon(bois, 1.0))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawPath(courbe([(a + dx, b + dy) for a, b in chemin]))
    p.setPen(Qt.PenStyle.NoPen)

    # Queue, corps, encolure et tête
    p.fillPath(
        nageoire(
            (-8.4, -2.4), ((-11.4, -4.6), (-11.0, -1.6)), ((-9.4, 0.2), (-8.2, 0.4))
        ),
        clair,
    )
    corps = courbe(
        [
            (-9.0, -0.6),
            (-7.0, -3.9),
            (-1.0, -3.6),
            (4.4, -4.4),
            (7.6, -7.6),
            (9.4, -10.4),
            (11.8, -11.0),
            (14.6, -9.0),
            (16.6, -7.2),
            (15.6, -5.6),
            (12.6, -6.0),
            (10.8, -3.6),
            (9.2, 0.6),
            (6.4, 3.4),
            (0.6, 2.8),
            (-4.0, 2.6),
            (-7.6, 3.2),
        ],
        fermee=True,
    )
    p.fillPath(corps, poil)
    p.save()
    p.setClipPath(corps, Qt.ClipOperation.IntersectClip)
    p.setBrush(avec_alpha(clair, 215))
    p.drawEllipse(QPointF(0.6, 4.4), 7.2, 2.4)  # ventre
    p.drawEllipse(QPointF(10.6, -2.2), 2.7, 4.2)  # poitrail
    p.setBrush(avec_alpha(clair, 150))
    p.drawEllipse(QPointF(15.8, -6.4), 2.0, 1.5)  # museau
    p.restore()
    p.fillPath(
        nageoire(
            (10.4, -10.2), ((7.6, -12.0), (6.8, -9.8)), ((8.2, -8.6), (10.4, -9.2))
        ),
        sombre,
    )
    p.setBrush(sabot)
    p.drawEllipse(QPointF(12.9, -8.6), 0.62, 0.72)
    if nez_rouge:
        p.save()
        p.setOpacity(p.opacity() * 0.75)
        poser_tache(
            p, tache_floue(QColor("#FF5A4E").rgb(), 0.4), QPointF(16.7, -6.8), 5, 5
        )
        p.restore()
        p.setBrush(QColor("#F2414A"))
        p.drawEllipse(QPointF(16.6, -6.8), 1.35, 1.25)
    else:
        p.drawEllipse(QPointF(16.4, -6.8), 0.95, 0.85)

    # Harnais rouge et grelot
    p.setBrush(Qt.BrushStyle.NoBrush)
    for points in (
        [(4.0, -4.3), (3.4, -0.4), (4.4, 3.2)],
        [(7.2, -7.0), (9.6, -4.4), (10.8, -3.6)],
    ):
        p.setPen(crayon(teinte("#C4304A"), 1.35))
        p.drawPath(courbe(points))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(teinte("#FFD36A"))
    p.drawEllipse(QPointF(9.9, -3.3), 1.05, 1.05)
    p.restore()


# 2 -- Traîneau ----------------------------------------------------------------


def _traineau(p: QPainter, phase: float, teinte: Callable) -> None:
    """Traîneau rouge chargé de cadeaux, conduit par le père Noël."""

    rouge, sombre, clair = teinte("#C22B40"), teinte("#861C30"), teinte("#E8586A")
    dore, dore_sombre = teinte("#F6CE78"), teinte("#B07A34")
    blanc, ombre_blanche = teinte("#FFFFFF"), teinte("#D5DDF0")

    # Hotte et cadeaux, derrière
    hotte = courbe(
        [
            (-16, -5),
            (-18.6, -11),
            (-16.4, -17),
            (-11, -20),
            (-5.6, -17),
            (-3.4, -10),
            (-4, -4),
        ],
        fermee=True,
    )
    for forme, couleur, lien in (
        (QRectF(-17.4, -21.0, 6.4, 6.4), "#5E8FD0", "#FFF3CF"),
        (QRectF(-10.0, -23.4, 5.6, 7.0), "#6BB07C", "#F6CE78"),
    ):
        p.save()
        p.translate(forme.center())
        p.rotate(-13 if forme.left() < -12 else 11)
        boite = QRectF(
            -forme.width() / 2, -forme.height() / 2, forme.width(), forme.height()
        )
        p.fillRect(boite, teinte(couleur))
        p.fillRect(QRectF(-0.7, boite.top(), 1.4, boite.height()), teinte(lien))
        p.setBrush(teinte(lien))
        for sens in (-1, 1):
            p.drawEllipse(QPointF(sens * 1.4, boite.top() - 0.8), 1.5, 0.95)
        p.restore()
    p.fillPath(
        hotte, degrade_haut_bas(-20, -4, (0, teinte("#A9825A")), (1, teinte("#6F4E36")))
    )
    p.setPen(crayon(teinte("#5A3E2C"), 0.8))
    p.setBrush(Qt.BrushStyle.NoBrush)
    for points in (
        [(-14.8, -15.6), (-13.4, -10), (-14, -5)],
        [(-9, -18.6), (-9.6, -12), (-8.6, -6)],
    ):
        p.drawPath(courbe(points))
    p.setPen(crayon(dore, 1.2))
    p.drawPath(courbe([(-15.4, -17.0), (-10.8, -17.8), (-6.2, -16.2)]))
    p.setPen(Qt.PenStyle.NoPen)

    # Père Noël : manteau, puis bras qui salue
    manteau = courbe(
        [(-2.6, -3), (-2.8, -9.4), (0.6, -13.4), (5.0, -13.2), (8.2, -8.8), (8.4, -3)],
        fermee=True,
    )
    p.fillPath(
        manteau, degrade_haut_bas(-13, -3, (0, clair), (0.4, rouge), (1, sombre))
    )
    p.setPen(crayon(blanc, 1.7))
    p.drawLine(QPointF(4.2, -12.4), QPointF(5.4, -4))
    p.setPen(Qt.PenStyle.NoPen)

    salut = 14 * math.sin(phase * 0.42)
    p.save()
    p.translate(0.6, -11.2)
    p.rotate(salut - 58)
    p.fillPath(ruban([(0, 0), (-1.6, -4.0), (-0.8, -8.0)], [4.0, 3.8, 3.2]), rouge)
    p.setPen(crayon(blanc, 1.9))
    p.drawLine(QPointF(-2.3, -8.2), QPointF(0.7, -8.5))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(teinte("#3F6E58"))
    p.drawEllipse(QPointF(-0.7, -10.2), 1.9, 2.0)
    p.drawEllipse(QPointF(1.0, -9.6), 0.8, 1.1)
    p.restore()

    # Tête : barbe, visage, bonnet dont le pompon flotte
    vent = 1.2 * math.sin(phase * 0.8)
    p.setBrush(ombre_blanche)
    p.drawEllipse(QPointF(4.4, -13.8), 4.4, 3.9)
    p.setBrush(teinte("#F6C7A6"))
    p.drawEllipse(QPointF(5.0, -17.2), 3.5, 3.4)
    bonnet = nageoire(
        (1.4, -18.4),
        ((1.6, -24.4), (5.4, -23.6)),
        ((9.0, -22.4), (8.4, -18.8)),
    )
    p.fillPath(bonnet, rouge)
    pointe = ruban(
        [(4.6, -22.4), (1.0, -23.6), (-2.6, -21.6 + 0.6 * vent), (-4.6, -19.0 + vent)],
        [3.6, 3.2, 2.2, 1.2],
    )
    p.fillPath(pointe, rouge)
    p.setBrush(blanc)
    p.drawEllipse(QPointF(-4.9, -18.6 + vent), 1.6, 1.6)
    p.setPen(crayon(blanc, 2.1))
    p.drawLine(QPointF(1.8, -18.7), QPointF(8.2, -19.2))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(teinte("#EE9C86"))
    p.drawEllipse(QPointF(8.2, -16.4), 1.0, 0.9)
    p.setBrush(teinte("#2A2A3A"))
    p.drawEllipse(QPointF(6.4, -17.4), 0.55, 0.65)
    p.setBrush(blanc)
    for x, y, rx, ry in (
        (4.8, -13.0, 3.7, 3.2),
        (6.8, -14.4, 2.2, 1.6),
        (3.0, -15.0, 1.7, 1.9),
        (4.6, -10.6, 2.1, 1.9),
    ):
        p.drawEllipse(QPointF(x, y), rx, ry)

    # Bras qui tient les rênes
    p.fillPath(ruban([(5.0, -9.8), (8.6, -7.4), (12.0, -8.6)], [4.0, 3.7, 3.1]), clair)
    p.setPen(crayon(blanc, 1.9))
    p.drawLine(QPointF(11.4, -10.1), QPointF(12.2, -7.2))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(teinte("#3F6E58"))
    p.drawEllipse(QPointF(13.6, -8.9), 1.8, 1.6)

    # Patins, puis caisse à la proue enroulée
    p.setBrush(Qt.BrushStyle.NoBrush)
    patin = courbe(
        [
            (-19, 6.2),
            (-10, 8.4),
            (6, 8.6),
            (15, 7.0),
            (20, 2.4),
            (18.8, -1.6),
            (16.4, -0.2),
        ]
    )
    for couleur, epaisseur in ((dore_sombre, 2.0), (dore, 1.2)):
        p.setPen(crayon(couleur, epaisseur))
        for x in (-10.0, 6.0):
            p.drawLine(QPointF(x, 2), QPointF(x + 1.0, 8.2))
        p.drawPath(patin)
    p.setPen(Qt.PenStyle.NoPen)
    caisse = QPainterPath(QPointF(-18.8, -11.0))
    caisse.cubicTo(-16.0, -10.6, -15.6, -6.4, -12.0, -5.2)
    caisse.cubicTo(-6.0, -3.4, 4.0, -3.0, 9.0, -4.4)
    caisse.cubicTo(12.4, -5.6, 12.4, -9.6, 16.0, -9.4)
    caisse.cubicTo(18.8, -9.0, 18.6, -5.8, 16.6, -5.8)
    caisse.cubicTo(17.4, -0.6, 14.0, 4.4, 7.0, 4.8)
    caisse.lineTo(-11.0, 4.6)
    caisse.cubicTo(-17.4, 3.4, -20.2, -3.6, -21.6, -9.0)
    caisse.cubicTo(-21.8, -11.0, -20.0, -11.8, -18.8, -11.0)
    p.fillPath(caisse, degrade_haut_bas(-10, 5, (0, clair), (0.42, rouge), (1, sombre)))
    p.setPen(crayon(dore, 1.1))
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawPath(caisse)
    p.setPen(crayon(dore, 0.8))
    p.drawPath(
        courbe(
            [
                (-13.0, 0.4),
                (-8.6, -1.8),
                (-4.6, 0.6),
                (-0.6, -1.6),
                (3.4, 0.8),
                (7.4, -1.4),
                (11.4, 0.4),
            ]
        )
    )
    p.setPen(Qt.PenStyle.NoPen)


# 3 -- Attelage ----------------------------------------------------------------


def dessiner_attelage(painter: QPainter, phase: float, teinte: Callable) -> None:
    """
    Dessine le traîneau et ses quatre rennes, au centre du repère.

    phase : avancée du galop ; teinte : fonction qui donne à une couleur de plein jour
    la lumière du moment.
    """

    painter.setPen(Qt.PenStyle.NoPen)
    rennes = ((50.0, -4.0, 0.0, False), (80.0, -6.0, 1.7, True))
    for x, y, retard, _ in rennes:
        _renne(painter, x + 5, y - 3.4, phase + retard + 0.9, teinte, loin=True)

    # Rênes, des mains du père Noël jusqu'aux harnais
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon(teinte("#7A3040"), 0.8))
    for dy in (0.0, 1.6):
        painter.drawPath(
            courbe([(14, -8.8 + 0.3 * dy), (32, -3.6 + dy), (54, -7.6), (84, -10.2)])
        )
    painter.setPen(crayon(teinte("#6B4630"), 0.9))
    painter.drawPath(courbe([(16, 1.0), (30, 1.6), (46, -1.8), (76, -4.0)]))
    painter.setPen(Qt.PenStyle.NoPen)

    for x, y, retard, nez_rouge in rennes:
        _renne(painter, x, y, phase + retard, teinte, nez_rouge=nez_rouge)
    _traineau(painter, phase, teinte)


# 4 -- Vol ---------------------------------------------------------------------


class VolDuPereNoel:
    """
    Père Noël qui traverse le ciel de temps en temps, dans une traînée d'étoiles.

    Il entre et sort hors de la carte, tantôt vers la droite, tantôt vers la gauche.
    """

    DUREE = 12.0  # d'une traversée, en secondes
    PAUSE = (9.0, 18.0)  # entre deux traversées
    PREMIER = 1.6  # attente à l'ouverture de l'onglet
    HAUTEURS = (0.115, 0.150)  # en parts de la hauteur de la carte
    TAILLE = 0.0036  # du repère de l'attelage, en part de la hauteur

    def __init__(self) -> None:
        self._rng = random.Random()
        self._temps = 0.0
        self._sens = -1
        self._hauteur = 0.13
        self.reposer()

        # Poussière d'étoiles : retard sur le traîneau, écart, taille et phase
        self._etoiles = [
            (
                (i + self._rng.random()) / 34,
                self._rng.uniform(-6, 6),
                self._rng.uniform(0.7, 1.7),
                self._rng.uniform(0, math.tau),
            )
            for i in range(34)
        ]

    def reposer(self) -> None:
        """Prépare une traversée, peu après l'ouverture de l'onglet."""

        self._debut = None
        self._attente = self.PREMIER

    @property
    def en_vol(self) -> bool:
        """Vrai pendant une traversée."""

        return self._debut is not None

    def avancer(self, delta_s: float, libre: bool = True) -> None:
        """Fait voler l'attelage ; libre : personne d'autre n'est dans le ciel."""

        self._temps += delta_s
        if self.en_vol:
            if self._temps - self._debut > self.DUREE:
                self._debut = None
                self._attente = self._rng.uniform(*self.PAUSE)
            return
        self._attente -= delta_s
        if self._attente <= 0 and libre:
            self._debut = self._temps
            self._sens = -self._sens
            self._hauteur = self._rng.uniform(*self.HAUTEURS)

    def _place(self, rect: QRectF, u: float, t: float) -> QPointF:
        """Milieu du traîneau, en parts ``t`` de la traversée, vers la droite."""

        # La traînée d'étoiles doit aussi avoir quitté la carte
        debut, fin = -(AVANT + 4) * u, rect.width() + (-ARRIERE + 46) * u
        y = self._hauteur + 0.022 * math.sin(2.1 * math.tau * t + 0.6)
        return QPointF(debut + (fin - debut) * t, y * rect.height())

    def dessiner(
        self, painter: QPainter, rect: QRectF, teinte: Callable, nuit: float
    ) -> None:
        """Dessine l'attelage là où son vol l'a mené, et ses étoiles."""

        if not self.en_vol:
            return
        u = self.TAILLE * rect.height()
        t = (self._temps - self._debut) / self.DUREE

        painter.save()
        painter.translate(rect.topLeft())
        if self._sens < 0:
            painter.translate(rect.width(), 0)
            painter.scale(-1, 1)

        # Étoiles, là où le traîneau est passé
        painter.setPen(Qt.PenStyle.NoPen)
        tache = tache_floue(QColor("#FFE9A8").rgb(), 0.4)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        opacite = painter.opacity()
        for retard, ecart, taille, phase in self._etoiles:
            age = (retard + self._temps * 0.42) % 1.0
            centre = self._place(rect, u, t - age * 0.10)
            centre += QPointF(-20, ecart * (0.5 + age) + 5 + 8 * age * age) * u
            if not 0 < centre.x() < rect.width():
                continue
            brille = (1 - age) * (0.65 + 0.35 * math.sin(7 * self._temps + phase))
            painter.setOpacity(opacite * brille * (0.75 + 0.25 * nuit))
            poser_tache(painter, tache, centre, 2.6 * taille * u, 2.6 * taille * u)
            painter.setBrush(QColor("#FFF6D8" if nuit > 0.4 else "#F2B93B"))
            r = 0.95 * taille * u
            etoile = nageoire(
                (centre.x(), centre.y() - 1.7 * r),
                *(
                    (
                        (centre.x(), centre.y()),
                        (centre.x() + dx * r * 1.7, centre.y() + dy * r * 1.7),
                    )
                    for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1))
                ),
            )
            painter.drawPath(etoile)
        painter.setOpacity(opacite)

        centre, apres = self._place(rect, u, t), self._place(rect, u, t + 0.004)
        pente = math.degrees(math.atan2(apres.y() - centre.y(), apres.x() - centre.x()))
        painter.translate(centre)
        painter.rotate(0.8 * pente)
        painter.scale(u, u)
        dessiner_attelage(painter, self._temps * 7.4, teinte)
        painter.restore()
