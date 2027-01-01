################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_8_Fetes                                       #
# 4.3.8.2 – Feu d'artifice                                                     #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QLineF, QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter

from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    crayon,
    melanger,
    poser_tache,
    tache_floue,
    translucide,
)

# Deux couleurs par bouquet : celle du bord, puis celle du cœur
COULEURS = (
    ("#FF4F86", "#FFD98A"),
    ("#4F93FF", "#CFE0FF"),
    ("#A46BFF", "#FF86B8"),
    ("#2FD9B4", "#FFEFA0"),
    ("#FF6A45", "#FFD15E"),
    ("#FFC23F", "#FF7FA0"),
)
OR_DU_SAULE = ("#FFB23F", "#FFE3A0")


# 1 -- Une fusée ---------------------------------------------------------------


class Fusee:
    """
    Fusée qui monte de derrière les collines, puis s'ouvre en bouquet.

    La place de chaque étincelle se calcule d'après l'âge de la fusée : rien n'est
    à mémoriser d'une image à l'autre.

    x, y : centre du bouquet, en parts de la largeur et de la hauteur ;
    rayon : en part de la hauteur.
    """

    MONTEE = 0.95  # en secondes
    FREIN = 2.3  # vitesse à laquelle l'air arrête les étincelles

    # Nombre d'étincelles, durée, poids et longueur de la traînée de chaque genre
    GENRES = {
        "pivoine": (84, 2.3, 0.10, 0.34),
        "saule": (52, 3.3, 0.17, 0.85),
        "anneau": (54, 2.2, 0.09, 0.22),
    }

    def __init__(self, rng: random.Random, x: float, y: float, rayon: float) -> None:
        self.x, self.y, self.rayon = x, y, rayon
        self.age = 0.0
        self.depart = x + rng.uniform(-0.025, 0.025)
        self.genre = rng.choices(tuple(self.GENRES), weights=(5, 2, 2))[0]
        nombre, self.duree, self.poids, self.trainee = self.GENRES[self.genre]
        self.couleurs = OR_DU_SAULE if self.genre == "saule" else rng.choice(COULEURS)

        # Direction et vitesse de chaque étincelle, réparties sur une sphère
        self.etincelles = []
        penche, ecrase = rng.uniform(-0.5, 0.5), rng.uniform(0.30, 0.62)
        anneau = round(nombre * 0.72) if self.genre == "anneau" else 0
        for i in range(nombre):
            if i < anneau:
                angle = math.tau * i / anneau
                a, b = math.cos(angle), math.sin(angle) * ecrase
                vx = a * math.cos(penche) - b * math.sin(penche)
                vy = a * math.sin(penche) + b * math.cos(penche)
                couche = 0
            else:
                angle = rng.uniform(0, math.tau)
                vitesse = math.sqrt(1 - rng.uniform(-1, 1) ** 2) * rng.uniform(0.92, 1)
                # Une pivoine a un cœur d'une autre couleur, un anneau aussi
                couche = 1 if anneau or (self.genre == "pivoine" and i % 3 == 0) else 0
                vitesse *= (0.36 if anneau else 0.52) if couche else 1.0
                vx, vy = vitesse * math.cos(angle), vitesse * math.sin(angle)
            self.etincelles.append((vx, vy, couche, rng.uniform(0, math.tau)))

    @property
    def finie(self) -> bool:
        """Vrai quand la dernière étincelle est éteinte."""

        return self.age > self.MONTEE + self.duree

    @property
    def eclat(self) -> float:
        """Lumière que le bouquet jette sur le ciel et sur l'eau, de 0 à 1."""

        t = self.age - self.MONTEE
        if t < 0:
            return 0.0
        return min(1.0, t * 14) * math.exp(-1.9 * t) * (1 - t / self.duree)

    def _place(self, vx: float, vy: float, t: float) -> tuple[float, float]:
        """Écart d'une étincelle au centre, en parts du rayon."""

        elan = 1 - math.exp(-self.FREIN * t)
        return vx * elan, vy * elan + self.poids * t * t

    def dessiner(
        self, painter: QPainter, rect: QRectF, horizon: float, force: float
    ) -> None:
        """Dessine la montée, puis le bouquet."""

        h = rect.height()
        centre = QPointF(rect.left() + self.x * rect.width(), rect.top() + self.y * h)
        fin = max(0.7, h / 280)
        if self.age < self.MONTEE:
            self._dessiner_montee(painter, rect, centre, horizon, fin, force)
            return

        t = self.age - self.MONTEE
        r = self.rayon * h
        painter.setOpacity(0.60 * self.eclat * force)
        lueur = tache_floue(QColor(self.couleurs[0]).rgb(), 0.42)
        poser_tache(painter, lueur, centre, 1.9 * r, 1.7 * r)
        painter.setOpacity(1.0)

        # Les étincelles pâlissent, puis scintillent avant de s'éteindre
        reste = 1 - t / self.duree
        clarte = min(1.0, 1.9 * reste) ** 1.4 * force
        debut, milieu = (max(0.45 * t, t - part * self.trainee) for part in (1.0, 0.4))
        traits, vives, tetes = ([], []), ([], []), ([], [])
        for vx, vy, couche, phase in self.etincelles:
            if reste < 0.55 and math.sin(phase + 21 * t) < -0.15:
                continue
            bout = QPointF(*self._place(vx, vy, t)) * r + centre
            for lignes, passe in ((traits, debut), (vives, milieu)):
                queue = QPointF(*self._place(vx, vy, passe)) * r + centre
                lignes[couche].append(QLineF(queue, bout))
            tetes[couche].append(bout)

        for couche, couleur in enumerate(self.couleurs):
            if not tetes[couche]:
                continue
            # Une traînée pâle, un bout plus vif, puis l'étincelle, d'abord blanche
            for lignes, alpha, epaisseur in ((traits, 95, 1.1), (vives, 150, 1.25)):
                teinte = translucide(couleur, round(alpha * clarte))
                painter.setPen(crayon(teinte, epaisseur * fin))
                painter.drawLines(lignes[couche])
            clair = melanger(couleur, "#FFFFFF", 0.12 + 0.75 * math.exp(-7 * t))
            painter.setPen(crayon(translucide(clair, round(235 * clarte)), 1.7 * fin))
            painter.drawPoints(tetes[couche])

    def _dessiner_montee(
        self,
        painter: QPainter,
        rect: QRectF,
        centre: QPointF,
        horizon: float,
        fin: float,
        force: float,
    ) -> None:
        """Trait de feu qui ralentit en s'approchant du sommet."""

        sol = QPointF(
            rect.left() + self.depart * rect.width(),
            rect.top() + horizon * rect.height(),
        )

        def place(age: float) -> QPointF:
            t = min(1.0, max(0.0, age / self.MONTEE))
            part = 1 - (1 - t) ** 2.2
            return sol + (centre - sol) * part

        for retard, alpha, epaisseur in (
            (0.26, 60, 1.3),
            (0.15, 110, 1.3),
            (0.06, 220, 1.6),
        ):
            couleur = translucide("#FFE2A0", round(alpha * force))
            painter.setPen(crayon(couleur, epaisseur * fin))
            painter.drawLine(place(self.age - retard), place(self.age))


