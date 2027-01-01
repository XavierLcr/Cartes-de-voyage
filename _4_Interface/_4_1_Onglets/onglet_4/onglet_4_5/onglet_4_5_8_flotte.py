################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_5                                #
# Onglet 4.5.8 – Flotte : place et mouvements de tous les engins               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np
from PyQt6.QtCore import QPointF
from PyQt6.QtGui import QPainter

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_1_calculs import (
    BALLON,
    CERF_VOLANT,
    MONTGOLFIERE,
    Voyage,
    altitude,
    ecarter,
    limites_etage,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_2_cadre import (
    Cadre,
    Images,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_7_engins import (
    NACELLE_MIN,
    TAILLES,
    Aspect,
    dessiner_bande,
    dessiner_fil,
    dessiner_halo,
    dessiner_ombre,
    dessiner_piquet,
    encombrement,
    image_engin,
    image_queue,
    peindre_engin,
)
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_9_ballon import BAS_DU_NOEUD


# 1 -- Pose d'un engin ---------------------------------------------------------


@dataclass(slots=True)
class Pose:
    """
    Place d'un engin à un moment donné.

    dx, dy : écart avec sa place idéale, pour ne pas en cacher un autre ;
    vol : 0 au sol, 1 à sa place, 2 une fois envolé par le haut de la scène.
    """

    dx: float = 0.0
    dy: float = 0.0
    taille: float = 0.0
    vol: float = 0.0


def _entre(a: Pose, b: Pose, part: float, part_vol: float) -> Pose:
    """Pose intermédiaire entre deux autres."""

    return Pose(
        a.dx + (b.dx - a.dx) * part,
        a.dy + (b.dy - a.dy) * part,
        a.taille + (b.taille - a.taille) * part,
        a.vol + (b.vol - a.vol) * part_vol,
    )


def adoucir(t: float) -> float:
    """Départ et arrivée en douceur, de 0 à 1."""

    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


# 2 -- Flotte ------------------------------------------------------------------


class Flotte:
    """
    Engins des voyages.

    Un ballon ou un cerf-volant flotte près de ses dates, et son fil descend au jour
    du départ. La nacelle d'une montgolfière couvre exactement ses dates. Leur hauteur
    suit la distance : chacun reste dans son étage du ciel.
    """

    # Part du ciel que les engins peuvent occuper, et limites de leur taille
    OCCUPATION = 0.27
    ECHELLES = (0.47, 1.18)

    # Part des engins qui peut en cacher d'autres, avant de tous les rapetisser
    CHEVAUCHEMENT = 0.03

    # Écart permis avec les dates, en pixels, pour les engins au bout d'un fil
    ECART_MAX = 78

    # Agrandissement sous la souris
    LOUPE = 1.28

    # Part du changement de période qui sépare le premier du dernier départ
    RETARD = 0.35

    def __init__(self) -> None:
        self._voyages: dict[str, Voyage] = {}
        self._aspects: dict[str, Aspect] = {}
        self._avant: dict[str, Pose] = {}
        self._apres: dict[str, Pose] = {}
        self._retards: dict[str, float] = {}
        self._loupes: dict[str, float] = {}
        self._temps = 0.0
        self.echelle = 1.0
        self.survole: str | None = None

    # 2.1 -- Données -----------------------------------------------------------

    def set_voyages(self, voyages: list[Voyage], aspects: dict[str, Aspect]) -> None:
        """Change les voyages. Ceux qui n'existent plus disparaissent."""

        self._voyages = {v.clef: v for v in voyages}
        self._aspects = aspects
        for poses in (self._avant, self._apres, self._loupes):
            for clef in [c for c in poses if c not in self._voyages]:
                del poses[clef]
        if self.survole not in self._voyages:
            self.survole = None

    def viser(self, cadre: Cadre, visibles: list[Voyage], part: float) -> None:
        """
        Donne aux engins leur place dans une nouvelle période.

        part : avancement du changement précédent, d'où l'on repart.
        """

        self._avant = {
            clef: pose
            for clef in self._apres
            if (pose := self.pose(clef, part)).vol < 2
        }
        self._apres = self._placer(cadre, visibles)
        rangs = {v.clef: i for i, v in enumerate(visibles)}
        self._retards = {
            clef: self.RETARD * rang / max(1, len(rangs) - 1)
            for clef, rang in rangs.items()
        }
        for clef, pose in self._avant.items():
            if clef not in self._apres:
                # Un engin encore au sol y reste, les autres s'envolent
                vol = 2.0 if pose.vol > 0.4 else 0.0
                self._apres[clef] = replace(pose, vol=vol)
        for clef, pose in self._apres.items():
            self._avant.setdefault(clef, replace(pose, vol=0.0))

    def decoller(self) -> None:
        """Repose tous les engins au sol, d'où ils vont s'élever."""

        self._apres = {c: pose for c, pose in self._apres.items() if pose.vol == 1}
        self._avant = {c: replace(pose, vol=0.0) for c, pose in self._apres.items()}

    def terminer(self) -> None:
        """Oublie les engins partis, à la fin d'un changement."""

        self._apres = {c: pose for c, pose in self._apres.items() if pose.vol == 1}
        self._avant = dict(self._apres)

    def pose(self, clef: str, part: float) -> Pose:
        """Pose d'un engin pendant un changement de période."""

        apres = self._apres[clef]
        avant = self._avant.get(clef, apres)
        retard = self._retards.get(clef, 0.0)
        vol = adoucir((part - retard) / (1 - self.RETARD))
        return _entre(avant, apres, adoucir(part), vol)

    # 2.2 -- Places ------------------------------------------------------------

    @staticmethod
    def _jours(voyage: Voyage) -> tuple[int, int]:
        """Premier jour, et lendemain du dernier."""

        return voyage.debut.toordinal(), voyage.fin.toordinal() + 1

    def _ancre(self, cadre: Cadre, voyage: Voyage) -> QPointF:
        """Place idéale d'un engin : ses dates et sa distance."""

        debut, fin = self._jours(voyage)
        # Un voyage qui dépasse de la période est centré sur les jours visibles
        gauche, droite = max(debut, cadre.debut), min(fin, cadre.fin)
        if droite <= gauche:
            gauche, droite = debut, fin
        return QPointF(
            cadre.x((gauche + droite) / 2), cadre.y_altitude(altitude(voyage.distance))
        )

    def _nacelle(self, cadre: Cadre, voyage: Voyage, taille: float) -> float:
        """Largeur de la nacelle : la durée du voyage dans la période."""

        if voyage.engin != MONTGOLFIERE:
            return 0.0
        debut, fin = self._jours(voyage)
        return max(cadre.x_borne(fin) - cadre.x_borne(debut), NACELLE_MIN * taille)

    def _placer(self, cadre: Cadre, voyages: list[Voyage]) -> dict[str, Pose]:
        """Choisit la taille des engins, et les écarte les uns des autres."""

        if not voyages:
            return {}

        u = cadre.u
        ciel = (cadre.droite - cadre.gauche) * (cadre.y_horizon - cadre.rect.top())

        # -- Tailles : plus petites quand le ciel se remplit -------------------
        surface = 0.0
        for voyage in voyages:
            demi_x, demi_y = encombrement(voyage.engin, TAILLES[voyage.engin] * u)
            surface += 4 * demi_x * demi_y
        mini, maxi = self.ECHELLES
        echelle = max(mini, min(maxi, math.sqrt(self.OCCUPATION * ciel / surface)))

        # Des voyages aux mêmes dates se gênent, même dans un ciel presque vide
        while True:
            poses, trop = self._essayer(cadre, voyages, echelle)
            if trop < self.CHEVAUCHEMENT or echelle <= mini:
                self.echelle = echelle
                return poses
            echelle = max(mini, 0.84 * echelle)

    def _essayer(
        self, cadre: Cadre, voyages: list[Voyage], echelle: float
    ) -> tuple[dict[str, Pose], float]:
        """Place les engins à une échelle, et donne la part qui se chevauche encore."""

        u = cadre.u
        tailles, cibles, demis, bas, haut = [], [], [], [], []
        for voyage in voyages:
            taille = TAILLES[voyage.engin] * u * echelle
            if voyage.engin == MONTGOLFIERE:
                # Une longue nacelle est portée par un plus grand ballon
                longue = 0.95 * self._nacelle(cadre, voyage, 0)
                taille = max(
                    taille, min(longue, 0.38 * (cadre.y_sol - cadre.rect.top()))
                )
            nacelle = self._nacelle(cadre, voyage, taille)
            demi_x, demi_y = encombrement(voyage.engin, taille, nacelle)
            ancre = self._ancre(cadre, voyage)

            # -- Écarts permis : presque rien pour une nacelle, qui montre ses dates
            ecart = self.ECART_MAX * u
            if voyage.engin == MONTGOLFIERE:
                debut, fin = self._jours(voyage)
                exacte = cadre.x_borne(fin) - cadre.x_borne(debut)
                ecart = 1.2 * max(0.0, nacelle - exacte)
            sol, ciel_etage = limites_etage(voyage.distance)
            y_haut = max(
                cadre.y_altitude(ciel_etage), cadre.rect.top() + demi_y + 5 * u
            )
            # Une queue de cerf-volant ne traîne pas sur la poutre
            sous = 1.55 * taille if voyage.engin == CERF_VOLANT else demi_y + 5 * u
            y_bas = min(cadre.y_altitude(sol), cadre.y_sol - sous - 2 * u)

            tailles.append(taille)
            cibles.append((ancre.x(), min(max(ancre.y(), y_haut), max(y_haut, y_bas))))
            demis.append((demi_x + 1.5 * u, demi_y + 1.5 * u))
            # Les distances, à gauche, restent lisibles, et rien n'est coupé à droite
            x_min = cadre.gauche + demi_x - 14 * u
            x_max = max(x_min, cadre.rect.right() - demi_x - 2 * u)
            bas.append((min(x_max, max(x_min, ancre.x() - ecart)), y_haut))
            haut.append((min(x_max, max(x_min, ancre.x() + ecart)), max(y_haut, y_bas)))

        places, trop = ecarter(
            np.array(cibles, float),
            np.array(demis, float),
            np.array(bas, float),
            np.array(haut, float),
        )
        poses = {}
        for voyage, taille, place in zip(voyages, tailles, places):
            ancre = self._ancre(cadre, voyage)
            poses[voyage.clef] = Pose(
                float(place[0]) - ancre.x(), float(place[1]) - ancre.y(), taille, 1.0
            )
        return poses, trop

    def _centre(
        self, cadre: Cadre, voyage: Voyage, pose: Pose
    ) -> tuple[QPointF, float]:
        """Centre d'un engin, et part de sa taille."""

        centre = self._ancre(cadre, voyage) + QPointF(pose.dx, pose.dy)
        if pose.vol < 1:
            # Il gonfle près de la poutre, puis s'élève
            centre.setY(cadre.y_sol + (centre.y() - cadre.y_sol) * pose.vol)
            return centre, min(1.0, 2.2 * pose.vol)
        if pose.vol > 1:
            dehors = cadre.rect.top() - 1.2 * pose.taille
            centre.setY(centre.y() + (dehors - centre.y()) * (pose.vol - 1))
        return centre, 1.0

    # 2.3 -- Souris ------------------------------------------------------------

    def survoler(self, cadre: Cadre, point: QPointF) -> Voyage | None:
        """Désigne l'engin sous la souris, le plus proche s'il y en a plusieurs."""

        meilleur, trouve = 1.0, None
        for clef, pose in self._apres.items():
            voyage = self._voyages[clef]
            if pose.vol != 1:
                continue
            centre, _ = self._centre(cadre, voyage, pose)
            nacelle = self._nacelle(cadre, voyage, pose.taille)
            demi_x, demi_y = encombrement(voyage.engin, pose.taille, nacelle)
            ecart = point - centre
            loin = max(
                abs(ecart.x()) / (demi_x + 3 * cadre.u),
                abs(ecart.y()) / (demi_y + 3 * cadre.u),
            )
            if loin < meilleur:
                meilleur, trouve = loin, voyage
        self.survole = trouve.clef if trouve else None
        return trouve

    # 2.4 -- Mouvements --------------------------------------------------------

    def avancer(self, delta_s: float) -> None:
        """Fait souffler le vent, et grossir l'engin sous la souris."""

        self._temps += delta_s
        pas = min(1.0, 9 * delta_s)
        if self.survole is not None:
            self._loupes.setdefault(self.survole, 0.0)
        for clef, part in list(self._loupes.items()):
            part += ((clef == self.survole) - part) * pas
            if part < 0.01 and clef != self.survole:
                del self._loupes[clef]
            else:
                self._loupes[clef] = part

    def _balancer(self, aspect: Aspect, u: float) -> tuple[QPointF, float]:
        """Déplacement et inclinaison, en degrés, que le vent donne à un engin."""

        t, phase = self._temps, aspect.phase
        if aspect.engin == MONTGOLFIERE:
            return QPointF(0, 1.9 * math.sin(0.55 * t + phase)) * u, 0.0
        if aspect.engin == BALLON:
            dx = 1.8 * math.sin(0.8 * t + phase) + 0.7 * math.sin(1.7 * t + 2 * phase)
            return QPointF(dx, 1.2 * math.sin(0.6 * t + 3 * phase)) * u, 2.6 * dx
        dx = 2.6 * math.sin(0.7 * t + phase) + 1.1 * math.sin(1.9 * t + 2 * phase)
        dy = 2.0 * math.sin(1.1 * t + 1.7 * phase)
        penche = 13 if math.sin(phase) > 0 else -13
        return QPointF(dx, dy) * u, penche + 2.4 * dx

    # 2.5 -- Dessin ------------------------------------------------------------

    def _en_vol(self, cadre: Cadre, part: float):
        """Donne les engins visibles, avec leur pose, leur centre et leur taille."""

        for clef in self._apres:
            pose = self.pose(clef, part)
            if pose.vol > 0.01:
                voyage = self._voyages[clef]
                centre, echelle = self._centre(cadre, voyage, pose)
                yield clef, voyage, self._aspects[clef], pose, centre, echelle

    @staticmethod
    def _presence(pose: Pose) -> float:
        """Part visible des repères au sol, qui suivent l'arrivée et le départ."""

        return min(1.0, pose.vol) - max(0.0, pose.vol - 1)

    def dessiner_reperes(
        self, painter: QPainter, cadre: Cadre, images: Images, part: float
    ) -> None:
        """Dessine ce qui marque les voyages au sol : ombres, rubans et piquets."""

        u, nuit = cadre.u, images.palette["nuit"]
        fin = max(0.55, min(1.0, self.echelle))
        en_vol = list(self._en_vol(cadre, part))

        # -- Ombres ------------------------------------------------------------
        for _, voyage, aspect, pose, centre, echelle in en_vol:
            if aspect.engin == MONTGOLFIERE and pose.vol <= 1 and nuit < 0.98:
                proche = 1 - 0.6 * altitude(voyage.distance)
                dessiner_ombre(
                    painter,
                    centre.x() + 5 * u,
                    cadre.y_sol - 15 * u,
                    0.36 * pose.taille * echelle * (1.25 - 0.35 * proche),
                    proche * echelle * (1 - nuit),
                )

        # -- Rubans et piquets -------------------------------------------------
        for _, voyage, aspect, pose, _, _ in en_vol:
            presence = self._presence(pose)
            if presence <= 0.02 or not self._est_visible(cadre, voyage):
                continue
            self._dessiner_ruban(painter, cadre, images, voyage, aspect, presence, 0.0)
            if aspect.engin != MONTGOLFIERE and pose.vol <= 1:
                pied = QPointF(self._x_depart(cadre, voyage), cadre.y_sol - 1.2 * u)
                dessiner_piquet(painter, images, pied, u * fin * presence)

    def _est_visible(self, cadre: Cadre, voyage: Voyage) -> bool:
        """Indique si un voyage a au moins un jour dans la période affichée."""

        debut, fin = self._jours(voyage)
        return fin > cadre.debut and debut < cadre.fin

    def _x_depart(self, cadre: Cadre, voyage: Voyage) -> float:
        """Abscisse du jour du départ, où est planté le piquet."""

        return cadre.x_borne(self._jours(voyage)[0] + 0.5)

    def _dessiner_ruban(
        self,
        painter: QPainter,
        cadre: Cadre,
        images: Images,
        voyage: Voyage,
        aspect: Aspect,
        presence: float,
        loupe: float,
    ) -> None:
        """Dessine le ruban des jours du voyage, plus épais sous la souris."""

        debut, fin = self._jours(voyage)
        gauche, droite = cadre.x_borne(debut), cadre.x_borne(fin)
        milieu, demi = (gauche + droite) / 2, (droite - gauche) / 2 * presence
        epaisseur = 0.8 + 0.2 * max(0.55, min(1.0, self.echelle)) + 0.45 * loupe
        dessiner_bande(
            painter,
            images,
            aspect.couleur,
            milieu - demi,
            milieu + demi,
            cadre.y_sol,
            cadre.u * epaisseur * min(1.0, 2 * presence),
        )

    def dessiner_fils(
        self, painter: QPainter, cadre: Cadre, images: Images, part: float
    ) -> None:
        """Dessine les fils, du piquet du départ à l'engin que le vent balance."""

        u = cadre.u
        fin = max(0.55, min(1.0, self.echelle))
        for clef, voyage, aspect, pose, centre, echelle in self._en_vol(cadre, part):
            loupe = self._loupes.get(clef, 0.0)
            presence = self._presence(pose)
            if presence <= 0.02 or not self._est_visible(cadre, voyage):
                continue
            if loupe:
                self._dessiner_ruban(
                    painter, cadre, images, voyage, aspect, presence, loupe
                )
            if aspect.engin == MONTGOLFIERE:
                continue

            deplacement, angle = self._balancer(aspect, u * fin)
            bas = BAS_DU_NOEUD if aspect.engin == BALLON else 0.10
            tourne = math.radians(angle)
            taille = pose.taille * echelle * (1 + (self.LOUPE - 1) * loupe)
            depart = centre + deplacement
            depart += QPointF(-math.sin(tourne), math.cos(tourne)) * bas * taille
            bout = QPointF(
                self._x_depart(cadre, voyage), cadre.y_sol - (1.2 + 4 * fin) * u
            )
            if pose.vol > 1:
                # Le fil d'un engin qui s'envole le suit
                bout = bout + (depart + QPointF(0, 60 * u) - bout) * min(
                    1.0, 1.6 * (pose.vol - 1)
                )
            dessiner_fil(
                painter,
                images,
                depart,
                bout,
                2.5 * u * math.sin(0.9 * self._temps + aspect.phase),
                (0.75 + 0.25 * fin + 0.9 * loupe) * u,
                round(95 + 75 * fin * fin + 60 * loupe) if fin < 1 or loupe else 170,
            )

    def dessiner(
        self,
        painter: QPainter,
        cadre: Cadre,
        images: Images,
        ratio: float,
        part: float,
    ) -> None:
        """Dessine les engins, les plus grands derrière et celui survolé devant."""

        poses = [(clef, self.pose(clef, part)) for clef in self._apres]
        poses = [(clef, pose) for clef, pose in poses if pose.vol > 0.01]
        poses.sort(key=lambda e: (self._loupes.get(e[0], 0.0), -e[1].taille))
        for clef, pose in poses:
            self._dessiner_engin(painter, cadre, images, ratio, clef, pose, part < 1)

    def _dessiner_engin(
        self,
        painter: QPainter,
        cadre: Cadre,
        images: Images,
        ratio: float,
        clef: str,
        pose: Pose,
        en_mouvement: bool,
    ) -> None:
        """Dessine un engin à sa place du moment, avec son balancement."""

        voyage, aspect = self._voyages[clef], self._aspects[clef]
        fin = max(0.55, min(1.0, self.echelle))
        centre, echelle = self._centre(cadre, voyage, pose)
        deplacement, angle = self._balancer(aspect, cadre.u * fin)
        echelle *= 1 + (self.LOUPE - 1) * self._loupes.get(clef, 0.0)

        # La nuit, la lueur du brûleur respire doucement
        nuit = images.palette["nuit"]
        if aspect.engin == MONTGOLFIERE and nuit > 0.02:
            souffle = 0.82 + 0.18 * math.sin(1.4 * self._temps + 2 * aspect.phase)
            dessiner_halo(
                painter,
                images,
                centre + deplacement,
                pose.taille * echelle,
                nuit * souffle,
            )

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.translate(centre + deplacement)
        if angle:
            painter.rotate(angle)
        painter.scale(echelle, echelle)

        # Pendant un changement, l'image finale est mise à l'échelle, sauf si la
        # nacelle s'allonge ou raccourcit avec les dates
        taille = self._apres[clef].taille
        nacelle = self._nacelle(cadre, voyage, pose.taille)
        nacelle_finale = self._nacelle(cadre, voyage, taille)
        if en_mouvement and nacelle_finale > 1.01 * NACELLE_MIN * taille:
            peindre_engin(painter, images, aspect, QPointF(0, 0), pose.taille, nacelle)
        else:
            painter.scale(pose.taille / taille, pose.taille / taille)
            image, milieu = image_engin(images, aspect, taille, nacelle_finale, ratio)
            painter.drawPixmap(-milieu, image)
            if aspect.engin == CERF_VOLANT:
                # La queue pend sous le cerf-volant, sans tourner avec lui
                painter.translate(0, 0.64 * taille)
                painter.rotate(-angle)
                temps = 1.15 * self._temps + aspect.phase
                image, attache = image_queue(images, aspect, taille, temps, ratio)
                painter.drawPixmap(-attache, image)
        painter.restore()
