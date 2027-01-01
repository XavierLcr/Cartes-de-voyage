################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_6_Paysages                                    #
# 4.3.6.2 – Paysage de forêt                                                   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from typing import Callable

from PyQt6.QtCore import QLineF, QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QImage,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
    QRadialGradient,
)

from _0_Utilitaires._0_02_couleurs import (
    assombrir,
    avec_alpha,
    degrade_haut_bas,
    eclaircir,
    melanger,
)
from _4_Interface._4_3_Dessins._4_3_6_Paysages._4_3_6_0_outils import (
    chemin_relief,
    creer_profil,
    creer_vignettes,
    dessiner_arbre,
    dessiner_feuillage,
    nuancier,
    Paysage,
    poser_bande,
    poser_image,
    poser_vignette,
    repetitions,
)


# 1 -- Éléments du décor -------------------------------------------------------


## 1.1 -- Arbres ---------------------------------------------------------------


def _dessiner_sapin(
    painter: QPainter,
    rng: random.Random,
    x: float,
    y: float,
    taille: float,
    couleur: QColor,
    couleur_tronc: QColor,
    etages: int = 9,
) -> None:
    """Sapin aux branches retombantes, éclairé par la gauche."""
    painter.setBrush(assombrir(couleur_tronc, 0.20))
    painter.drawRect(
        QRectF(x - taille * 0.016, y - taille * 0.16, taille * 0.032, taille * 0.16)
    )
    elancement = rng.uniform(0.19, 0.25)

    for i in range(etages):
        t = i / etages
        y_bas = y - taille * (0.08 + 0.84 * t)
        y_haut = y_bas - taille * (0.30 - 0.12 * t)
        demi = taille * elancement * (1 - t) ** 0.85 + taille * 0.012
        teinte = melanger(assombrir(couleur, 0.24), couleur, 0.25 + 0.75 * t)

        # Bas de l'étage en dents irrégulières, pointes relevées
        n = 4
        gauche, droite = [], []
        for k in range(n, 0, -1):
            u = k / n
            retombee = taille * 0.030 * u * rng.uniform(0.6, 1.3)
            gauche.append(QPointF(x - demi * u, y_bas + retombee))
            gauche.append(QPointF(x - demi * (u - 0.13), y_bas - taille * 0.012))
            droite.append(QPointF(x + demi * u, y_bas + retombee))
            droite.append(QPointF(x + demi * (u - 0.13), y_bas - taille * 0.012))

        milieu = QPointF(x, y_bas + taille * 0.012)
        sommet = QPointF(x, max(y_haut, y - taille))

        # Chaque étage est à l'ombre du suivant et s'éclaire vers ses pointes
        y_ombre = y_bas - taille * 0.105 * (1 - 0.55 * t)
        for cote, sombre, clair in (
            (droite, 0.46, assombrir(teinte, 0.10)),
            (gauche, 0.34, melanger(teinte, "#C6D37C", 0.22 + 0.10 * t)),
        ):
            painter.setBrush(
                degrade_haut_bas(
                    y_ombre, y_bas + taille * 0.01, assombrir(teinte, sombre), clair
                )
            )
            painter.drawPolygon(QPolygonF([sommet, *cote, milieu]))

        # Rameaux au soleil
        painter.setBrush(melanger(teinte, "#DDE49A", 0.34))
        for _ in range(3):
            u = rng.uniform(0.25, 0.85)
            xr, yr = x - demi * u, y_bas - taille * 0.018 * (1 - u)
            painter.drawPolygon(
                QPolygonF(
                    [
                        QPointF(xr, yr + taille * 0.012),
                        QPointF(xr + demi * 0.16, yr - taille * 0.022),
                        QPointF(xr + demi * 0.24, yr),
                    ]
                )
            )


def _dessiner_bouleau(
    painter: QPainter,
    rng: random.Random,
    x: float,
    y: float,
    taille: float,
    couleur: QColor,
) -> None:
    """Bouleau au tronc blanc et au feuillage léger."""
    largeur = taille * 0.026
    penche = rng.uniform(-0.05, 0.05) * taille
    degrade = QLinearGradient(x - largeur, 0.0, x + largeur, 0.0)
    degrade.setColorAt(0.0, QColor("#FBF8EF"))
    degrade.setColorAt(1.0, QColor("#B9B7AB"))
    painter.setBrush(QBrush(degrade))
    painter.drawPolygon(
        QPolygonF(
            [
                QPointF(x - largeur * 0.62, y),
                QPointF(x + penche - largeur * 0.25, y - taille * 0.90),
                QPointF(x + penche + largeur * 0.25, y - taille * 0.90),
                QPointF(x + largeur * 0.62, y),
            ]
        )
    )
    painter.setBrush(QColor("#4A463F"))
    for _ in range(9):
        t = rng.uniform(0.02, 0.62)
        painter.drawRect(
            QRectF(
                x + penche * t + largeur * rng.uniform(-0.5, 0.05),
                y - taille * t,
                largeur * rng.uniform(0.25, 0.5),
                max(0.6, taille * 0.006),
            )
        )

    for dx, dy, echelle in ((-0.10, 0.56, 0.75), (0.11, 0.62, 0.75), (0.0, 0.78, 1.0)):
        dessiner_feuillage(
            painter,
            rng,
            x + penche * dy + dx * taille,
            y - dy * taille,
            taille * 0.17 * echelle,
            taille * 0.20 * echelle,
            couleur,
            22,
        )