# 2 -- Feu d'artifice ----------------------------------------------------------


class FeuDArtifice:
    """
    Feu d'artifice tiré au loin, de derrière l'horizon.

    Les fusées partent une à une, à intervalles irréguliers, pour rester un décor.
    """

    INTERVALLE = (0.40, 1.35)  # entre deux fusées, en secondes
    HAUTEURS = (0.095, 0.150)  # du centre des bouquets, en parts de la hauteur
    RAYONS = (0.105, 0.155)

    def __init__(self) -> None:
        self._rng = random.Random()
        self._fusees = []
        self._attente = 0.3
        self._temps = 0.0

    def avancer(self, delta_s: float, cache: tuple[float, float] = (0, 0)) -> None:
        """
        Fait avancer les fusées, et en lance de nouvelles.

        cache : abscisses, en parts de la largeur, entre lesquelles un bouquet serait
        caché.
        """

        self._temps += delta_s
        for fusee in self._fusees:
            fusee.age += delta_s
        self._fusees = [fusee for fusee in self._fusees if not fusee.finie]

        self._attente -= delta_s
        if self._attente > 0:
            return
        self._attente = self._rng.uniform(*self.INTERVALLE)

        # À l'écart de ce qui le cacherait et des bouquets encore ouverts
        for _ in range(12):
            x = self._rng.uniform(0.06, 0.94)
            if cache[0] < x < cache[1]:
                continue
            if all(abs(x - fusee.x) > 0.13 for fusee in self._fusees):
                self._fusees.append(
                    Fusee(
                        self._rng,
                        x,
                        self._rng.uniform(*self.HAUTEURS),
                        self._rng.uniform(*self.RAYONS),
                    )
                )
                return

    def dessiner(
        self, painter: QPainter, rect: QRectF, horizon: float, force: float = 1.0
    ) -> None:
        """
        Dessine les fusées dans le ciel.

        horizon : en part de la hauteur ; force : 1 en pleine nuit.
        """

        painter.save()
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        # La lumière s'ajoute à celle du ciel
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Plus)
        for fusee in self._fusees:
            fusee.dessiner(painter, rect, horizon, force)
        painter.restore()

    def dessiner_reflets(
        self, painter: QPainter, rect: QRectF, horizon: float, force: float = 1.0
    ) -> None:
        """Dessine les lueurs que les bouquets laissent sur l'eau."""

        l, h = rect.width(), rect.height()
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Plus)
        for fusee in self._fusees:
            eclat = fusee.eclat * force
            if eclat < 0.02:
                continue
            tache = tache_floue(QColor(fusee.couleurs[0]).rgb(), 0.5)
            r = fusee.rayon * h
            # Des barres de lumière, de plus en plus espacées vers nous
            for i in range(9):
                t = (i + 0.5) / 9
                onde = math.sin(self._temps * 1.3 + 2.1 * i + 9 * fusee.x)
                painter.setOpacity(min(1.0, 1.5 * eclat) * (1 - t) ** 0.9)
                centre = QPointF(
                    rect.left() + fusee.x * l + 0.16 * r * onde,
                    rect.top() + (horizon + 0.012 + 0.27 * t**1.35) * h,
                )
                poser_tache(
                    painter,
                    tache,
                    centre,
                    r * (0.80 + 0.28 * math.sin(3.3 * i + self._temps)),
                    r * (0.13 + 0.13 * t),
                )
        painter.restore()
