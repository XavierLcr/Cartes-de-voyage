################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_1                   #
# Onglet 4.6.1.4 – Sable : plage, bouteille, versement et décor de la plage    #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
)

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_1.onglet_4_6_1_5_bouteille import (
    BouteilleVerre,
    dessiner_bouchon,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    crayon,
    melanger,
    ruban,
    translucide,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_01_etoile_de_mer import (
    _dessiner_etoile_mer,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_02_coquillage import (
    _dessiner_coquillage,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_09_ancre_marine import _dessiner_ancre
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_12_seau_de_plage import _dessiner_seau

# Étapes du versement, en fraction de l'animation : le seau arrive, bascule,
# verse, se redresse puis repart. CHUTE est le temps que met un grain à tomber.
SEAU_EN_PLACE = 0.12
VERSE_DEBUT = 0.22
VERSE_FIN = 0.80
SEAU_REPART = 0.86
CHUTE = 0.045

# Abscisse où la plage commence à descendre, juste après la bouteille
PENTE_DEBUT = 0.27


# 1 -- Fonctions libres --------------------------------------------------------


def _avancee(debut: float, fin: float, x: float) -> float:
    """Passe de 0 à 1 quand x va de debut à fin."""

    return max(0.0, min(1.0, (x - debut) / (fin - debut)))


def _lisser(t: float) -> float:
    """Adoucit le départ et l'arrivée d'une progression entre 0 et 1."""

    return t * t * (3 - 2 * t)


def part_versee(progression: float) -> float:
    """Part du sable déjà tombée dans la bouteille (0-1)."""

    t = _avancee(VERSE_DEBUT + CHUTE, VERSE_FIN + CHUTE, progression)
    return 0.6 * t + 0.4 * _lisser(t)


# 2 -- Classe du sable ---------------------------------------------------------


class SableEtDecorMarin:
    """
    Tout le sable de la scène, et ce qui est posé dessus.

    La plage descend sous l'eau jusqu'au fond marin : ``y_plage`` donne sa
    surface en tout point, de la dune de gauche au bord droit de la carte.
    """

    def __init__(
        self,
        plage_hauteur_debut_ratio: float = 0.6,
        plage_x_fin_ratio: float = 0.70,
        nb_decor_plage: int | None = None,
    ) -> None:

        # Hauteur de la dune à gauche (0 = haut de la carte, 1 = bas), et
        # abscisse où la pente rejoint le fond marin
        self.plage_hauteur_debut_ratio = max(0.05, min(0.95, plage_hauteur_debut_ratio))
        self._x_fin = plage_x_fin_ratio

        rng = random.Random()
        self._phases = [rng.uniform(0.0, math.tau) for _ in range(4)]

        self._texture = None
        self._cle_texture = None

        # Volume de la bouteille sous chaque hauteur, pour bien la remplir
        self._jauge = None
        self._cle_jauge = None

        # Le bernard-l'ermite se déplace : il est dessiné à part
        self.logis_bernard, *self._decor = self._generer_decor(
            rng.randint(7, 9) if nb_decor_plage is None else nb_decor_plage
        )

    # 2.1 -- Relief de la plage ------------------------------------------------

    def sur_pente(self, part: float) -> float:
        """
        Abscisse d'un point de la pente, de son sommet (0) au fond marin (1).

        Ce qui suit la rive passe par ici, pour rester en place quand on change
        la largeur de la plage.
        """

        return PENTE_DEBUT + (self._x_fin - PENTE_DEBUT) * part

    def y_plage(self, rect: QRectF, x: float) -> float:
        """Ordonnée de la surface du sable à l'abscisse x."""

        t = max(0.0, min(1.0, (x - rect.left()) / max(1.0, rect.width())))

        # Dune, puis replat où est plantée la bouteille
        replat = self.plage_hauteur_debut_ratio + 0.030
        y = replat - 0.055 * (1 - _lisser(min(1.0, t / 0.13)))

        # Pente douce au départ, forte sous la rive, puis de plus en plus faible
        u = max(0.0, min(1.0, (t - PENTE_DEBUT) / (self._x_fin - PENTE_DEBUT)))
        u **= 1.35
        y += (0.958 - replat) * (1 - (1 - u) ** 2)

        # Relief naturel, plus calme autour de la bouteille
        a, b, c, d = self._phases
        relief = 0.0035 + 0.0065 * _lisser(_avancee(0.30, 0.50, t))
        y += relief * (math.sin(17 * t + a) + 0.55 * math.sin(39 * t + b))

        return rect.top() + rect.height() * y

    def _chemin_plage(self, rect: QRectF) -> QPainterPath:
        """Contour du sable. Il dépasse sous la carte, qui le découpe."""

        n = 72
        chemin = QPainterPath(QPointF(rect.left() - 2, rect.bottom() + 4))
        chemin.lineTo(rect.left() - 2, self.y_plage(rect, rect.left()))
        for i in range(n + 1):
            x = rect.left() + rect.width() * i / n
            chemin.lineTo(x, self.y_plage(rect, x))
        chemin.lineTo(rect.right() + 2, self.y_plage(rect, rect.right()))
        chemin.lineTo(rect.right() + 2, rect.bottom() + 4)
        chemin.closeSubpath()

        return chemin

    # 2.2 -- Grains ------------------------------------------------------------

    def _grains(self, palette: dict, ratio: float) -> QPixmap:
        """Carreau de grains de sable sur fond transparent, à répéter."""

        fonce, clair = palette["sable_debut"], palette["sable_fin"]
        eclat = 1.0 - 0.65 * palette["nuit"]
        cle = (fonce.rgba(), clair.rgba(), eclat, ratio)
        if self._cle_texture == cle:
            return self._texture

        cote = 160
        image = QPixmap(math.ceil(cote * ratio), math.ceil(cote * ratio))
        image.setDevicePixelRatio(ratio)
        image.fill(Qt.GlobalColor.transparent)

        rng = random.Random(12)
        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        for couleur, n, taille in (
            (translucide(melanger(fonce, "#5A3A1E", 0.35), 120), 900, 1.0),
            (translucide(fonce, 190), 1100, 1.3),
            (translucide(melanger(clair, "#FFFFFF", 0.35 * eclat), 200), 1100, 1.2),
            (translucide(melanger(clair, "#FFFFFF", 0.75 * eclat), 215), 260, 1.0),
            (translucide(melanger(fonce, "#3A2414", 0.60), 170), 130, 1.1),
        ):
            pinceau = QPen(couleur, taille)
            pinceau.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(pinceau)
            painter.drawPoints(
                QPolygonF(
                    [
                        QPointF(rng.uniform(1, cote - 1), rng.uniform(1, cote - 1))
                        for _ in range(n)
                    ]
                )
            )
        painter.end()

        self._cle_texture, self._texture = cle, image
        return image

    # 2.3 -- Plage -------------------------------------------------------------

    def dessiner_plage(
        self,
        painter: QPainter,
        rect: QRectF,
        palette: dict,
        niveau_mer: float,
        x_bouchon: float,
    ) -> None:
        """Dessine la dune, la plage, ce qui y est posé et le fond marin."""

        ratio = painter.device().devicePixelRatioF()
        fonce, clair = palette["sable_debut"], palette["sable_fin"]
        chemin = self._chemin_plage(rect)
        haut = self.y_plage(rect, rect.left())
        echelle = rect.height() / 220

        self._dessiner_oyats(painter, rect, palette)

        painter.save()
        painter.setClipPath(chemin, Qt.ClipOperation.IntersectClip)

        volume = QLinearGradient(0, haut, 0, rect.bottom())
        volume.setColorAt(0.0, melanger(clair, "#FFFFFF", 0.22))
        volume.setColorAt(0.35, clair)
        volume.setColorAt(1.0, fonce)
        painter.fillPath(chemin, volume)
        painter.drawTiledPixmap(rect, self._grains(palette, ratio))

        # Rides laissées par le vent : un creux sombre, une crête claire
        painter.setBrush(Qt.BrushStyle.NoBrush)
        largeur_rides = rect.width() * self.sur_pente(0.69)
        for k, ecart in enumerate((9, 20, 33, 48, 65)):
            creux = QPainterPath()
            for i in range(41):
                x = rect.left() + largeur_rides * i / 40
                y = self.y_plage(rect, x) + echelle * (
                    ecart
                    + 1.9 * math.sin(0.085 * (x - rect.left()) / echelle + 1.9 * k)
                    + 0.9 * math.sin(0.19 * (x - rect.left()) / echelle + 0.7 * k)
                )
                creux.lineTo(x, y) if i else creux.moveTo(x, y)
            painter.setPen(
                crayon(translucide(melanger(fonce, "#5A3A1E", 0.3), 70), 1.5)
            )
            painter.drawPath(creux)
            painter.setPen(crayon(QColor(255, 255, 255, 60), 1.0))
            painter.drawPath(creux.translated(0, 1.4 * echelle))

        # Arête de la plage, éclairée par le ciel
        painter.setPen(crayon(QColor(255, 255, 255, 120), 2.6 * echelle))
        painter.drawPath(chemin)

        # Sable mouillé puis noyé : l'eau fonce et bleuit dans la pente
        noye = QLinearGradient(
            QPointF(
                rect.left() + rect.width() * self.sur_pente(0.16),
                niveau_mer - 3 * echelle,
            ),
            QPointF(rect.left() + rect.width() * self.sur_pente(0.69), rect.bottom()),
        )
        eau = palette["mer_bas"]
        noye.setColorAt(0.0, translucide(eau, 0))
        noye.setColorAt(0.16, translucide(melanger(fonce, "#4A2F1C", 0.50), 78))
        noye.setColorAt(0.45, translucide(melanger(eau, "#4A3A3C", 0.45), 105))
        noye.setColorAt(1.0, translucide(eau, 150))
        painter.fillPath(chemin, noye)
        painter.restore()

        self._dessiner_decor(painter, rect, palette, x_bouchon, ratio)

    def _dessiner_oyats(self, painter: QPainter, rect: QRectF, palette: dict) -> None:
        """Dessine la touffe d'herbes de la dune, à gauche."""

        cote = rect.height()
        vert = melanger("#7F9A4E", palette["mer_bas"], 0.55 * palette["nuit"])
        rng = random.Random(4)

        painter.setPen(Qt.PenStyle.NoPen)
        for i in range(11):
            x = rect.left() + cote * (0.004 + 0.0075 * i)
            y = self.y_plage(rect, x) + 3
            haut = cote * rng.uniform(0.075, 0.150)
            vent = cote * (0.012 + 0.0065 * i) * rng.uniform(0.6, 1.3)
            large = cote * 0.0075
            brin = QPainterPath(QPointF(x - large, y))
            brin.quadTo(x - large * 0.5, y - haut * 0.65, x + vent, y - haut)
            brin.quadTo(x + large * 0.9, y - haut * 0.55, x + large, y)
            brin.closeSubpath()
            painter.setBrush(melanger(vert, "#E8E29A", rng.uniform(0.0, 0.45)))
            painter.drawPath(brin)

    def dessiner_ecume(
        self,
        painter: QPainter,
        rect: QRectF,
        palette: dict,
        niveau: float,
        temps: float,
    ) -> None:
        """Dessine l'écume qui monte et redescend au bord de l'eau."""

        # Point où l'eau rencontre le sable
        x = rect.left() + rect.width() * PENTE_DEBUT
        while x < rect.right() and self.y_plage(rect, x) < niveau:
            x += 1.0

        echelle = rect.height() / 220
        flux = 0.5 + 0.5 * math.sin(temps * 1.25)
        painter.setPen(Qt.PenStyle.NoPen)

        # Une nappe fine qui s'étale, puis un ourlet plus épais au bord de l'eau
        for avance, epaisseur, alpha in (
            (4 + 9 * flux, 1.3, 130),
            (2 + 3 * flux, 2.6, 215),
        ):
            debut, fin = x - avance * echelle, x + 4 * echelle
            points = []
            for i in range(7):
                xi = debut + (fin - debut) * i / 6
                points.append((xi, self.y_plage(rect, xi) - 0.2))
            painter.setBrush(translucide(palette["ecume"], alpha))
            painter.drawPath(
                ruban(
                    points,
                    [
                        echelle * epaisseur * math.sin(math.pi * (0.06 + 0.86 * i / 6))
                        for i in range(7)
                    ],
                )
            )

    # 2.4 -- Coquillages, étoiles et ancre -------------------------------------

    def _generer_decor(self, n: int) -> list[dict]:
        """
        Sème n coquillages et étoiles de mer, sans qu'ils se touchent, et une
        ancre au fond de l'eau.

        Le premier est un coquillage du sable sec, habité par le
        bernard-l'ermite. Une allée reste libre devant lui, sans quoi il serait
        presque toujours coincé.
        """

        rng = random.Random()
        carte = QRectF(0, 0, 353, 218)
        cote = carte.height()

        def element(genre: str, taille: float, couleurs: list, **options) -> dict:
            return {
                "genre": genre,
                "taille": taille * rng.uniform(0.88, 1.12),
                "couleur": rng.choice(couleurs),
                "angle": rng.uniform(-38, 38),
                "graine": rng.randint(0, 99999),
            } | options

        etoiles = ["#EE7B4E", "#D9536A", "#F2A23C", "#B565A7"]
        nacres = ["#F2A98C", "#F4C7B0", "#C79AC0", "#EBC07F", "#E98F86"]
        cones = ["#E8C08E", "#D99C7C", "#CDB59A"]
        modeles = [
            ("etoile", 0.110, etoiles),
            ("saint-jacques", 0.088, nacres),
            ("vis", 0.092, cones),
            ("saint-jacques", 0.076, nacres),
        ]

        ancre = element("ancre", 0.175, ["#5C6878", "#6A5F62"], x=self.sur_pente(0.54))
        ancre["angle"] = rng.choice([-1, 1]) * rng.uniform(14, 26)
        ancre["profondeur"] = 0.30

        logis = element("vis", 0.108, cones)
        allee = self._tracer_allee(carte, logis["taille"], rng)
        logis |= allee[0]
        semes = [ancre]

        for i in range(n - 1):
            nouveau = element(*modeles[i % len(modeles)])
            for _ in range(200):
                x = rng.uniform(0.035, self.sur_pente(0.84))
                profondeur = rng.uniform(0.10, 0.90)
                centre = self.point_plage(carte, x, profondeur)
                rayon = nouveau["taille"] * cote / 2
                if self.place_libre(carte, centre, rayon, decor=semes + allee):
                    semes.append(nouveau | {"x": x, "profondeur": profondeur})
                    break

        return [logis, *semes]

    def _tracer_allee(
        self, rect: QRectF, taille: float, rng: random.Random
    ) -> list[dict]:
        """
        Choisit une bande de sable sec à garder libre, en ligne droite.

        Renvoie les places qui la jalonnent, d'un bout à l'autre.
        """

        cote = min(rect.width(), rect.height())
        rive = self.sur_pente(0.33)
        while True:
            debut, fin = (
                self.point_plage(rect, rng.uniform(0.09, rive), rng.uniform(0.1, 0.9))
                for _ in range(2)
            )
            trajet = fin - debut
            longueur = math.hypot(trajet.x(), trajet.y()) / (taille * cote)
            if not 3.0 < longueur < 5.5 or abs(trajet.y()) > 0.7 * abs(trajet.x()):
                continue
            points = [debut + trajet * (i / 10) for i in range(11)]
            if all(
                self.place_libre(rect, point, taille * cote / 2, decor=[])
                for point in points
            ):
                break

        allee = []
        for point in points:
            surface = self.y_plage(rect, point.x())
            allee.append(
                {
                    "x": (point.x() - rect.left()) / rect.width(),
                    "profondeur": (point.y() - surface) / (rect.bottom() - surface),
                    "taille": taille,
                }
            )
        return allee

    def place_libre(
        self,
        rect: QRectF,
        centre: QPointF,
        rayon: float,
        marge: float = 5,
        decor: list[dict] | None = None,
    ) -> bool:
        """
        Indique si un objet de ce rayon tient sur le sable sans rien toucher.

        marge : espace à laisser entre deux objets, pour une carte haute de 218.
        decor : objets déjà posés, par défaut tous ceux de la plage.
        """

        if centre.y() - self.y_plage(rect, centre.x()) < rayon * 0.7:
            return False  # trop près du bord
        if rect.bottom() - centre.y() < rayon * 1.05:
            return False

        # Place prise au pied de la bouteille par son bouchon
        bouchon = {"x": 0.28, "profondeur": 0.0, "taille": 0.085}
        cote = min(rect.width(), rect.height())
        for objet in (bouchon, *(self._decor if decor is None else decor)):
            ecart = centre - self.point_plage(rect, objet["x"], objet["profondeur"])
            distance = rayon + cote * (objet["taille"] / 2 + marge / 218)
            if math.hypot(ecart.x(), ecart.y()) < distance:
                return False

        return True

    def point_plage(self, rect: QRectF, x: float, profondeur: float) -> QPointF:
        """Point de la plage, entre sa surface (0) et le bas de la carte (1)."""

        px = rect.left() + rect.width() * x
        surface = self.y_plage(rect, px)
        return QPointF(px, surface + (rect.bottom() - surface) * profondeur)

    def _dessiner_decor(
        self,
        painter: QPainter,
        rect: QRectF,
        palette: dict,
        x_bouchon: float,
        ratio: float,
    ) -> None:
        """Dessine ce qui est posé sur le sable, assombri la nuit et sous l'eau."""

        cote = min(rect.width(), rect.height())

        for element in self._decor:
            centre = self.point_plage(rect, element["x"], element["profondeur"])
            taille = cote * element["taille"]
            voile = self.voile(element["x"], palette)

            # Chaque objet est peint à part, pour ne voiler que lui
            demi = taille * 0.80
            image = QPixmap(math.ceil(2 * demi * ratio), math.ceil(2 * demi * ratio))
            image.setDevicePixelRatio(ratio)
            image.fill(Qt.GlobalColor.transparent)
            pinceau = QPainter(image)
            milieu = QPointF(demi, demi)

            if element["genre"] == "etoile":
                _dessiner_etoile_mer(
                    pinceau,
                    milieu,
                    taille,
                    element["couleur"],
                    element["angle"],
                    element["graine"],
                )
            elif element["genre"] == "ancre":
                _dessiner_ancre(
                    pinceau, milieu, taille, element["angle"], element["couleur"]
                )
            else:
                _dessiner_coquillage(
                    pinceau,
                    milieu,
                    taille,
                    element["couleur"],
                    element["angle"],
                    forme=element["genre"],
                )
            self.voiler(pinceau, 2 * demi, palette, voile)
            painter.drawPixmap(centre - milieu, image)

        # Bouchon de la bouteille
        taille = cote * 0.062
        image = QPixmap(math.ceil(2 * taille * ratio), math.ceil(2 * taille * ratio))
        image.setDevicePixelRatio(ratio)
        image.fill(Qt.GlobalColor.transparent)
        pinceau = QPainter(image)
        pinceau.setRenderHint(QPainter.RenderHint.Antialiasing)
        dessiner_bouchon(pinceau, QPointF(taille, taille), taille, angle=14)
        self.voiler(pinceau, 2 * taille, palette, 0.42 * palette["nuit"])
        y = self.y_plage(rect, x_bouchon) + taille * 0.10
        painter.drawPixmap(QPointF(x_bouchon - taille, y - taille), image)

    def voile(self, x: float, palette: dict) -> float:
        """Force du voile (0-1) sur un objet posé en x : la nuit et sous l'eau."""

        sous_eau = _avancee(self.sur_pente(0.18), self.sur_pente(0.61), x)
        return 0.42 * palette["nuit"] + 0.26 * _lisser(sous_eau)

    @staticmethod
    def voiler(painter: QPainter, cote: float, palette: dict, force: float) -> None:
        """Teinte ce qui vient d'être peint avec la couleur de l'eau, et termine."""

        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceAtop)
        painter.fillRect(
            QRectF(0, 0, cote, cote),
            translucide(palette["mer_bas"], round(255 * force)),
        )
        painter.end()

    # 2.5 -- Sable de la bouteille ---------------------------------------------

    def _mesurer_bouteille(self, bouteille: BouteilleVerre, y_bas: float) -> list:
        """
        Mesure la place disponible sous chaque hauteur de la bouteille.

        Renvoie des couples (ordonnée, part du volume), du sable de la plage
        jusqu'aux épaules. La moitié des pays remplit ainsi la moitié de la
        bouteille, malgré ses épaules rondes et son inclinaison.
        """

        cle = (bouteille.rect, bouteille.angle_inclinaison, y_bas)
        if self._cle_jauge == cle:
            return self._jauge

        points = list(bouteille.interieur.toFillPolygon())
        cotes = list(zip(points, points[1:]))
        y_plein = bouteille.hauteur_epaules()
        n = 60
        jauge, total = [], 0.0

        for i in range(n + 1):
            y = y_bas + (y_plein - y_bas) * i / n
            xs = [
                a.x() + (b.x() - a.x()) * (y - a.y()) / (b.y() - a.y())
                for a, b in cotes
                if (a.y() <= y) != (b.y() <= y)
            ]
            total += (max(xs) - min(xs)) if xs and i else 0.0
            jauge.append((y, total))

        self._cle_jauge = cle
        self._jauge = [(y, volume / (total or 1.0)) for y, volume in jauge]
        return self._jauge

    def niveau_sable(
        self, bouteille: BouteilleVerre, y_bas: float, part: float
    ) -> float:
        """Ordonnée moyenne du sable quand la bouteille est remplie à ``part``."""

        jauge = self._mesurer_bouteille(bouteille, y_bas)
        for (y0, v0), (y1, v1) in zip(jauge, jauge[1:]):
            if part <= v1:
                return y0 + (y1 - y0) * (part - v0) / ((v1 - v0) or 1.0)
        return jauge[-1][0]

    def dessiner_sable_bouteille(
        self,
        painter: QPainter,
        bouteille: BouteilleVerre,
        palette: dict,
        y_bas: float,
        part: float,
        debit: float,
    ) -> float:
        """
        Remplit la bouteille, et renvoie l'ordonnée du sommet du tas.

        Le sable reste à l'horizontale, avec un petit tas à l'aplomb du
        goulot : bien marqué pendant qu'on verse (debit = 1), tassé ensuite.
        """

        if part <= 0:
            return y_bas

        niveau = self.niveau_sable(bouteille, y_bas, part)
        largeur = bouteille.rect.width()
        x_tas = bouteille.goulot.x()

        # Le tas s'élève et le reste baisse d'autant : le volume ne change pas
        tas = largeur * (0.045 + 0.095 * debit) * min(1.0, part * 8)
        niveau += tas * 0.42

        def surface(x: float) -> float:
            ecart = abs(x - x_tas) / (largeur * 0.30)
            return niveau - tas * math.exp(-(ecart**1.35))

        forme = bouteille.interieur.boundingRect()
        sable = QPainterPath(QPointF(forme.left(), forme.bottom() + 1))
        for i in range(33):
            x = forme.left() + forme.width() * i / 32
            sable.lineTo(x, surface(x))
        sable.lineTo(forme.right(), forme.bottom() + 1)
        sable.closeSubpath()
        sable = sable.intersected(bouteille.interieur)

        fonce, clair = palette["sable_debut"], palette["sable_fin"]
        volume = QLinearGradient(forme.left(), 0, forme.right(), 0)
        volume.setColorAt(0.0, melanger(fonce, "#5A3A1E", 0.12))
        volume.setColorAt(0.35, melanger(clair, "#FFFFFF", 0.12))
        volume.setColorAt(1.0, melanger(fonce, "#5A3A1E", 0.18))

        painter.save()
        painter.setClipPath(sable, Qt.ClipOperation.IntersectClip)
        painter.fillPath(sable, volume)
        painter.drawTiledPixmap(
            forme, self._grains(palette, painter.device().devicePixelRatioF())
        )
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(crayon(QColor(255, 255, 255, 130), 1.8))
        crete = QPainterPath()
        for i in range(33):
            x = forme.left() + forme.width() * i / 32
            crete.lineTo(x, surface(x)) if i else crete.moveTo(x, surface(x))
        painter.drawPath(crete)
        painter.restore()

        return surface(x_tas)

    # 2.6 -- Versement ---------------------------------------------------------

    @staticmethod
    def debit(progression: float) -> float:
        """Force du filet de sable (0-1), pour gonfler puis tasser le tas."""

        return _lisser(
            _avancee(VERSE_DEBUT + CHUTE, VERSE_DEBUT + 0.18, progression)
        ) * (1 - _lisser(_avancee(VERSE_FIN, 1.0, progression)))

    def dessiner_filet(
        self,
        painter: QPainter,
        palette: dict,
        x: float,
        y_haut: float,
        y_bas: float,
        largeur: float,
        progression: float,
    ) -> None:
        """
        Dessine le filet de sable, qui tombe droit du seau au sommet du tas.

        Il accélère en tombant, donc il s'affine et ses grains s'espacent.
        """

        tete = _avancee(VERSE_DEBUT, VERSE_DEBUT + CHUTE, progression)
        queue = _avancee(VERSE_FIN, VERSE_FIN + CHUTE, progression)
        if tete <= 0 or queue >= 1:
            return

        hauteur = y_bas - y_haut
        y0, y1 = y_haut + hauteur * queue**2, y_haut + hauteur * tete**2
        if queue <= 0:
            y0 -= largeur * 0.9  # il déborde de l'ouverture du seau
        fonce, clair = palette["sable_debut"], palette["sable_fin"]

        bord = 0.62 - 0.40 * queue
        filet = QPainterPath(QPointF(x - largeur * bord, y0))
        filet.quadTo(x - largeur * 0.30, y0 + (y1 - y0) * 0.30, x - largeur * 0.26, y1)
        filet.lineTo(x + largeur * 0.26, y1)
        filet.quadTo(x + largeur * 0.30, y0 + (y1 - y0) * 0.30, x + largeur * bord, y0)
        filet.closeSubpath()
        volume = QLinearGradient(x - largeur / 2, 0, x + largeur / 2, 0)
        volume.setColorAt(0.0, fonce)
        volume.setColorAt(0.4, melanger(clair, "#FFFFFF", 0.25))
        volume.setColorAt(1.0, fonce)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(volume)
        painter.drawPath(filet)

        # Grains détachés du filet, chacun sur sa verticale
        rng = random.Random(8)
        teintes = (
            melanger(fonce, "#5A3A1E", 0.25),
            clair,
            melanger(clair, "#FFFFFF", 0.55),
        )
        for i in range(54):
            chute = (progression / CHUTE + rng.random()) % 1.0
            ecart = rng.gauss(0.0, 0.42) * largeur
            y = y_haut + hauteur * chute**2
            rayon = largeur * rng.uniform(0.10, 0.19)
            if y0 <= y <= y1:
                painter.setBrush(teintes[i % 3])
                painter.drawEllipse(QPointF(x + ecart, y), rayon, rayon)

        # Quelques grains rebondissent sur le tas
        if tete >= 1:
            for i in range(9):
                saut = (progression / 0.10 + rng.random()) % 1.0
                cote = rng.uniform(-1, 1) * largeur * 3.2
                y = y_bas - 4 * saut * (1 - saut) * largeur * rng.uniform(0.7, 1.7)
                painter.setBrush(teintes[i % 3])
                painter.drawEllipse(
                    QPointF(x + cote * saut, y + abs(cote) * saut * 0.22),
                    largeur * 0.13,
                    largeur * 0.13,
                )

    def dessiner_seau(
        self,
        painter: QPainter,
        palette: dict,
        bec: QPointF,
        cote: float,
        progression: float,
    ) -> None:
        """Dessine le seau : il descend, bascule, verse, puis remonte."""

        if not 0 < progression < 1:
            return

        arrivee = _lisser(_avancee(0.0, SEAU_EN_PLACE, progression))
        depart = _avancee(SEAU_REPART, 1.0, progression) ** 2
        bascule = _lisser(_avancee(0.10, VERSE_DEBUT + 0.02, progression)) - _lisser(
            _avancee(VERSE_FIN, SEAU_REPART + 0.04, progression)
        )
        # Il tremble un peu pendant qu'il verse
        secousse = 2.2 * math.sin(progression * 95) * bascule

        absent = (1 - arrivee) + depart
        _dessiner_seau(
            painter,
            bec
            + QPointF(-cote * (0.004 + 0.095 * (1 - bascule)), -cote * 0.42 * absent),
            cote * 0.138,
            rotation=106 * bascule + secousse,
            couleur=melanger("#E2483D", palette["mer_bas"], 0.35 * palette["nuit"]),
            couleur_sable=palette["sable_fin"],
        )
