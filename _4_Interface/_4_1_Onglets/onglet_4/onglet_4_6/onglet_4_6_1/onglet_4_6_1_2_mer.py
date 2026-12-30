################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_1                   #
# Onglet 4.6.1.2 – Mer animée : animaux, bulles, fond marin et bouées          #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


## 0.1 -- Imports --------------------------------------------------------------


from __future__ import annotations

import math
import random
from collections.abc import Callable

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPixmap

from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    crayon,
    melanger,
    preparer,
    translucide,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_03_poissons import _dessiner_poisson
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_04_raie import _dessiner_raie
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_05_tortue_de_mer import (
    _dessiner_tortue,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_06_poisson_globe import (
    _dessiner_poisson_globe,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_07_requin import _dessiner_requin
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_08_bouee import _dessiner_bouee
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_10_poulpe import (
    _dessiner_encre,
    _dessiner_poulpe,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_13_fond_marin import (
    _dessiner_algue,
    _dessiner_corail,
    _dessiner_rocher,
)


## 0.2 -- Variables globales ---------------------------------------------------


### Grands animaux : jamais deux fois le même ----------------------------------


# Taille en hauteur de mer, profondeur (0 = surface, 1 = fond), vitesse
# relative et couleurs possibles
GRANDS_ANIMAUX = {
    "tortue": {
        "dessin": _dessiner_tortue,
        "taille": 0.56,
        "profondeur": (0.24, 0.34),
        "vitesse": 0.75,
        "couleurs": ["#6E9455", "#5F9A78", "#8C9450"],
    },
    "raie": {
        "dessin": _dessiner_raie,
        "taille": 0.66,
        "profondeur": (0.54, 0.64),
        "vitesse": 0.90,
        "couleurs": ["#3F6F9F", "#4C6488", "#467F92"],
    },
    "requin": {
        "dessin": _dessiner_requin,
        "taille": 0.86,
        "profondeur": (0.36, 0.46),
        "vitesse": 1.25,
        "couleurs": ["#6C8AA6", "#7788A0", "#5E8299"],
    },
    "poulpe": {
        "dessin": _dessiner_poulpe,
        "taille": 0.52,
        "profondeur": (0.64, 0.72),
        "vitesse": 0.50,
        "couleurs": ["#D06A78", "#B06AA8", "#D9824F", "#7E8FC8"],
    },
    "poisson-globe": {
        "dessin": _dessiner_poisson_globe,
        "taille": 0.36,
        "profondeur": (0.24, 0.70),
        "vitesse": 0.55,
        "couleurs": ["#E3B14B", "#DDA25A", "#CDB45A"],
    },
}


### Petits poissons ------------------------------------------------------------


POISSONS_TROPICAUX = ["clown", "chirurgien", "papillon", "gramma"]


### Animation ------------------------------------------------------------------


# Nombre d'images par battement de nageoires
N_IMAGES = 24


# 1 -- Génération --------------------------------------------------------------


def _generer_animaux(n: int) -> list[dict]:
    """
    Compose une mer de n animaux : environ un tiers de grands animaux, tous
    différents, puis un petit banc de sardines et des poissons tropicaux.
    """

    rng = random.Random()
    # Il manque toujours un grand animal, pour que la mer change à chaque fois
    n_grands = min(len(GRANDS_ANIMAUX) - 1, max(1, round(n * 0.34)))
    n_banc = min(5, max(0, (n - n_grands) // 2))
    animaux = []

    def ajouter(dessin, taille, profondeur, vitesse, plan, **options) -> None:
        sens = options.pop("sens", rng.choice([-1, 1]))
        pause = options.pop("pause", rng.uniform(0.3, 3.0))
        animaux.append(
            {
                "dessin": dessin,
                "taille": taille,
                "x": options.pop("x", rng.uniform(0.40, 1.10)),
                "profondeur": profondeur,
                "vitesse": vitesse,
                "plan": plan,  # 0 = au loin, dans le bleu ; 1 = tout près
                "sens": sens,  # 1 vers la droite, -1 vers la gauche
                "x_min": 0.20,  # caché derrière le sable
                "x_max": 1.15,  # sorti du cadre
                "pause": pause,  # temps passé hors de vue avant de revenir
                "attente": 0.0,
                "phase": rng.uniform(0.0, math.tau),
                "rythme": rng.uniform(0.9, 1.15),
                "encre": 0.0,
                "options": options,
                "images": {},
                "cle": None,
            }
        )

    # Les sardines nagent ensemble, au loin
    sens, x, y = rng.choice([-1, 1]), rng.uniform(0.60, 0.95), rng.uniform(0.18, 0.60)
    vitesse = rng.uniform(0.032, 0.042)
    for i in range(n_banc):
        ajouter(
            _dessiner_poisson,
            0.205 * rng.uniform(0.92, 1.08),
            y + (0.0, 0.10, -0.08, 0.05, -0.02)[i],
            vitesse,
            0.15,
            espece="sardine",
            sens=sens,
            pause=1.0,
            x=x + (0.0, -0.055, -0.075, -0.125, -0.170)[i] * sens,
        )

    # Les tropicaux se partagent la hauteur, chacun sa profondeur
    especes = rng.sample(POISSONS_TROPICAUX, len(POISSONS_TROPICAUX))
    n_tropicaux = n - n_grands - n_banc
    for i in range(n_tropicaux):
        ajouter(
            _dessiner_poisson,
            rng.uniform(0.27, 0.36),
            0.16 + 0.66 * (i + rng.uniform(0.2, 0.8)) / max(1, n_tropicaux),
            rng.uniform(0.022, 0.044),
            rng.uniform(0.45, 0.85),
            espece=especes[i % len(especes)],
            x=0.40 + 0.70 * (i + rng.uniform(0.0, 1.0)) / max(1, n_tropicaux),
        )

    for i, nom in enumerate(rng.sample(list(GRANDS_ANIMAUX), n_grands)):
        fiche = GRANDS_ANIMAUX[nom]
        ajouter(
            fiche["dessin"],
            fiche["taille"] * rng.uniform(0.94, 1.06),
            rng.uniform(*fiche["profondeur"]),
            0.032 * fiche["vitesse"] * rng.uniform(0.9, 1.1),
            1.0,
            couleur=QColor(rng.choice(fiche["couleurs"])),
            x=0.50 + 0.62 * (i + rng.uniform(0.1, 0.9)) / n_grands,
        )

    return sorted(animaux, key=lambda animal: animal["plan"])


def _generer_bouees(n: int) -> list[dict]:
    """Place les bouées là où elles ne touchent pas le cercle de données."""

    rng = random.Random()
    zones = [(0.443, 0.493), (0.925, 0.945), (0.635, 0.655)]

    return [
        {
            "x": rng.uniform(*zones[i % len(zones)]),
            "echelle": rng.uniform(0.94, 1.06) * (1.0 if i == 0 else 0.78),
            "phase": rng.uniform(0.0, math.tau),
        }
        for i in range(n)
    ]


def _generer_fond_marin() -> list[dict]:
    """Sème rochers, coraux et algues au fond de l'eau, vers la droite."""

    rng = random.Random()
    couleurs = {
        "rocher": ["#7E8CA0", "#8A8698"],
        "corail": ["#F0708A", "#F59A55", "#B57BD8"],
        "algue": ["#3E9A6B", "#5BA54E", "#2F8C86"],
    }
    tailles = {"rocher": 0.24, "corail": 0.31, "algue": 0.50}
    suite = [
        "algue",
        "corail",
        "rocher",
        "algue",
        "corail",
        "algue",
        "corail",
        "rocher",
    ]

    return [
        {
            "genre": genre,
            "x": 0.600 + 0.380 * (i + rng.uniform(0.15, 0.85)) / len(suite),
            "taille": tailles[genre] * rng.uniform(0.80, 1.12),
            "couleur": rng.choice(couleurs[genre]),
            "graine": rng.randint(0, 99999),
        }
        for i, genre in enumerate(suite)
    ]


# 2 -- Classe de la mer --------------------------------------------------------


class MerAnimee:
    """
    Mer vue en coupe, comme à travers la vitre d'un aquarium.

    Elle ne possède pas de surface : elle se dessine sur le QPainter du widget
    qui l'utilise. Celui-ci appelle ``avancer`` à chaque pas d'animation.

    Un animal détaillé est long à dessiner. Chacun de ses battements est donc
    découpé en images, dessinées une seule fois puis réutilisées.
    """

    def __init__(
        self,
        n_bulles: int = 18,
        n_poissons: int = 6,
        n_bouees: int = 1,
        niveau_mer_ratio: float = 1 / 3,
    ) -> None:

        # Part de la carte occupée par la mer, en partant du bas
        self.niveau_mer_ratio = niveau_mer_ratio
        self._temps = 0.0

        rng = random.Random()
        self._animaux = _generer_animaux(max(1, int(n_poissons)))
        self._bouees = _generer_bouees(max(0, int(n_bouees)))
        self._fond_marin = _generer_fond_marin()
        self._images_fond = {}
        self._cle_fond = None
        self._rect_trajets = None

        # Les bulles montent en chapelets depuis quelques points du fond
        sources = [rng.uniform(0.46, 0.97) for _ in range(4)]
        self._bulles = [
            {
                "x": rng.choice(sources) + rng.gauss(0.0, 0.008),
                "y": rng.uniform(0.0, 1.0),
                "rayon": rng.uniform(0.010, 0.030),
                "vitesse": rng.uniform(0.10, 0.20),
                "phase": rng.uniform(0.0, math.tau),
            }
            for _ in range(n_bulles)
        ]
        self._rayons = [
            (0.38 + 0.64 * (i + rng.uniform(0.2, 0.8)) / 5, rng.uniform(0.0, math.tau))
            for i in range(5)
        ]

    # 2.1 -- Animation ---------------------------------------------------------

    def avancer(self, delta_s: float) -> None:
        """Fait avancer la mer de delta_s secondes."""

        self._temps += delta_s

        for bulle in self._bulles:
            bulle["y"] -= bulle["vitesse"] * delta_s
            if bulle["y"] < 0:
                bulle["y"] = 1.0

        for animal in self._animaux:
            repos = min(delta_s, animal["attente"])
            animal["attente"] -= repos
            animal["x"] += animal["vitesse"] * animal["sens"] * (delta_s - repos)
            animal["phase"] += 5.2 * animal["rythme"] * delta_s

            # Le demi-tour se fait toujours hors de vue. Le rebond exact garde
            # les sardines en formation
            borne = animal["x_max"] if animal["sens"] > 0 else animal["x_min"]
            if (animal["x"] - borne) * animal["sens"] >= 0:
                animal["x"] = 2 * borne - animal["x"]
                animal["sens"] = -animal["sens"]
                animal["attente"] = animal["pause"]

            if animal["dessin"] is _dessiner_poulpe:
                if animal["encre"] > 0:
                    animal["encre"] = max(0.0, animal["encre"] - 0.40 * delta_s)
                elif (
                    # Loin des bords : le nuage se dissipe avant le demi-tour
                    animal["x_min"] + 0.06 < animal["x"] < animal["x_max"] - 0.06
                    and random.random() < 0.05 * delta_s
                ):
                    animal["encre"] = 1.0

    # 2.2 -- Géométrie ---------------------------------------------------------

    def niveau(self, rect: QRectF) -> float:
        """Ordonnée moyenne de la surface de l'eau."""

        return rect.bottom() - rect.height() * self.niveau_mer_ratio

    def _vague(self, rect: QRectF, x: float, arriere: bool = False) -> float:
        """Ordonnée de la surface à l'abscisse x."""

        t = (x - rect.left()) / max(1.0, rect.width())
        hauteur = rect.height()
        if arriere:
            return (
                self.niveau(rect)
                - hauteur * 0.012
                + math.sin(t * 9.0 - self._temps * 0.8 + 1.7) * hauteur * 0.011
            )
        return (
            self.niveau(rect)
            + math.sin(t * 12.5 + self._temps * 1.6) * hauteur * 0.012
            + math.sin(t * 31.0 - self._temps * 1.1) * hauteur * 0.005
        )

    def _chemin_surface(
        self, rect: QRectF, arriere: bool = False, ferme: bool = True
    ) -> QPainterPath:
        """Contour de l'eau, ou seulement la ligne de surface."""

        n = 48
        chemin = QPainterPath()
        for i in range(n + 1):
            x = rect.left() + rect.width() * i / n
            point = QPointF(x, self._vague(rect, x, arriere))
            chemin.lineTo(point) if i else chemin.moveTo(point)
        if ferme:
            chemin.lineTo(rect.bottomRight())
            chemin.lineTo(rect.bottomLeft())
            chemin.closeSubpath()
        return chemin

    def _mesurer_trajets(self, rect: QRectF, profil: Callable) -> None:
        """
        Fixe les deux bouts du trajet de chaque animal, là où il est tout à fait
        caché : derrière le sable à gauche, hors du cadre à droite.
        """

        self._rect_trajets = QRectF(rect)
        hauteur_mer = rect.height() * self.niveau_mer_ratio

        for animal in self._animaux:
            taille = hauteur_mer * animal["taille"]
            demi_longueur = 0.58 * taille / max(1.0, rect.width())

            # Le sable doit couvrir la queue, du ventre jusqu'au dos
            dos = max(0.0, hauteur_mer * (animal["profondeur"] - 0.03) - 0.40 * taille)
            t = 0.95
            while t > 0 and (
                profil(rect, rect.left() + rect.width() * t) > self.niveau(rect) + dos
            ):
                t -= 0.01
            animal["x_min"] = t - demi_longueur
            animal["x_max"] = 1.01 + demi_longueur

        # Les sardines tournent toutes au même endroit, pour rester en banc
        banc = [a for a in self._animaux if a["options"].get("espece") == "sardine"]
        if banc:
            x_min = min(animal["x_min"] for animal in banc)
            x_max = max(animal["x_max"] for animal in banc)
            for animal in banc:
                animal["x_min"], animal["x_max"] = x_min, x_max

        for animal in self._animaux:
            animal["x"] = min(max(animal["x"], animal["x_min"]), animal["x_max"])

    # 2.3 -- Images gardées en mémoire -----------------------------------------

    def _image_animal(
        self, animal: dict, taille: float, palette: dict, ratio: float
    ) -> QPixmap:
        """Image de l'animal à cet instant de son battement."""

        # L'eau bleuit ce qui est loin, et tout ce qui nage la nuit
        voile = 0.05 + 0.36 * (1 - animal["plan"]) + 0.34 * palette["nuit"]
        voile = round(voile * 40) / 40
        eau = melanger(palette["mer_haut"], palette["mer_bas"], animal["profondeur"])
        cle = (round(taille, 1), ratio, voile, eau.rgba() & 0xFFF8F8F8)
        if animal["cle"] != cle:
            animal["cle"], animal["images"] = cle, {}

        i = int(animal["phase"] / math.tau * N_IMAGES) % N_IMAGES
        if i in animal["images"]:
            return animal["images"][i]

        cote = taille * 1.6
        image = QPixmap(math.ceil(cote * ratio), math.ceil(cote * ratio))
        image.setDevicePixelRatio(ratio)
        image.fill(Qt.GlobalColor.transparent)

        painter = QPainter(image)
        animal["dessin"](
            painter,
            QPointF(cote / 2, cote / 2),
            taille,
            1,
            phase=i * math.tau / N_IMAGES,
            **animal["options"],
        )
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceAtop)
        painter.fillRect(
            QRectF(0, 0, cote, cote), translucide(eau, round(255 * min(0.8, voile)))
        )
        painter.end()

        animal["images"][i] = image
        return image

    def _image_fond(
        self, rect: QRectF, palette: dict, profil: Callable, ratio: float
    ) -> tuple[QPixmap, QPointF]:
        """Bande du fond marin, avec les algues à cet instant de leur balancement."""

        n = 100  # pour un balancement de 5 s, soit 20 images par seconde
        eau = palette["mer_bas"]
        cle = (rect.width(), rect.height(), ratio, eau.rgba() & 0xFFF8F8F8)
        if self._cle_fond != cle:
            self._cle_fond, self._images_fond = cle, {}

        hauteur_mer = rect.height() * self.niveau_mer_ratio
        coin = QPointF(rect.left() + rect.width() * 0.53, rect.bottom() - hauteur_mer)
        i = int(self._temps / 5.0 * n) % n

        if i not in self._images_fond:
            image = QPixmap(
                math.ceil(rect.width() * 0.47 * ratio), math.ceil(hauteur_mer * ratio)
            )
            image.setDevicePixelRatio(ratio)
            image.fill(Qt.GlobalColor.transparent)
            painter = QPainter(image)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.translate(-coin)

            for element in self._fond_marin:
                x = rect.left() + rect.width() * element["x"]
                pied = QPointF(x, profil(rect, x) + 1.5)
                taille = hauteur_mer * element["taille"]
                if element["genre"] == "algue":
                    _dessiner_algue(
                        painter,
                        pied,
                        taille,
                        element["couleur"],
                        phase=i * math.tau / n + element["x"] * 9,
                        graine=element["graine"],
                    )
                elif element["genre"] == "corail":
                    _dessiner_corail(
                        painter, pied, taille, element["couleur"], element["graine"]
                    )
                else:
                    _dessiner_rocher(painter, pied, taille, element["couleur"])

            painter.resetTransform()
            painter.setCompositionMode(
                QPainter.CompositionMode.CompositionMode_SourceAtop
            )
            voile = 0.30 + 0.25 * palette["nuit"]
            painter.fillRect(
                QRectF(0, 0, rect.width(), rect.height()),
                translucide(eau, round(255 * voile)),
            )
            painter.end()
            self._images_fond[i] = image

        return self._images_fond[i], coin

    # 2.4 -- Rendu -------------------------------------------------------------

    def dessiner(
        self, painter: QPainter, rect: QRectF, palette: dict, profil: Callable
    ) -> None:
        """
        Dessine toute la mer.

        profil : fonction (rect, x) donnant l'ordonnée du sable, sous l'eau
        comme au sec. Le sable, dessiné ensuite, cache les animaux qui passent
        derrière lui.
        """

        niveau = self.niveau(rect)
        hauteur_mer = rect.bottom() - niveau
        ratio = painter.device().devicePixelRatioF()
        clarte = 1.0 - palette["nuit"]
        haut, bas, ecume = palette["mer_haut"], palette["mer_bas"], palette["ecume"]

        painter.setPen(Qt.PenStyle.NoPen)

        # Vagues du fond, puis l'eau
        painter.setBrush(translucide(melanger(haut, palette["ciel_bas"], 0.45), 235))
        painter.drawPath(self._chemin_surface(rect, arriere=True))

        eau = QLinearGradient(0, niveau - hauteur_mer * 0.05, 0, rect.bottom())
        eau.setColorAt(0.0, melanger(haut, ecume, 0.35))
        eau.setColorAt(0.14, haut)
        eau.setColorAt(0.55, melanger(haut, bas, 0.55))
        eau.setColorAt(1.0, bas)
        painter.setBrush(eau)
        mer = self._chemin_surface(rect)
        painter.drawPath(mer)

        painter.save()
        painter.setClipPath(mer, Qt.ClipOperation.IntersectClip)

        # Rayons de lumière, qui se balancent avec les vagues
        for x, phase in self._rayons:
            force = (0.55 + 0.45 * math.sin(self._temps * 0.7 + phase)) * (
                0.15 + 0.85 * clarte
            )
            pied = rect.left() + rect.width() * x
            ecart = hauteur_mer * (0.42 + 0.06 * math.sin(self._temps * 0.5 + phase))
            large = hauteur_mer * 0.13
            faisceau = QPainterPath(QPointF(pied, niveau - 6))
            faisceau.lineTo(pied + large, niveau - 6)
            faisceau.lineTo(pied + large * 1.9 - ecart, rect.bottom())
            faisceau.lineTo(pied - large * 0.6 - ecart, rect.bottom())
            faisceau.closeSubpath()
            lumiere = QLinearGradient(0, niveau, 0, rect.bottom())
            lumiere.setColorAt(0.0, QColor(255, 255, 240, round(88 * force)))
            lumiere.setColorAt(0.9, QColor(255, 255, 240, 0))
            painter.setBrush(lumiere)
            painter.drawPath(faisceau)

        # Fond marin
        image, coin = self._image_fond(rect, palette, profil, ratio)
        painter.drawPixmap(coin, image)
        painter.restore()

        self._dessiner_bouees(painter, rect, palette, profil, hauteur_mer)

        painter.save()
        painter.setClipPath(mer, Qt.ClipOperation.IntersectClip)

        # Bulles
        for bulle in self._bulles:
            x = rect.left() + rect.width() * bulle["x"]
            fond = min(rect.bottom(), profil(rect, x))
            y = niveau + (fond - niveau) * bulle["y"]
            x += math.sin(self._temps * 2.2 + bulle["phase"]) * hauteur_mer * 0.018
            # Elles grossissent en remontant
            r = hauteur_mer * bulle["rayon"] * (1.25 - 0.55 * bulle["y"])
            painter.setPen(crayon(translucide(ecume, 165), 0.7))
            painter.setBrush(translucide(ecume, 40))
            painter.drawEllipse(QPointF(x, y), r, r)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(translucide(ecume, 220))
            painter.drawEllipse(QPointF(x - r * 0.35, y - r * 0.35), r * 0.24, r * 0.24)

        self._dessiner_animaux(painter, rect, palette, profil, hauteur_mer, ratio)
        painter.restore()

        # Ligne d'écume à la surface
        ligne = self._chemin_surface(rect, ferme=False)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(crayon(translucide(ecume, 70), hauteur_mer * 0.060))
        painter.drawPath(ligne.translated(0, hauteur_mer * 0.030))
        painter.setPen(crayon(translucide(ecume, 225), 1.5))
        painter.drawPath(ligne)

    def _dessiner_bouees(
        self,
        painter: QPainter,
        rect: QRectF,
        palette: dict,
        profil: Callable,
        hauteur_mer: float,
    ) -> None:
        """Dessine les bouées, inclinées par la vague, le bas dans l'eau."""

        for bouee in self._bouees:
            x = rect.left() + rect.width() * bouee["x"]
            y = self._vague(rect, x)
            taille = hauteur_mer * 0.46 * bouee["echelle"]
            pente = (self._vague(rect, x + 8) - self._vague(rect, x - 8)) / 16

            _dessiner_bouee(
                painter,
                QPointF(x, y),
                taille,
                y_fond=profil(rect, x + taille * 0.16),
                phase=self._temps * 1.1 + bouee["phase"],
                inclinaison=math.degrees(math.atan(pente)) * 1.6,
            )
            # La partie immergée se voit à travers l'eau
            immerge = QRectF(x - taille * 0.30, y + 0.5, taille * 0.60, taille * 0.26)
            painter.fillRect(immerge, translucide(palette["mer_haut"], 120))

    def _dessiner_animaux(
        self,
        painter: QPainter,
        rect: QRectF,
        palette: dict,
        profil: Callable,
        hauteur_mer: float,
        ratio: float,
    ) -> None:
        """Dessine les animaux, du plus lointain au plus proche."""

        if self._rect_trajets != rect:
            self._mesurer_trajets(rect, profil)

        niveau = rect.bottom() - hauteur_mer

        for animal in self._animaux:
            taille = hauteur_mer * animal["taille"]
            x = rect.left() + rect.width() * animal["x"]
            if animal["attente"] > 0 or x - taille > rect.right():
                continue

            balancement = self._temps * 0.9 + animal["profondeur"] * 40
            y = niveau + hauteur_mer * animal["profondeur"]
            y += math.sin(balancement) * hauteur_mer * 0.022
            centre = QPointF(x, y)

            if animal["encre"] > 0:
                preparer(painter, centre, taille, animal["sens"])
                _dessiner_encre(painter, animal["encre"])
                painter.restore()

            image = self._image_animal(animal, taille, palette, ratio)
            painter.save()
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            painter.translate(centre)
            painter.scale(animal["sens"], 1)
            painter.rotate(2.5 * math.cos(balancement))
            painter.drawPixmap(QPointF(-taille * 0.8, -taille * 0.8), image)
            painter.restore()