def _dessiner_futaie(
    painter: QPainter,
    rng: random.Random,
    x: float,
    y: float,
    hauteur: float,
    largeur: float,
    couleur: QColor,
) -> None:
    """Grand tronc de premier plan, dont la cime dépasse le haut de l'image."""
    chemin = QPainterPath(QPointF(x - largeur * 1.25, y))
    chemin.quadTo(
        QPointF(x - largeur * 0.52, y - hauteur * 0.05),
        QPointF(x - largeur * 0.48, y - hauteur * 0.22),
    )
    chemin.lineTo(x - largeur * 0.36, y - hauteur)
    chemin.lineTo(x + largeur * 0.36, y - hauteur)
    chemin.lineTo(x + largeur * 0.50, y - hauteur * 0.22)
    chemin.quadTo(
        QPointF(x + largeur * 0.55, y - hauteur * 0.05),
        QPointF(x + largeur * 1.40, y),
    )
    chemin.closeSubpath()

    degrade = QLinearGradient(x - largeur * 0.6, 0.0, x + largeur * 0.6, 0.0)
    degrade.setColorAt(0.0, melanger(couleur, "#E9CF9C", 0.42))
    degrade.setColorAt(0.35, couleur)
    degrade.setColorAt(1.0, assombrir(couleur, 0.48))
    painter.fillPath(chemin, QBrush(degrade))

    # Écorce : stries verticales, puis mousse au pied
    painter.save()
    painter.setClipPath(chemin)
    for _ in range(26):
        xs = x + largeur * rng.uniform(-0.45, 0.45)
        ys = y - hauteur * rng.uniform(0.0, 0.95)
        painter.setPen(
            QPen(
                avec_alpha(assombrir(couleur, 0.55), rng.randint(70, 140)),
                max(0.7, largeur * 0.045),
            )
        )
        painter.drawLine(
            QPointF(xs, ys),
            QPointF(xs + largeur * rng.uniform(-0.06, 0.06), ys - hauteur * 0.09),
        )
    painter.setPen(Qt.PenStyle.NoPen)
    for _ in range(26):
        painter.setBrush(avec_alpha(rng.choice(("#7F9A45", "#93AD52")), 175))
        painter.drawEllipse(
            QPointF(
                x - largeur * rng.uniform(-0.2, 1.1),
                y - abs(rng.gauss(0.0, 0.035)) * hauteur,
            ),
            largeur * 0.20,
            largeur * 0.13,
        )
    painter.restore()


## 1.2 -- Sous-bois ------------------------------------------------------------


def _dessiner_fougere(
    painter: QPainter,
    rng: random.Random,
    x: float,
    y: float,
    taille: float,
    couleur: QColor,
) -> None:
    """Touffe de fougère : des frondes arquées, bordées de folioles."""
    frondes = [-1.15, 1.10, -0.80, 0.78, -0.42, 0.45, 0.05]

    for angle in frondes:
        angle += rng.uniform(-0.12, 0.12)
        longueur = taille * rng.uniform(0.80, 1.05)
        teinte = melanger(
            assombrir(couleur, 0.20),
            "#B9CF62",
            0.62 - 0.30 * angle + rng.uniform(-0.1, 0.1),
        )
        bout = QPointF(
            x + math.sin(angle) * longueur, y - math.cos(angle * 0.72) * longueur * 0.72
        )
        controle = QPointF(
            x + math.sin(angle) * longueur * 0.35,
            y - longueur * (0.95 - 0.18 * abs(angle)),
        )

        def point(t):
            u = 1 - t
            return QPointF(
                u * u * x + 2 * u * t * controle.x() + t * t * bout.x(),
                u * u * y + 2 * u * t * controle.y() + t * t * bout.y(),
            )

        folioles = []
        for k in range(1, 11):
            p, q = point(k / 11), point(k / 11 + 0.06)
            dx, dy = q.x() - p.x(), q.y() - p.y()
            norme = math.hypot(dx, dy) or 1.0
            dx, dy = dx / norme, dy / norme
            demi = longueur * 0.17 * math.sin(math.pi * (0.16 + 0.80 * k / 11))
            for sens in (-1, 1):
                folioles.append(
                    QLineF(
                        p,
                        QPointF(
                            p.x() + demi * (dx * 0.55 - sens * dy),
                            p.y() + demi * (dy * 0.55 + sens * dx),
                        ),
                    )
                )
        painter.setPen(
            QPen(
                teinte,
                max(0.8, taille * 0.042),
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
            )
        )
        painter.drawLines(folioles)

    painter.setPen(Qt.PenStyle.NoPen)


