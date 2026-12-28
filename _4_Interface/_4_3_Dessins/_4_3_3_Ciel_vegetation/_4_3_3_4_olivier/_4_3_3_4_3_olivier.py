################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_3_Ciel_vegetation/_4_3_3_4_olivier            #
# 4.3.3.4.3 – Classe de création d'un olivier                                  #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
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

from _4_Interface._4_3_Dessins._4_3_3_Ciel_vegetation._4_3_3_4_olivier._4_3_3_4_1_olive import (
    Olive,
)
from _4_Interface._4_3_Dessins._4_3_3_Ciel_vegetation._4_3_3_4_olivier._4_3_3_4_2_feuille_olivier import (
    FeuilleOlivier,
)


# 1 -- Classe Olivier ----------------------------------------------------------


class Olivier:
    """
    Représente un olivier méditerranéen stylisé.

    L'arbre possède :
        - un tronc épais, fait de brins torsadés qui deviennent les branches ;
        - une écorce gris-beige dont les stries suivent la torsion ;
        - des bouquets de feuillage ombrés, éclairés par le haut à gauche ;
        - des rameaux de FeuilleOlivier rangées par paires ;
        - des olives dont la quantité et la maturité varient avec la saison.

    Le décor est généré une seule fois à partir d'une graine, de sorte que
    l'arbre conserve exactement la même forme lors des redimensionnements.
    """

    # Longueurs relatives à la largeur de l'arbre
    LONGUEUR_FEUILLE = 0.078
    LONGUEUR_OLIVE = 0.044

    # Largeur / hauteur prévue, pour garder les angles des rameaux
    PROPORTION = 0.80

    def __init__(
        self,
        n_feuilles: int = 220,
        n_olives: int = 38,
        couleur_bois: QColor | str = "#817763",
        couleur_bois_clair: QColor | str = "#AAA18A",
        couleur_bois_sombre: QColor | str = "#4F493D",
        couleur_feuille: QColor | str = "#71805D",
        couleur_feuille_dessous: QColor | str = "#ADB29A",
        mois: int = 8,
        graine: int | None = 42,
    ) -> None:
        self.n_feuilles = n_feuilles
        self.n_olives = n_olives

        self.couleur_bois = QColor(couleur_bois)
        self.couleur_bois_clair = QColor(couleur_bois_clair)
        self.couleur_bois_sombre = QColor(couleur_bois_sombre)

        self.couleur_feuille = QColor(couleur_feuille)
        self.couleur_feuille_dessous = QColor(couleur_feuille_dessous)

        self.graine = graine

        # État saisonnier
        self.mois = 8
        self.densite_feuillage = 1.0
        self.densite_olives = 1.0
        self.maturite_olives = 0.35

        # Éléments générés
        self.brins = []
        self.branches = []
        self.bouquets = []
        self.feuilles = []
        self.olives = []

        # Image conservée d'un dessin à l'autre
        self._image = None
        self._clef_image = None

        self._generer()
        self.set_mois(mois)

    # 1.1 -- Saison ------------------------------------------------------------

    def set_mois(
        self,
        mois: int,
    ) -> None:
        """
        Modifie l'état saisonnier de l'olivier.

        La densité du feuillage, la présence des fruits et leur maturité
        évoluent automatiquement selon le mois.
        """

        self.mois = max(
            1,
            min(12, int(mois)),
        )

        # Hiver
        if self.mois in (1, 2):
            self.densite_feuillage = 0.82
            self.densite_olives = 0.05
            self.maturite_olives = 1.0

        # Début du printemps
        elif self.mois in (3, 4):
            self.densite_feuillage = 0.90
            self.densite_olives = 0.0
            self.maturite_olives = 0.0

        # Floraison / nouaison
        elif self.mois == 5:
            self.densite_feuillage = 1.0
            self.densite_olives = 0.05
            self.maturite_olives = 0.0

        # Jeunes olives
        elif self.mois == 6:
            self.densite_feuillage = 1.0
            self.densite_olives = 0.45
            self.maturite_olives = 0.05

        elif self.mois == 7:
            self.densite_feuillage = 1.0
            self.densite_olives = 0.75
            self.maturite_olives = 0.15

        # Été
        elif self.mois == 8:
            self.densite_feuillage = 1.0
            self.densite_olives = 1.0
            self.maturite_olives = 0.30

        elif self.mois == 9:
            self.densite_feuillage = 0.98
            self.densite_olives = 1.0
            self.maturite_olives = 0.50

        # Automne : maturation
        elif self.mois == 10:
            self.densite_feuillage = 0.95
            self.densite_olives = 1.0
            self.maturite_olives = 0.70

        elif self.mois == 11:
            self.densite_feuillage = 0.90
            self.densite_olives = 0.85
            self.maturite_olives = 0.90

        # Fin de récolte
        else:
            self.densite_feuillage = 0.85
            self.densite_olives = 0.35
            self.maturite_olives = 1.0

        # Mise à jour de la maturité de chaque fruit
        for olive in self.olives:
            maturite = self.maturite_olives + olive["decalage_maturite"]

            olive["objet"].maturite = max(
                0.0,
                min(1.0, maturite),
            )

    # 1.2 -- Génération --------------------------------------------------------

    def _generer(self) -> None:
        """Génère la structure fixe de l'arbre : bois, bouquets, feuilles, olives."""

        rng = random.Random(self.graine)

        self._generer_bois(rng)
        self._generer_bouquets(rng)
        self._generer_olives(rng)

    def _generer_bois(self, rng: random.Random) -> None:
        """
        Génère les brins du tronc et les branches.

        Chaque brin part d'une racine, s'enroule autour des autres puis devient
        une grosse branche : le bois est ainsi continu du sol au feuillage. Un
        brin est une suite de points (x, y, demi-largeur).
        """

        def varier(points, ampleur=0.012):
            return [
                (
                    x + rng.uniform(-ampleur, ampleur),
                    y + (rng.uniform(-ampleur, ampleur) if 0.1 < y < 0.9 else 0.0),
                    demi_largeur * rng.uniform(0.92, 1.08),
                )
                for x, y, demi_largeur in points
            ]

        # Du plus éloigné au plus proche
        self.brins = [
            varier(brin)
            for brin in (
                # Brin central, en retrait
                [
                    (-0.02, 0.995, 0.070),
                    (0.00, 0.91, 0.100),
                    (0.00, 0.82, 0.090),
                    (0.02, 0.67, 0.065),
                    (-0.01, 0.50, 0.036),
                    (0.03, 0.30, 0.016),
                ],
                # Brin parti de la droite, qui devient la branche gauche
                [
                    (0.27, 1.000, 0.005),
                    (0.175, 0.965, 0.034),
                    (0.090, 0.88, 0.076),
                    (0.055, 0.77, 0.082),
                    (-0.020, 0.65, 0.066),
                    (-0.14, 0.53, 0.040),
                    (-0.30, 0.38, 0.014),
                ],
                # Brin parti de la gauche, qui devient la branche droite
                [
                    (-0.26, 1.000, 0.005),
                    (-0.175, 0.970, 0.036),
                    (-0.095, 0.88, 0.082),
                    (-0.050, 0.77, 0.086),
                    (0.030, 0.65, 0.068),
                    (0.14, 0.53, 0.042),
                    (0.29, 0.37, 0.014),
                ],
                # Racine de devant, qui recouvre le pied des deux autres
                [
                    (0.105, 1.005, 0.006),
                    (0.060, 0.965, 0.038),
                    (0.030, 0.88, 0.046),
                    (0.035, 0.79, 0.030),
                    (0.050, 0.71, 0.006),
                ],
            )
        ]

        # Branches secondaires, visibles dans les trouées du feuillage
        self.branches = [
            varier(branche)
            for branche in (
                [(-0.10, 0.60, 0.022), (-0.24, 0.52, 0.014), (-0.36, 0.44, 0.007)],
                [(0.10, 0.59, 0.022), (0.24, 0.51, 0.014), (0.36, 0.43, 0.007)],
                [(-0.01, 0.50, 0.024), (-0.09, 0.36, 0.014), (-0.18, 0.22, 0.006)],
                [(0.00, 0.46, 0.022), (0.12, 0.34, 0.014), (0.21, 0.20, 0.006)],
            )
        ]

    def _generer_bouquets(self, rng: random.Random) -> None:
        """
        Génère les bouquets de feuillage et leurs rameaux.

        Les bouquets sont rangés de l'arrière vers l'avant, et de haut en bas :
        le dessus éclairé de l'un recouvre ainsi le dessous ombré du précédent.
        """

        # (x, y, rayon x, rayon y, devant le bois)
        modeles = [
            (0.00, 0.27, 0.30, 0.17, False),
            (-0.22, 0.36, 0.21, 0.13, False),
            (0.22, 0.35, 0.21, 0.13, False),
            (0.03, 0.14, 0.21, 0.115, True),
            (-0.20, 0.21, 0.20, 0.120, True),
            (0.24, 0.21, 0.19, 0.120, True),
            (0.03, 0.31, 0.19, 0.105, True),
            (-0.33, 0.35, 0.155, 0.105, True),
            (0.34, 0.35, 0.150, 0.105, True),
            (-0.17, 0.43, 0.150, 0.080, True),
            (0.20, 0.44, 0.150, 0.080, True),
        ]

        surface_totale = sum(rx * ry for _, _, rx, ry, _ in modeles)

        self.feuilles = []
        self.bouquets = []

        for x, y, rx, ry, devant in modeles:
            bouquet = {
                "x": x + rng.uniform(-0.02, 0.02),
                "y": y + rng.uniform(-0.015, 0.015),
                "rx": rx * rng.uniform(0.93, 1.05),
                "ry": ry * rng.uniform(0.93, 1.05),
                "devant": devant,
                "contour": [rng.uniform(0.66, 0.84) for _ in range(18)],
                "rameaux": [],
                "olives": [],
            }

            # Fond de feuillage : petites touches rangées de l'ombre à la lumière
            bouquet["touches"] = sorted(
                (
                    self._generer_touche(rng, bouquet)
                    for _ in range(int(5000 * rx * ry))
                ),
                key=lambda touche: touche["lumiere"],
            )

            n_feuilles = round(self.n_feuilles * rx * ry / surface_totale)

            while n_feuilles > 0:
                rameau = self._generer_rameau(rng, bouquet)
                bouquet["rameaux"].append(rameau)
                n_feuilles -= len(rameau["feuilles"])

            # Les rameaux éclairés passent par-dessus les rameaux dans l'ombre
            bouquet["rameaux"].sort(key=lambda rameau: rameau["lumiere"])
            self.bouquets.append(bouquet)

    def _generer_touche(self, rng: random.Random, bouquet: dict) -> dict:
        """Génère une feuille de fond, réduite à une simple touche de couleur."""

        angle = rng.uniform(0, 2 * math.pi)
        rayon = math.sqrt(rng.random())
        u, v = math.cos(angle) * rayon, math.sin(angle) * rayon

        return {
            "x": bouquet["x"] + u * bouquet["rx"],
            "y": bouquet["y"] + v * bouquet["ry"],
            "direction": math.atan2(v - 0.35, u) + rng.gauss(0, 0.6),
            "longueur": self.LONGUEUR_FEUILLE * rng.uniform(0.6, 0.95),
            "lumiere": -0.35 * u - 0.75 * v + rng.gauss(0, 0.28),
        }

    def _generer_rameau(self, rng: random.Random, bouquet: dict) -> dict:
        """Génère un rameau : une tige, des paires de feuilles et une feuille au bout."""

        # Départ dans le bouquet, direction vers l'extérieur
        angle = rng.uniform(0, 2 * math.pi)
        rayon = math.sqrt(rng.random()) * 0.88
        u, v = math.cos(angle) * rayon, math.sin(angle) * rayon

        direction = math.atan2(v - 0.25, u) + rng.gauss(0, 0.45)
        longueur = rng.uniform(0.07, 0.11)

        # Lumière venant du haut à gauche
        lumiere = -0.40 * u - 0.75 * v + rng.gauss(0, 0.22)

        x, y = bouquet["x"] + u * bouquet["rx"], bouquet["y"] + v * bouquet["ry"]
        tige = [(x, y)]
        feuilles = []
        n_paires = rng.randint(2, 4)

        for i in range(n_paires + 1):
            cote_unique = i == n_paires

            for cote in (0,) if cote_unique else (-1, 1):
                feuilles.append(
                    self._generer_feuille(
                        rng=rng,
                        x=x,
                        y=y,
                        direction=direction + cote * rng.uniform(0.55, 0.85),
                        lumiere=lumiere,
                    )
                )

            if not cote_unique:
                x += math.cos(direction) * longueur / n_paires
                y += math.sin(direction) * longueur / n_paires * self.PROPORTION
                tige.append((x, y))

                # Le bout du rameau retombe légèrement
                direction += 0.10 if math.cos(direction) > 0 else -0.10

        self.feuilles.extend(feuilles)

        return {"tige": tige, "feuilles": feuilles, "lumiere": lumiere}

    def _generer_feuille(
        self,
        rng: random.Random,
        x: float,
        y: float,
        direction: float,
        lumiere: float,
    ) -> dict:
        """Génère une feuille attachée en (x, y), plus ou moins claire."""

        echelle = rng.uniform(0.80, 1.20)
        demi_longueur = self.LONGUEUR_FEUILLE * echelle / 2

        # Le dessous argenté apparaît surtout du côté éclairé
        face_dessous = rng.random() < 0.12 + 0.25 * max(0.0, min(1.0, lumiere))
        clarte = round(100 + 38 * max(-1.0, min(0.7, lumiere)))

        return {
            "objet": FeuilleOlivier(
                couleur=self._eclairer(self.couleur_feuille, clarte),
                couleur_dessous=self._eclairer(self.couleur_feuille_dessous, clarte),
                inclinaison=math.degrees(direction) + 90,
                courbure=rng.uniform(-0.45, 0.45),
                face_dessous=face_dessous,
            ),
            "x": x + math.cos(direction) * demi_longueur * 1.1,
            "y": y + math.sin(direction) * demi_longueur * 1.1 * self.PROPORTION,
            "echelle": echelle,
            "visible": rng.random(),
        }

    def _generer_olives(self, rng: random.Random) -> None:
        """Suspend les olives sous les rameaux des bouquets de devant."""

        self.olives = []

        attaches = [
            (bouquet, point)
            for bouquet in self.bouquets
            if bouquet["devant"]
            for rameau in bouquet["rameaux"]
            if rameau["lumiere"] > -0.35
            for point in rameau["tige"][1:]
            # Pas de fruit perché au-dessus du feuillage
            if point[1] > bouquet["y"] - 0.6 * bouquet["ry"]
        ]
        rng.shuffle(attaches)

        for bouquet, (x, y) in attaches[: self.n_olives]:
            olive = {
                "objet": Olive(maturite=0.0, inclinaison=rng.uniform(-20, 20)),
                "x": x + rng.uniform(-0.008, 0.008),
                "y": y + 0.020,
                "echelle": rng.uniform(0.85, 1.15),
                "visible": rng.random(),
                "decalage_maturite": rng.uniform(-0.14, 0.14),
            }

            bouquet["olives"].append(olive)
            self.olives.append(olive)

    # 1.3 -- Outils ------------------------------------------------------------

    @staticmethod
    def _eclairer(couleur: QColor, clarte: int) -> QColor:
        """Éclaircit (clarte > 100) ou assombrit (clarte < 100) une couleur."""

        if clarte >= 100:
            return couleur.lighter(clarte)

        return couleur.darker(round(10_000 / clarte))

    @staticmethod
    def _position(rect: QRectF, x: float, y: float) -> QPointF:
        """Convertit des coordonnées relatives (x centré, y vers le bas) en pixels."""

        return QPointF(
            rect.center().x() + rect.width() * x, rect.top() + rect.height() * y
        )

    def _echantillonner(
        self, rect: QRectF, brin: list, pas: int = 8
    ) -> list[tuple[QPointF, QPointF]]:
        """
        Lisse un brin (courbe de Catmull-Rom).

        Renvoie, en pixels, chaque point de la ligne centrale et le vecteur qui
        mène de ce point au bord droit du brin.
        """

        points = [brin[0], *brin, brin[-1]]
        ligne = []

        for i in range(1, len(points) - 2):
            p0, p1, p2, p3 = points[i - 1 : i + 3]

            for k in range(pas + (i == len(points) - 3)):
                t = k / pas
                x, y, demi_largeur = (
                    0.5
                    * (
                        2 * b
                        + (c - a) * t
                        + (2 * a - 5 * b + 4 * c - d) * t**2
                        + (3 * b - a - 3 * c + d) * t**3
                    )
                    for a, b, c, d in zip(p0, p1, p2, p3)
                )
                ligne.append((self._position(rect, x, y), demi_largeur * rect.width()))

        resultat = []

        for i, (point, demi_largeur) in enumerate(ligne):
            ecart = ligne[min(i + 1, len(ligne) - 1)][0] - ligne[max(i - 1, 0)][0]
            norme = math.hypot(ecart.x(), ecart.y()) or 1.0
            normale = QPointF(-ecart.y(), ecart.x()) * (demi_largeur / norme)
            resultat.append((point, normale))

        return resultat

    # 1.4 -- Bois --------------------------------------------------------------

    def _dessiner_brin(self, painter: QPainter, rect: QRectF, brin: list) -> None:
        """Dessine un brin de tronc ou une branche, avec son relief et son écorce."""

        ligne = self._echantillonner(rect, brin)

        def fil(position: float) -> list[QPointF]:
            # Ligne parallèle au brin : -1 = bord gauche, 1 = bord droit
            return [point + normale * position for point, normale in ligne]

        bord_gauche, bord_droit = fil(-1.0), fil(1.0)
        contour = QPolygonF(bord_gauche + bord_droit[::-1])

        # -- Volume, éclairé par la gauche --------------------------------------

        cadre = contour.boundingRect()
        degrade = QLinearGradient(cadre.topLeft(), cadre.topRight())
        degrade.setColorAt(0.0, self.couleur_bois_clair)
        degrade.setColorAt(0.5, self.couleur_bois)
        degrade.setColorAt(1.0, self.couleur_bois.darker(125))

        painter.setPen(QPen(self.couleur_bois_sombre, max(0.5, rect.width() * 0.007)))
        painter.setBrush(QBrush(degrade))
        painter.drawPolygon(contour)

        # -- Écorce : fils qui suivent la torsion --------------------------------

        painter.setBrush(Qt.BrushStyle.NoBrush)

        for position, couleur, alpha, epaisseur in (
            (0.62, self.couleur_bois_sombre, 150, 0.018),
            (0.15, self.couleur_bois_sombre, 95, 0.008),
            (-0.30, self.couleur_bois_sombre, 70, 0.006),
            (-0.62, self.couleur_bois_clair.lighter(118), 190, 0.012),
        ):
            teinte = QColor(couleur)
            teinte.setAlpha(alpha)
            painter.setPen(
                QPen(
                    teinte,
                    max(0.4, rect.width() * epaisseur),
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.RoundCap,
                    Qt.PenJoinStyle.RoundJoin,
                )
            )
            painter.drawPolyline(QPolygonF(fil(position)))

    def _dessiner_bois(self, painter: QPainter, rect: QRectF) -> None:
        """Dessine les branches, puis les brins torsadés du tronc."""

        for branche in self.branches:
            self._dessiner_brin(painter, rect, branche)

        for brin in self.brins:
            self._dessiner_brin(painter, rect, brin)

    def _dessiner_ombre_sol(self, painter: QPainter, rect: QRectF) -> None:
        """Dessine l'ombre portée au pied de l'arbre."""

        painter.save()
        painter.translate(self._position(rect, 0.04, 0.99))
        painter.scale(1.0, 0.13)

        rayon = rect.width() * 0.42
        ombre = QRadialGradient(QPointF(0, 0), rayon)
        ombre.setColorAt(0.0, QColor(45, 42, 34, 120))
        ombre.setColorAt(0.5, QColor(45, 42, 34, 65))
        ombre.setColorAt(1.0, QColor(45, 42, 34, 0))

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(ombre))
        painter.drawEllipse(QPointF(0, 0), rayon, rayon)
        painter.restore()

    # 1.5 -- Feuillage ---------------------------------------------------------

    def _dessiner_bouquet(self, painter: QPainter, rect: QRectF, bouquet: dict) -> None:
        """Dessine un bouquet : fond ombré, rameaux, feuilles, puis olives."""

        # -- Masse de feuillage, qui bouche les vides entre les feuilles ---------

        contour = bouquet["contour"]
        n = len(contour)
        points = [
            self._position(
                rect,
                bouquet["x"] + math.cos(2 * math.pi * i / n) * bouquet["rx"] * rayon,
                bouquet["y"] + math.sin(2 * math.pi * i / n) * bouquet["ry"] * rayon,
            )
            for i, rayon in enumerate(contour)
        ]

        masse = QPainterPath()
        masse.moveTo((points[-1] + points[0]) / 2)
        for i, point in enumerate(points):
            masse.quadTo(point, (point + points[(i + 1) % n]) / 2)

        cadre = masse.boundingRect()
        clarte = 94 if bouquet["devant"] else 72
        degrade = QLinearGradient(cadre.topLeft(), cadre.bottomLeft())
        degrade.setColorAt(0.0, self._eclairer(self.couleur_feuille, clarte - 14))
        degrade.setColorAt(1.0, self._eclairer(self.couleur_feuille, clarte - 34))

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(degrade))
        painter.drawPath(masse)

        # -- Touches de feuillage ------------------------------------------------

        for touche in bouquet["touches"]:
            base = self._position(rect, touche["x"], touche["y"])
            axe = QPointF(math.cos(touche["direction"]), math.sin(touche["direction"]))
            axe *= touche["longueur"] * rect.width()
            cote = QPointF(-axe.y(), axe.x()) * 0.17

            feuille = QPainterPath(base - axe / 2)
            feuille.quadTo(base + cote, base + axe / 2)
            feuille.quadTo(base - cote, base - axe / 2)

            nuance = max(-0.9, min(0.9, touche["lumiere"]))
            painter.setBrush(
                QBrush(
                    self._eclairer(self.couleur_feuille, round(clarte + 38 * nuance))
                )
            )
            painter.drawPath(feuille)

        # -- Rameaux et feuilles -------------------------------------------------

        for rameau in bouquet["rameaux"]:
            painter.setPen(
                QPen(self.couleur_bois_sombre, max(0.4, rect.width() * 0.004))
            )
            painter.drawPolyline(
                QPolygonF([self._position(rect, x, y) for x, y in rameau["tige"]])
            )

            for feuille in rameau["feuilles"]:
                if feuille["visible"] <= self.densite_feuillage:
                    self._dessiner_element(
                        painter=painter,
                        rect=rect,
                        element=feuille,
                        largeur=self.LONGUEUR_FEUILLE * 0.30,
                        hauteur=self.LONGUEUR_FEUILLE,
                    )

        # -- Olives --------------------------------------------------------------

        for olive in bouquet["olives"]:
            if olive["visible"] <= self.densite_olives:
                self._dessiner_element(
                    painter=painter,
                    rect=rect,
                    element=olive,
                    largeur=self.LONGUEUR_OLIVE * 0.72,
                    hauteur=self.LONGUEUR_OLIVE,
                )

    def _dessiner_element(
        self,
        painter: QPainter,
        rect: QRectF,
        element: dict,
        largeur: float,
        hauteur: float,
    ) -> None:
        """Dessine une feuille ou une olive (tailles relatives à la largeur)."""

        largeur *= rect.width() * element["echelle"]
        hauteur *= rect.width() * element["echelle"]
        centre = self._position(rect, element["x"], element["y"])

        element["objet"].dessiner(
            painter=painter,
            rect=QRectF(
                centre.x() - largeur / 2, centre.y() - hauteur / 2, largeur, hauteur
            ),
        )

    # 1.6 -- Dessin complet ----------------------------------------------------

    def _dessiner_arbre(self, painter: QPainter, rect: QRectF) -> None:
        """Dessine tout l'arbre, de l'arrière vers l'avant."""

        self._dessiner_ombre_sol(painter, rect)

        for bouquet in self.bouquets:
            if not bouquet["devant"]:
                self._dessiner_bouquet(painter, rect, bouquet)

        self._dessiner_bois(painter, rect)

        for bouquet in self.bouquets:
            if bouquet["devant"]:
                self._dessiner_bouquet(painter, rect, bouquet)

    def dessiner(
        self,
        painter: QPainter,
        rect: QRectF,
    ) -> None:
        """
        Dessine l'olivier complet.

        L'arbre est immobile alors que la scène est redessinée en continu : il
        est donc conservé dans une image, refaite seulement si la taille ou le
        mois change.
        """

        if rect.width() <= 0 or rect.height() <= 0:
            return

        # Marge pour les feuilles et l'ombre qui dépassent du rectangle
        marge = rect.width() * 0.25
        cadre = rect.adjusted(-marge, -marge, marge, marge).toAlignedRect()
        rect_image = rect.translated(-cadre.x(), -cadre.y())
        ratio = painter.device().devicePixelRatioF()

        clef = (rect_image.getRect(), ratio, self.mois)

        if clef != self._clef_image:
            image = QImage(
                math.ceil(cadre.width() * ratio),
                math.ceil(cadre.height() * ratio),
                QImage.Format.Format_ARGB32_Premultiplied,
            )
            image.setDevicePixelRatio(ratio)
            image.fill(Qt.GlobalColor.transparent)

            peintre_image = QPainter(image)
            peintre_image.setRenderHint(QPainter.RenderHint.Antialiasing)
            self._dessiner_arbre(peintre_image, rect_image)
            peintre_image.end()

            self._image, self._clef_image = image, clef

        painter.drawImage(QPointF(cadre.topLeft()), self._image)