def _dessiner_champignon(
    painter: QPainter, x: float, y: float, taille: float, chapeau: QColor
) -> None:
    """Petit champignon ; les chapeaux rouges portent des points blancs."""
    painter.setBrush(QColor("#F1E8D6"))
    painter.drawRoundedRect(
        QRectF(x - taille * 0.13, y - taille * 0.62, taille * 0.26, taille * 0.64),
        taille * 0.10,
        taille * 0.10,
    )
    calotte = QPainterPath(QPointF(x - taille * 0.52, y - taille * 0.50))
    calotte.cubicTo(
        QPointF(x - taille * 0.45, y - taille * 1.15),
        QPointF(x + taille * 0.45, y - taille * 1.15),
        QPointF(x + taille * 0.52, y - taille * 0.50),
    )
    calotte.quadTo(
        QPointF(x, y - taille * 0.38), QPointF(x - taille * 0.52, y - taille * 0.50)
    )
    painter.fillPath(
        calotte,
        degrade_haut_bas(
            y - taille,
            y - taille * 0.45,
            eclaircir(chapeau, 0.20),
            assombrir(chapeau, 0.15),
        ),
    )
    if chapeau.red() > 190 and chapeau.green() < 90:
        painter.setBrush(QColor("#FFF9EE"))
        for dx, dy, r in ((-0.24, 0.66, 0.07), (0.02, 0.82, 0.08), (0.26, 0.64, 0.06)):
            painter.drawEllipse(
                QPointF(x + dx * taille, y - dy * taille), r * taille, r * taille * 0.8
            )


## 1.3 -- Animaux --------------------------------------------------------------


def _dessiner_cervide(
    painter: QPainter, x: float, y: float, taille: float, sens: int, cerf: bool
) -> None:
    """Cerf aux aguets, ou biche en train de brouter."""
    robe = QColor("#A5713F")
    painter.save()
    painter.translate(x, y)
    painter.scale(taille * sens, taille)

    painter.setBrush(QColor(30, 45, 25, 70))
    painter.drawEllipse(QPointF(0.0, 0.0), 0.46, 0.035)

    # Pattes : les plus éloignées dans l'ombre
    for px, teinte in (
        (-0.20, assombrir(robe, 0.35)),
        (0.17, assombrir(robe, 0.35)),
        (-0.27, assombrir(robe, 0.12)),
        (0.24, assombrir(robe, 0.12)),
    ):
        painter.setBrush(teinte)
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(px - 0.045, -0.46),
                    QPointF(px + 0.045, -0.46),
                    QPointF(px + 0.018, -0.22),
                    QPointF(px + 0.022, 0.0),
                    QPointF(px - 0.014, 0.0),
                    QPointF(px - 0.018, -0.22),
                ]
            )
        )

    corps = QPainterPath(QPointF(-0.34, -0.62))
    corps.cubicTo(QPointF(-0.15, -0.72), QPointF(0.12, -0.64), QPointF(0.26, -0.70))
    corps.cubicTo(QPointF(0.40, -0.62), QPointF(0.34, -0.42), QPointF(0.20, -0.40))
    corps.cubicTo(QPointF(0.05, -0.36), QPointF(-0.10, -0.38), QPointF(-0.24, -0.40))
    corps.cubicTo(QPointF(-0.38, -0.44), QPointF(-0.38, -0.56), QPointF(-0.34, -0.62))
    painter.fillPath(
        corps,
        degrade_haut_bas(-0.72, -0.36, eclaircir(robe, 0.18), assombrir(robe, 0.10)),
    )
    painter.setBrush(QColor("#F4E6CC"))
    painter.drawEllipse(QPointF(-0.35, -0.55), 0.035, 0.075)

    # Encolure et tête
    xt, yt = (0.46, -1.02) if cerf else (0.60, -0.20)
    painter.setBrush(eclaircir(robe, 0.05))
    dx, dy = xt - 0.24, yt + 0.58
    norme = math.hypot(dx, dy)
    nx, ny = -dy / norme, dx / norme
    painter.drawPolygon(
        QPolygonF(
            [
                QPointF(0.24 + nx * 0.13, -0.58 + ny * 0.13),
                QPointF(xt + nx * 0.055, yt + ny * 0.055),
                QPointF(xt - nx * 0.055, yt - ny * 0.055),
                QPointF(0.24 - nx * 0.13, -0.58 - ny * 0.13),
            ]
        )
    )
    painter.save()
    painter.translate(xt, yt)
    painter.rotate(18 if cerf else 52)
    painter.drawEllipse(QPointF(0.06, 0.0), 0.115, 0.058)
    painter.setBrush(assombrir(robe, 0.55))
    painter.drawEllipse(QPointF(0.165, 0.004), 0.022, 0.024)
    painter.drawEllipse(QPointF(0.055, -0.018), 0.012, 0.012)
    painter.setBrush(assombrir(robe, 0.10))
    painter.drawEllipse(QPointF(-0.055, -0.055), 0.062, 0.024)
    painter.restore()

    if cerf:
        painter.setPen(
            QPen(
                QColor("#E6D3AC"),
                0.024,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
            )
        )
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for s in (-1, 1):
            bois = QPainterPath(QPointF(xt - 0.005, yt - 0.05))
            bois.cubicTo(
                QPointF(xt + s * 0.10, yt - 0.14),
                QPointF(xt + s * 0.25, yt - 0.20),
                QPointF(xt + s * 0.19, yt - 0.44),
            )
            painter.drawPath(bois)
            for (xa, ya), (xb, yb) in (
                ((0.10, -0.15), (0.13, -0.28)),
                ((0.18, -0.24), (0.28, -0.32)),
                ((0.20, -0.32), (0.11, -0.42)),
            ):
                painter.drawLine(
                    QPointF(xt + s * xa, yt + ya), QPointF(xt + s * xb, yt + yb)
                )
    painter.restore()


# 2 -- Classe de paysage -------------------------------------------------------


class PaysageForet(Paysage):
    """
    Dessine un paysage forestier défilant derrière le train.

    Le décor est constitué de plusieurs plans :

        - ciel du matin ;
        - crêtes de sapins noyées dans la brume ;
        - lisière de la forêt ;
        - clairière, avec son étang, ses bouleaux et ses cerfs ;
        - rayons de soleil ;
        - grands arbres et fougères proches ;
        - sol forestier au bord de la voie.

    Les différents plans défilent à des vitesses différentes afin de créer
    un effet de parallaxe. Chacun est peint une seule fois, sur une bande qui
    se répète sans raccord : l'afficher ensuite ne coûte presque rien.

    Paramètres particuliers disponibles dans `peindre` via **kwargs :

        densite : float
            Multiplicateur de densité des arbres. Défaut : 1.0.

        proportion_coniferes : float
            Proportion approximative de conifères. Défaut : 0.35.

        brume : float
            Intensité de la brume entre 0 et 1. Défaut : 0.45.

        oiseaux : bool
            Affiche quelques oiseaux lointains. Défaut : True.
    """

    def __init__(
        self,
        graine: int = 57,
        couleur_ciel_haut: QColor | str = "#8FC3D2",
        couleur_ciel_bas: QColor | str = "#FBF1D3",
        couleur_colline: QColor | str = "#8DB0AE",
        couleur_foret_loin: QColor | str = "#6E9A88",
        couleur_foret_moyenne: QColor | str = "#4E8257",
        couleur_foret_proche: QColor | str = "#3C7040",
        couleur_tronc: QColor | str = "#7A5A40",
        couleur_sol: QColor | str = "#8FAE58",
        couleur_sous_bois: QColor | str = "#4C7A3C",
    ):
        super().__init__(graine)

        self.couleur_ciel_haut = QColor(couleur_ciel_haut)
        self.couleur_ciel_bas = QColor(couleur_ciel_bas)
        self.couleur_colline = QColor(couleur_colline)
        self.couleur_foret_loin = QColor(couleur_foret_loin)
        self.couleur_foret_moyenne = QColor(couleur_foret_moyenne)
        self.couleur_foret_proche = QColor(couleur_foret_proche)
        self.couleur_tronc = QColor(couleur_tronc)
        self.couleur_sol = QColor(couleur_sol)
        self.couleur_sous_bois = QColor(couleur_sous_bois)

        # Réglages d'affichage, modifiables dans `peindre`
        self._densite = 1.0
        self._proportion_coniferes = 0.35
        self._brume = 0.45
        self._oiseaux = True

    # 2.1 -- Préparation des plans ---------------------------------------------

    def _choisir_plans(self, bande: Callable, h: float, r: float) -> list[Callable]:
        """Liste les plans, du plus lointain au plus proche."""

        return [
            bande(self._peindre_cretes, 1.8, r * 0.28, r * 0.86, 0.014),
            bande(self._peindre_lisiere, 2.0, r * 0.26, r * 0.92, 0.042),
            bande(self._peindre_clairiere, 2.6, r * 0.30, r + 2, 0.09),
            bande(self._peindre_rayons, 1.8, 0.0, r, 0.011),
            bande(self._peindre_grands_arbres, 3.2, 0.0, r + 2, 0.20),
            bande(self._peindre_bord_de_voie, 2.4, r - h * 0.075, h, 1.0),
        ]

    def _creer_ciel(self, w: float, h: float, y_rail: float, ratio: float) -> QImage:
        """Peint le ciel, immobile."""
        image = QImage(
            math.ceil(w * ratio), math.ceil(h * ratio), QImage.Format.Format_RGB32
        )
        image.setDevicePixelRatio(ratio)
        scene = QRectF(0.0, 0.0, w + 1, h + 1)

        painter = QPainter(image)
        painter.fillRect(
            scene,
            degrade_haut_bas(
                0.0,
                y_rail * 0.72,
                self.couleur_ciel_haut,
                melanger(self.couleur_ciel_haut, "#EDF3EA", 0.62),
                self.couleur_ciel_bas,
            ),
        )

        # Soleil voilé, à gauche
        lueur = QRadialGradient(QPointF(w * 0.24, y_rail * 0.22), h * 0.62)
        lueur.setColorAt(0.0, QColor(255, 253, 236, 255))
        lueur.setColorAt(0.10, QColor(255, 251, 226, 225))
        lueur.setColorAt(0.40, QColor(255, 247, 212, 90))
        lueur.setColorAt(1.0, QColor(255, 247, 212, 0))
        painter.fillRect(scene, QBrush(lueur))
        painter.end()
        return image

    # 2.2 -- Lointain ----------------------------------------------------------

    def _voiler(
        self,
        painter: QPainter,
        periode: float,
        y_haut: float,
        y_bas: float,
        force: float,
    ) -> None:
        """Noie de brume le bas de ce qui est déjà peint sur la bande."""
        alpha = round(255 * min(1.0, force * self._brume / 0.45))
        painter.save()
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceAtop)
        painter.fillRect(
            QRectF(0.0, y_haut, periode, y_bas - y_haut + 1),
            degrade_haut_bas(
                y_haut, y_bas, QColor(246, 243, 222, 0), QColor(246, 243, 222, alpha)
            ),
        )
        painter.restore()

    def _peindre_cretes(self, painter, rng, periode, h, y_rail) -> None:
        """Trois crêtes hérissées de sapins, de plus en plus proches."""
        for y, amplitude, taille, melange in (
            (0.540, 0.070, 0.030, 0.42),
            (0.610, 0.055, 0.042, 0.18),
            (0.690, 0.045, 0.058, 0.0),
        ):
            onde = creer_profil(
                rng, periode, ((h * 1.2, 1.0), (h * 0.50, 0.45), (h * 0.20, 0.12))
            )
            relief = lambda x: y_rail * (y - amplitude * onde(x))
            teinte = melanger(
                melanger(self.couleur_foret_loin, self.couleur_colline, melange * 2),
                self.couleur_ciel_bas,
                melange,
            )

            # Les cimes, d'un seul trait en dents de scie
            pointes = []
            x = 0.0
            while x < periode:
                t = h * taille * rng.uniform(0.55, 1.15)
                pointes.append((x, t))
                x += t * rng.uniform(0.22, 0.42)
            painter.setBrush(teinte)
            for x, t in pointes:
                for xr in repetitions(x, t, periode):
                    pied = relief(x) + t * 0.35
                    painter.drawPolygon(
                        QPolygonF(
                            [
                                QPointF(xr, pied - t * 1.35),
                                QPointF(xr + t * 0.13, pied - t * 0.80),
                                QPointF(xr + t * 0.08, pied - t * 0.80),
                                QPointF(xr + t * 0.26, pied),
                                QPointF(xr - t * 0.26, pied),
                                QPointF(xr - t * 0.08, pied - t * 0.80),
                                QPointF(xr - t * 0.13, pied - t * 0.80),
                            ]
                        )
                    )
            painter.fillPath(
                chemin_relief(relief, periode, y_rail * 0.86, h * 0.02), teinte
            )
            self._voiler(
                painter, periode, y_rail * (y - amplitude), y_rail * (y + 0.13), 0.80
            )

    def _peindre_rangee(
        self,
        painter: QPainter,
        rng: random.Random,
        periode: float,
        sol: Callable[[float], float],
        espacement: float,
        tailles: tuple[float, float],
        couleur: QColor,
        details: int,
    ) -> None:
        """Rangée serrée de feuillus et de sapins."""
        n = max(3, round(periode * self._densite / espacement))

        def arbre(p, i):
            conifere = (i + 0.5) / modeles < self._proportion_coniferes + 0.15
            taille = rng.uniform(*tailles)
            teinte = melanger(
                couleur,
                rng.choice(
                    ("#2F6552", "#39704A") if conifere else ("#8FA844", "#5E8F45")
                ),
                rng.uniform(0.0, 0.40),
            )
            if conifere:
                _dessiner_sapin(
                    p, rng, 0.0, 0.0, taille * 1.15, teinte, self.couleur_tronc
                )
            else:
                dessiner_arbre(
                    p, rng, 0.0, 0.0, taille, teinte, self.couleur_tronc, details
                )

        modeles = 10
        arbres = creer_vignettes(
            painter, modeles, tailles[1] * 1.10, tailles[1] * 1.32, arbre
        )
        precedent = None
        for i in range(n):
            x = periode * (i + rng.uniform(-0.3, 0.3)) / n
            precedent = rng.choice([a for a in arbres if a is not precedent])
            poser_vignette(painter, precedent, x, sol(x), periode)

    def _peindre_lisiere(self, painter, rng, periode, h, y_rail) -> None:
        """Lisière de la forêt, au fond de la clairière."""
        onde = creer_profil(rng, periode, ((h * 1.4, 1.0), (h * 0.6, 0.4)))
        sol = lambda x: y_rail * (0.800 - 0.014 * onde(x))
        fond = melanger(self.couleur_foret_moyenne, self.couleur_ciel_bas, 0.30)

        self._peindre_rangee(
            painter,
            rng,
            periode,
            lambda x: sol(x) - h * 0.012,
            h * 0.085,
            (h * 0.15, h * 0.24),
            fond,
            20,
        )
        self._voiler(painter, periode, y_rail * 0.50, y_rail * 0.80, 0.55)
        self._peindre_rangee(
            painter,
            rng,
            periode,
            sol,
            h * 0.125,
            (h * 0.12, h * 0.21),
            melanger(self.couleur_foret_moyenne, self.couleur_ciel_bas, 0.14),
            24,
        )
        painter.fillPath(
            chemin_relief(sol, periode, y_rail * 0.92, h * 0.03),
            melanger(self.couleur_sol, self.couleur_ciel_bas, 0.22),
        )
        self._voiler(painter, periode, y_rail * 0.62, y_rail * 0.82, 0.48)

    # 2.3 -- Clairière ---------------------------------------------------------

    def _peindre_etang(self, painter, rng, x, y, largeur, h) -> None:
        """Étang calme, ses reflets et ses roseaux."""
        hauteur = largeur * 0.13
        painter.setBrush(melanger(self.couleur_sol, "#5D6B3A", 0.55))
        painter.drawEllipse(QPointF(x, y + h * 0.003), largeur * 0.52, hauteur * 0.56)
        eau = QPainterPath()
        eau.addEllipse(QPointF(x, y), largeur * 0.50, hauteur * 0.50)
        painter.fillPath(
            eau,
            degrade_haut_bas(
                y - hauteur / 2, y + hauteur / 2, "#6F9B8C", "#A9CBC4", "#E9EDDA"
            ),
        )

        painter.save()
        painter.setClipPath(eau)
        for _ in range(9):
            painter.setBrush(QColor(255, 255, 245, rng.randint(70, 150)))
            painter.drawEllipse(
                QPointF(
                    x + largeur * rng.uniform(-0.4, 0.4),
                    y + hauteur * rng.uniform(-0.3, 0.45),
                ),
                largeur * rng.uniform(0.03, 0.10),
                h * 0.0012,
            )
        painter.restore()

        for cote in (-1, 1):
            for _ in range(11):
                xr = x + cote * largeur * rng.uniform(0.40, 0.53)
                yr = y + hauteur * rng.uniform(0.0, 0.42)
                t = h * rng.uniform(0.026, 0.046)
                painter.setPen(QPen(QColor("#6F8A3E"), max(0.8, h * 0.0022)))
                painter.drawLine(QPointF(xr, yr), QPointF(xr + cote * t * 0.12, yr - t))
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor("#7A5230"))
                painter.drawEllipse(
                    QPointF(xr + cote * t * 0.12, yr - t), h * 0.0024, h * 0.0065
                )

    def _peindre_clairiere(self, painter, rng, periode, h, y_rail) -> None:
        """Clairière ensoleillée, bouleaux, étang et cerfs."""
        onde = creer_profil(rng, periode, ((h * 1.5, 1.0), (h * 0.6, 0.35)))
        relief = lambda x: y_rail * (0.845 - 0.018 * onde(x))
        x_etang = periode * rng.uniform(0.55, 0.65)

        # Bouquets d'arbres, à l'écart de l'étang
        n = max(3, round(periode * self._densite / (h * 0.36)))
        for i in range(n):
            x = periode * (i + rng.uniform(0.15, 0.85)) / n
            if abs(x - x_etang) < h * 0.34:
                continue
            for k in range(rng.randint(2, 4)):
                xa = x + h * (0.055 * k + rng.uniform(-0.012, 0.012))
                conifere = rng.random() < self._proportion_coniferes
                taille = h * (
                    rng.uniform(0.20, 0.31) if conifere else rng.uniform(0.19, 0.27)
                )
                teinte = melanger(
                    self.couleur_foret_moyenne,
                    "#3F7A4E" if conifere else "#A9BC4C",
                    rng.uniform(0.25, 0.60),
                )
                graine = rng.random()
                for xr in repetitions(xa, taille, periode):
                    hasard = random.Random(graine)
                    y = relief(xr) + h * 0.010
                    if conifere:
                        _dessiner_sapin(
                            painter, hasard, xr, y, taille, teinte, self.couleur_tronc
                        )
                    else:
                        _dessiner_bouleau(painter, hasard, xr, y, taille, teinte)

        painter.fillPath(
            chemin_relief(relief, periode, y_rail + 4, h * 0.03),
            degrade_haut_bas(
                y_rail * 0.83,
                y_rail,
                melanger(self.couleur_sol, "#F0E9A8", 0.48),
                self.couleur_sol,
                assombrir(self.couleur_sol, 0.24),
            ),
        )

        # Herbes de la clairière
        herbes = nuancier(
            assombrir(self.couleur_sol, 0.20).rgba(),
            melanger(self.couleur_sol, "#E7E59A", 0.55).rgba(),
            6,
        )
        for _ in range(round(periode / h * 150)):
            x = rng.uniform(0.0, periode)
            v = rng.random()
            y = relief(x) + (y_rail - relief(x)) * (0.05 + 0.90 * v)
            t = h * (0.005 + 0.010 * v)
            painter.setBrush(herbes[int(6 * rng.random())])
            painter.drawPolygon(
                QPolygonF(
                    [
                        QPointF(x - t * 0.9, y - t * 0.9),
                        QPointF(x - t * 0.2, y),
                        QPointF(x + t * 0.1, y - t * 1.3),
                        QPointF(x + t * 0.3, y),
                        QPointF(x + t * 1.0, y - t * 0.7),
                        QPointF(x + t * 0.5, y + t * 0.1),
                        QPointF(x - t * 0.5, y + t * 0.1),
                    ]
                )
            )

        # Étang, cerf et biches
        graine = rng.random()
        y_etang = y_rail * 0.888
        for xr in repetitions(x_etang, h * 0.5, periode):
            self._peindre_etang(
                painter, random.Random(graine), xr, y_etang, h * 0.50, h
            )
            _dessiner_cervide(
                painter, xr - h * 0.37, y_etang - h * 0.012, h * 0.098, 1, True
            )
            _dessiner_cervide(
                painter, xr + h * 0.36, y_etang - h * 0.004, h * 0.080, -1, False
            )
            _dessiner_cervide(
                painter, xr + h * 0.50, y_etang - h * 0.018, h * 0.074, 1, False
            )

    def _peindre_rayons(self, painter, rng, periode, h, y_rail) -> None:
        """Rayons de soleil obliques, traversant la clairière."""
        n = max(3, round(periode / (h * 0.42)))
        for i in range(n):
            x = periode * (i + rng.uniform(0.2, 0.8)) / n
            largeur = h * rng.uniform(0.03, 0.10)
            fuite = h * 0.34
            alpha = rng.randint(34, 62)
            for xr in repetitions(x, h, periode):
                painter.setBrush(
                    degrade_haut_bas(
                        0.0,
                        y_rail * 0.94,
                        QColor(255, 250, 214, alpha),
                        QColor(255, 250, 214, round(alpha * 0.7)),
                        QColor(255, 250, 214, 0),
                    )
                )
                painter.drawPolygon(
                    QPolygonF(
                        [
                            QPointF(xr, 0.0),
                            QPointF(xr + largeur, 0.0),
                            QPointF(xr + largeur * 2.1 + fuite, y_rail * 0.94),
                            QPointF(xr + fuite, y_rail * 0.94),
                        ]
                    )
                )

    # 2.4 -- Premier plan ------------------------------------------------------

    def _peindre_grands_arbres(self, painter, rng, periode, h, y_rail) -> None:
        """Hauts troncs, sapins et fougères tout près de la voie."""
        y_sol = y_rail * 0.985
        n = max(2, round(periode * self._densite / (h * 0.80)))

        for i in range(n):
            x = periode * (i + rng.uniform(0.20, 0.60)) / n

            # Un sapin ou un feuillu entier entre deux troncs
            conifere = rng.random() < self._proportion_coniferes + 0.25
            xa = x + periode / n * rng.uniform(0.42, 0.58)
            taille = h * (
                rng.uniform(0.32, 0.42) if conifere else rng.uniform(0.24, 0.31)
            )
            graine = rng.random()
            for xr in repetitions(xa, taille, periode):
                hasard = random.Random(graine)
                if conifere:
                    _dessiner_sapin(
                        painter,
                        hasard,
                        xr,
                        y_sol,
                        taille,
                        melanger(self.couleur_foret_proche, "#2E6650", 0.4),
                        self.couleur_tronc,
                        11,
                    )
                else:
                    dessiner_arbre(
                        painter,
                        hasard,
                        xr,
                        y_sol,
                        taille,
                        melanger(self.couleur_foret_proche, "#6E9440", 0.4),
                        self.couleur_tronc,
                        60,
                    )

            # Le tronc, et son feuillage qui déborde en haut de l'image
            largeur = h * rng.uniform(0.042, 0.062)
            graine = rng.random()
            for xr in repetitions(x, h * 0.45, periode):
                hasard = random.Random(graine)
                _dessiner_futaie(
                    painter, hasard, xr, y_sol, y_sol + 2, largeur, self.couleur_tronc
                )
                for dx, dy, echelle in (
                    (-0.29, 0.000, 0.75),
                    (0.28, 0.004, 0.80),
                    (-0.16, 0.022, 0.95),
                    (0.15, 0.016, 1.0),
                    (0.00, 0.012, 1.1),
                ):
                    dessiner_feuillage(
                        painter,
                        hasard,
                        xr + dx * h,
                        (dy + hasard.uniform(-0.01, 0.01)) * h,
                        h * 0.115 * echelle,
                        h * 0.068 * echelle,
                        self.couleur_foret_proche,
                        44,
                    )

        # Buissons puis fougères au ras du sol
        def buisson(p, i):
            r = h * rng.uniform(0.018, 0.036)
            dessiner_feuillage(
                p, rng, 0.0, -r * 0.35, r * 1.5, r, self.couleur_sous_bois, 18
            )

        def fougere(p, i):
            _dessiner_fougere(
                p, rng, 0.0, 0.0, h * (0.050 + 0.005 * i), self.couleur_sous_bois
            )

        buissons = creer_vignettes(painter, 10, h * 0.15, h * 0.09, buisson)
        fougeres = creer_vignettes(painter, 8, h * 0.20, h * 0.11, fougere)

        for i in range(round(periode / (h * 0.048))):
            x = h * 0.048 * i + rng.uniform(-0.02, 0.02) * h
            poser_vignette(painter, rng.choice(buissons), x, y_rail, periode)
        for i in range(round(periode / (h * 0.105))):
            x = h * 0.105 * (i + rng.uniform(-0.3, 0.3))
            poser_vignette(painter, rng.choice(fougeres), x, y_rail, periode)

    def _peindre_bord_de_voie(self, painter, rng, periode, h, y_rail) -> None:
        """Sol forestier : mousse, feuilles mortes, fougères et champignons."""
        mousse = melanger(self.couleur_sous_bois, "#7D8C45", 0.35)
        painter.fillRect(
            QRectF(0.0, y_rail - h * 0.010, periode, h),
            degrade_haut_bas(
                y_rail,
                h,
                melanger(mousse, "#A3A057", 0.35),
                mousse,
                assombrir(mousse, 0.30),
            ),
        )
        herbes = nuancier(
            assombrir(mousse, 0.25).rgba(),
            melanger(mousse, "#C9D276", 0.60).rgba(),
            8,
        )

        def touffe(x, y, t):
            painter.setBrush(herbes[int(8 * rng.random())])
            brins = [(rng.uniform(-0.5, 0.5), rng.uniform(0.5, 1.0)) for _ in range(4)]
            for xr in repetitions(x, t, periode):
                for dx, haut in brins:
                    painter.drawPolygon(
                        QPolygonF(
                            [
                                QPointF(xr + (dx * 0.7 - 0.07) * t, y),
                                QPointF(xr + dx * 1.3 * t, y - haut * t),
                                QPointF(xr + (dx * 0.7 + 0.07) * t, y),
                            ]
                        )
                    )

        for i in range(round(periode / (h * 0.011))):
            touffe(i * h * 0.011, y_rail + h * 0.004, h * rng.uniform(0.012, 0.030))

        # Sous le ballast : feuilles mortes et herbes mêlées
        y_debut = y_rail + h * 0.07
        if y_debut >= h:
            return
        surface = periode * (h - y_debut) / (h * h)
        feuilles = [
            QColor(c) for c in ("#B9762F", "#C9993D", "#8C5A30", "#A9A04A", "#D0853A")
        ]
        elements = []
        for _ in range(round(surface * 1500)):
            elements.append((rng.uniform(y_debut, h * 1.01), rng.random() < 0.42))
        for y, feuille in sorted(elements):
            x = rng.uniform(0.0, periode)
            if not feuille:
                touffe(x, y, h * rng.uniform(0.010, 0.020))
                continue
            painter.save()
            painter.translate(x, y)
            painter.rotate(rng.uniform(0.0, 180.0))
            painter.setBrush(feuilles[int(5 * rng.random())])
            painter.drawEllipse(QPointF(0.0, 0.0), h * 0.0062, h * 0.0028)
            painter.restore()

        for _ in range(round(periode / (h * 0.20))):
            x, y = rng.uniform(0.0, periode), rng.uniform(y_debut + h * 0.035, h * 1.02)
            chapeau = QColor(rng.choice(("#CF3B2C", "#CF3B2C", "#B98249", "#D9A05A")))
            groupe = [
                (rng.uniform(-0.02, 0.02) * h, h * rng.uniform(0.014, 0.024))
                for _ in range(3)
            ]
            for xr in repetitions(x, h * 0.05, periode):
                for dx, t in groupe:
                    _dessiner_champignon(painter, xr + dx, y, t, chapeau)

    # 2.5 -- Éléments animés ---------------------------------------------------

    def _dessiner_oiseaux(
        self, painter: QPainter, w: float, h: float, temps: float
    ) -> None:
        """Vol d'oiseaux lointains, au battement d'ailes lent."""
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(
            QPen(
                QColor(70, 88, 92, 150),
                max(1.0, h * 0.0032),
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
            )
        )
        etendue = w + h * 0.5
        x0 = (w * 0.45 + temps * h * 0.018) % etendue - h * 0.2

        for i, (dx, dy, t) in enumerate(
            (
                (0.0, 0.0, 1.0),
                (-0.055, -0.022, 0.85),
                (-0.060, 0.026, 0.9),
                (-0.115, 0.004, 0.75),
            )
        ):
            x, y = x0 + dx * h, h * (0.17 + dy)
            aile = h * 0.020 * t
            leve = aile * (0.45 + 0.40 * math.sin(temps * 5.0 + i * 1.3))
            chemin = QPainterPath(QPointF(x - aile, y - leve * 0.35))
            chemin.quadTo(QPointF(x - aile * 0.45, y - leve), QPointF(x, y))
            chemin.quadTo(
                QPointF(x + aile * 0.45, y - leve), QPointF(x + aile, y - leve * 0.35)
            )
            painter.drawPath(chemin)
        painter.setPen(Qt.PenStyle.NoPen)

    def _dessiner_pollen(
        self, painter: QPainter, w: float, y_rail: float, distance: float, temps: float
    ) -> None:
        """Poussières dorées qui flottent dans la lumière."""
        rng = random.Random(self.graine + 31)
        for _ in range(26):
            phase = rng.uniform(0.0, math.tau)
            x = (
                rng.random() * w
                - distance * rng.uniform(0.09, 0.17)
                + 9.0 * math.sin(temps * 0.5 + phase)
            ) % w
            y = y_rail * rng.uniform(0.45, 0.93) + 7.0 * math.sin(
                temps * 0.7 + phase * 2
            )
            eclat = 0.5 + 0.5 * math.sin(temps * 1.4 + phase * 3)
            r = y_rail * rng.uniform(0.0025, 0.0050)
            painter.setBrush(QColor(255, 247, 190, round(50 + 150 * eclat)))
            painter.drawEllipse(QPointF(x, y), r, r)

    # 2.6 -- Dessin principal --------------------------------------------------

    def _regler(self, reglages: dict) -> None:
        """Reçoit `densite`, `proportion_coniferes`, `brume` et `oiseaux`."""

        valeurs = (
            max(0.20, float(reglages.get("densite", 1.0))),
            max(0.0, min(1.0, float(reglages.get("proportion_coniferes", 0.35)))),
            max(0.0, min(1.0, float(reglages.get("brume", 0.45)))),
        )
        if valeurs != (self._densite, self._proportion_coniferes, self._brume):
            self._densite, self._proportion_coniferes, self._brume = valeurs
            self._cle = None
        self._oiseaux = bool(reglages.get("oiseaux", True))

    def _composer(
        self, painter: QPainter, w: float, distance: float, temps: float
    ) -> None:
        """Superpose les plans, du plus lointain au plus proche."""
        _, h, y_rail, _ = self._cle
        poser_image(painter, self._ciel, 0.0, 0.0)

        if self._oiseaux:
            self._dessiner_oiseaux(painter, w, h, temps)

        for i, bande in enumerate(self._bandes):
            poser_bande(painter, bande, w, distance, temps)
            if i == 3:
                self._dessiner_pollen(painter, w, y_rail, distance, temps)
