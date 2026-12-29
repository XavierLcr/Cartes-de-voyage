################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_4_Transports                                  #
# 4.3.4.4 – Classe de création d'un train à vapeur ancien                      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from dataclasses import dataclass
from functools import lru_cache

from PyQt6.QtCore import QPoint, QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QGradient,
    QImage,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
    QRadialGradient,
)


# 1 -- Repère et fonctions utilitaires -----------------------------------------


# Tout le train est dessiné dans un même repère, agrandi ensuite à la taille
# voulue : 140 unités de haut, soit environ 31 unités par mètre.
HAUTEUR = 140.0
RAIL = 135.8  # dessus du rail
TAMPONS = 103.0  # axe des tampons, un peu plus d'un mètre au-dessus du rail

# Rayon des roues de la voiture. `phase_roues` compte les tours de ces roues.
RAYON_ROUE = 15.4


def _qcolor(couleur: QColor | str, alpha: int | None = None) -> QColor:
    """Retourne une nouvelle couleur, avec l'alpha éventuellement demandé."""
    c = QColor(couleur)
    if alpha is not None:
        c.setAlpha(max(0, min(255, alpha)))
    return c


def _melanger(couleur_1: QColor | str, couleur_2: QColor | str, t: float) -> QColor:
    """
    Mélange deux couleurs en RGB.

    `t=0` renvoie `couleur_1`, `t=1` renvoie `couleur_2`.
    """
    c1, c2 = QColor(couleur_1), QColor(couleur_2)
    t = max(0.0, min(1.0, t))

    return QColor(
        round(c1.red() * (1 - t) + c2.red() * t),
        round(c1.green() * (1 - t) + c2.green() * t),
        round(c1.blue() * (1 - t) + c2.blue() * t),
        round(c1.alpha() * (1 - t) + c2.alpha() * t),
    )


def _eclaircir(couleur: QColor | str, t: float = 0.2) -> QColor:
    """Éclaircit une couleur en la rapprochant du blanc."""
    return _melanger(couleur, "#FFFFFF", t)


def _assombrir(couleur: QColor | str, t: float = 0.2) -> QColor:
    """Assombrit une couleur en la rapprochant du noir."""
    return _melanger(couleur, "#000000", t)


def _etapes(degrade: QGradient, etapes: tuple) -> QBrush:
    """Pinceau d'un dégradé, à partir de couples (position, couleur)."""
    for position, couleur in etapes:
        degrade.setColorAt(position, QColor(couleur))
    return QBrush(degrade)


def _vertical(y1: float, y2: float, *etapes: tuple) -> QBrush:
    """Dégradé du haut vers le bas."""
    return _etapes(QLinearGradient(0.0, y1, 0.0, y2), etapes)


def _horizontal(x1: float, x2: float, *etapes: tuple) -> QBrush:
    """Dégradé de la gauche vers la droite."""
    return _etapes(QLinearGradient(x1, 0.0, x2, 0.0), etapes)


def _tole(y1: float, y2: float, couleur: QColor | str) -> QBrush:
    """Tôle peinte presque plane, un peu plus claire en haut."""
    return _vertical(
        y1,
        y2,
        (0.0, _eclaircir(couleur, 0.13)),
        (0.35, couleur),
        (1.0, _assombrir(couleur, 0.24)),
    )


def _cylindre(y1: float, y2: float, couleur: QColor | str) -> QBrush:
    """Cylindre couché : reflet en haut, ombre dessous, léger retour de lumière."""
    return _vertical(
        y1,
        y2,
        (0.0, _assombrir(couleur, 0.10)),
        (0.16, _eclaircir(couleur, 0.38)),
        (0.30, _eclaircir(couleur, 0.08)),
        (0.60, _assombrir(couleur, 0.14)),
        (0.90, _assombrir(couleur, 0.48)),
        (1.0, _assombrir(couleur, 0.34)),
    )


def _colonne(x1: float, x2: float, couleur: QColor | str) -> QBrush:
    """Cylindre debout, éclairé par la gauche."""
    return _horizontal(
        x1,
        x2,
        (0.0, _assombrir(couleur, 0.32)),
        (0.28, _eclaircir(couleur, 0.42)),
        (0.52, couleur),
        (1.0, _assombrir(couleur, 0.42)),
    )


def _bloc(
    painter: QPainter,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    pinceau: QBrush | QColor,
    rayon: float = 0.0,
) -> None:
    """Remplit un rectangle, donné par ses bords, aux coins arrondis."""
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(pinceau)
    painter.drawRoundedRect(QRectF(x1, y1, x2 - x1, y2 - y1), rayon, rayon)


def _filet(
    painter: QPainter,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    couleur: QColor | str,
    epaisseur: float = 1.1,
    rayon: float = 3.0,
) -> None:
    """Trace un encadrement fin, comme les filets peints à la main."""
    painter.setPen(QPen(QColor(couleur), epaisseur))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawRoundedRect(QRectF(x1, y1, x2 - x1, y2 - y1), rayon, rayon)


def _trait(
    painter: QPainter, couleur: QColor | str, epaisseur: float, *points: tuple
) -> None:
    """Trace une ligne brisée aux extrémités rondes."""
    painter.setPen(
        QPen(
            QColor(couleur),
            epaisseur,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
            Qt.PenJoinStyle.RoundJoin,
        )
    )
    painter.drawPolyline(QPolygonF([QPointF(x, y) for x, y in points]))


def _ombre_au_sol(painter: QPainter, x1: float, x2: float) -> None:
    """Ombre portée sur la voie, estompée aux deux bouts."""
    sombre, claire = QColor(10, 12, 15, 95), QColor(10, 12, 15, 0)
    etapes = ((0.0, claire), (0.06, sombre), (0.94, sombre), (1.0, claire))
    _bloc(painter, x1, RAIL - 6.0, x2, RAIL + 5.0, _horizontal(x1, x2, *etapes))


def _tampon(painter: QPainter, x: float, sens: int, couleur: QColor) -> None:
    """Tampon dont le plateau touche l'abscisse `x` ; `sens` : 1 vers la droite."""
    fut = sorted((x - sens * 11.0, x - sens * 2.0))
    tige = sorted((x - sens * 6.0, x - sens * 2.0))
    plateau = sorted((x - sens * 2.8, x))

    _bloc(
        painter,
        fut[0],
        TAMPONS - 3.6,
        fut[1] - (4.0 if sens > 0 else 0.0),
        TAMPONS + 3.6,
        _cylindre(TAMPONS - 3.6, TAMPONS + 3.6, couleur),
        1.0,
    )
    acier = _cylindre(TAMPONS - 2.2, TAMPONS + 2.2, "#9AA3A9")
    _bloc(painter, tige[0], TAMPONS - 2.2, tige[1], TAMPONS + 2.2, acier)
    _bloc(
        painter,
        plateau[0],
        TAMPONS - 6.6,
        plateau[1],
        TAMPONS + 6.6,
        _cylindre(TAMPONS - 6.6, TAMPONS + 6.6, "#7C858B"),
        1.3,
    )


# 2 -- Classe de roue de train -------------------------------------------------


class RoueTrain:
    """
    Roue ferroviaire à rayons, avec son bandage d'acier.

    Le fond reste visible entre les rayons. Une roue motrice porte en plus un
    contrepoids, placé à l'opposé du bouton de manivelle.

    Seuls les rayons et le contrepoids tournent à l'œil : le reste, dessiné
    par-dessus avec `peindre_bandage`, peut être gardé en image.
    """

    def __init__(
        self,
        rayon: float,
        couleur: QColor | str = "#353B40",
        nb_rayons: int = 10,
        contrepoids: bool = False,
    ):
        self.rayon = rayon
        self.couleur = _qcolor(couleur)
        self.nb_rayons = nb_rayons

        interieur = rayon * 0.80
        self._bandage = self._anneau(rayon, rayon * 0.88)

        self._jante = self._anneau(rayon * 0.89, interieur)

        self._rayons = QPainterPath()
        self._rayons.setFillRule(Qt.FillRule.WindingFill)

        for i in range(nb_rayons):
            angle = 2 * math.pi * i / nb_rayons
            c, s = math.cos(angle), math.sin(angle)
            pied, tete = rayon * 0.075, rayon * 0.050
            self._rayons.addPolygon(
                QPolygonF(
                    [
                        QPointF(-s * pied, c * pied),
                        QPointF(
                            c * rayon * 0.84 - s * tete, s * rayon * 0.84 + c * tete
                        ),
                        QPointF(
                            c * rayon * 0.84 + s * tete, s * rayon * 0.84 - c * tete
                        ),
                        QPointF(s * pied, -c * pied),
                    ]
                )
            )

        self._contrepoids = None
        if contrepoids:
            cercle = QRectF(-interieur, -interieur, 2 * interieur, 2 * interieur)
            self._contrepoids = QPainterPath()
            self._contrepoids.arcMoveTo(cercle, 128.0)
            self._contrepoids.arcTo(cercle, 128.0, 104.0)
            self._contrepoids.closeSubpath()

    @staticmethod
    def _anneau(exterieur: float, interieur: float) -> QPainterPath:
        """Couronne centrée sur l'origine."""
        disque, trou = QPainterPath(), QPainterPath()
        disque.addEllipse(QPointF(0.0, 0.0), exterieur, exterieur)
        trou.addEllipse(QPointF(0.0, 0.0), interieur, interieur)
        return disque.subtracted(trou)

    def peindre_rayons(
        self, painter: QPainter, x: float, tours: float, tours_par_image: float = 0.0
    ) -> None:
        """
        Dessine la partie tournante de la roue posée sur le rail en `x`.

        À vive allure, les rayons se fondent en un disque flou. Restés nets, ils
        sembleraient tourner à l'envers, comme les roues de diligence au cinéma.
        """
        r = self.rayon

        # Part de l'écart entre deux rayons parcourue d'une image à l'autre
        flou = (abs(tours_par_image) * self.nb_rayons - 0.15) / 0.30
        flou = max(0.0, min(1.0, flou))

        painter.save()
        painter.translate(x, RAIL - r)
        painter.setPen(Qt.PenStyle.NoPen)

        if flou > 0:
            painter.setBrush(_qcolor(self.couleur, round(185 * flou)))
            painter.drawEllipse(QPointF(0.0, 0.0), r * 0.85, r * 0.85)

        painter.rotate((tours % 1.0) * 360.0)
        if flou < 1:
            painter.setBrush(_qcolor(self.couleur, round(255 * (1 - flou))))
            painter.drawPath(self._rayons)
        if self._contrepoids is not None:
            painter.setBrush(_eclaircir(self.couleur, 0.07))
            painter.drawPath(self._contrepoids)

        painter.restore()

    def peindre_bandage(self, painter: QPainter, x: float) -> None:
        """Dessine la jante, le bandage, le moyeu et l'ombre de la caisse."""
        r = self.rayon

        painter.save()
        painter.translate(x, RAIL - r)
        painter.setPen(Qt.PenStyle.NoPen)

        painter.setBrush(self.couleur)
        painter.drawPath(self._jante)
        painter.setBrush(
            _vertical(-r, r, (0.0, "#D5DBDF"), (0.45, "#8F989E"), (1.0, "#5C646A"))
        )
        painter.drawPath(self._bandage)

        painter.setBrush(_eclaircir(self.couleur, 0.16))
        painter.drawEllipse(QPointF(0.0, 0.0), r * 0.23, r * 0.23)
        painter.setBrush(QColor("#A9B1B6"))
        painter.drawEllipse(QPointF(-r * 0.02, -r * 0.03), r * 0.10, r * 0.10)

        # Ombre de la caisse sur le haut de la roue
        painter.setBrush(
            _vertical(
                -r, r, (0.0, QColor(8, 10, 14, 150)), (0.75, QColor(8, 10, 14, 0))
            )
        )
        painter.drawEllipse(QPointF(0.0, 0.0), r, r)

        painter.restore()


# 3 -- Classe de voiture ancienne ----------------------------------------------


class VoitureRegionale:
    """
    Voiture voyageurs ancienne, à lanterneau et bogies.

    Style :
        - caisse vernie, bandeau clair à hauteur des fenêtres ;
        - châssis de fenêtres en bois, rideaux et lampes de table ;
        - filets dorés ;
        - toit à lanterneau.

    Toutes les méthodes de dessin utilisent le repère du train.
    """

    def __init__(
        self,
        nb_fenetres: int = 4,
        fenetres_allumees: list[bool] | None = None,
        couleur_caisse: QColor | str = "#7A2032",
        couleur_bandeau: QColor | str = "#E6DDCF",
        couleur_toit: QColor | str = "#58636B",
        couleur_bas: QColor | str = "#2A3035",
        couleur_bois: QColor | str = "#8A6445",
        couleur_filet: QColor | str = "#C9A86A",
        couleur_portes: QColor | str | None = None,
    ):
        self.nb_fenetres = max(1, nb_fenetres)
        self.couleur_caisse = _qcolor(couleur_caisse)
        self.couleur_bandeau = _qcolor(couleur_bandeau)
        self.couleur_toit = _qcolor(couleur_toit)
        self.couleur_bas = _qcolor(couleur_bas)
        self.couleur_bois = _qcolor(couleur_bois)
        self.couleur_filet = _qcolor(couleur_filet)
        self.couleur_portes = _qcolor(couleur_portes or couleur_caisse)

        self.definir_fenetres_allumees(fenetres_allumees or [])

        self.roue = RoueTrain(RAYON_ROUE, _eclaircir(self.couleur_bas, 0.06))

    def definir_fenetres_allumees(self, fenetres_allumees: list[bool]) -> None:
        """Met à jour l'état allumé / éteint des fenêtres."""
        valeurs = list(fenetres_allumees)[: self.nb_fenetres]
        self.fenetres_allumees = valeurs + [False] * (self.nb_fenetres - len(valeurs))

    def largeur_recommandee(self) -> float:
        """Longueur de la voiture, tampons compris."""
        return 210.0 + self.nb_fenetres * 54.0

    def _centres_bogies(self) -> tuple[float, float]:
        """Abscisses des deux bogies, symétriques."""
        return 78.0, self.largeur_recommandee() - 78.0

    def _centres_roues(self) -> list[float]:
        """Abscisses des quatre roues visibles."""
        return [x + dx for x in self._centres_bogies() for dx in (-30.0, 30.0)]

    # --------------------------------------------------------------------------
    # Parties mobiles
    # --------------------------------------------------------------------------

    def peindre_roues(
        self, painter: QPainter, tours: float, tours_par_image: float = 0.0
    ) -> None:
        """Dessine les rayons, que les bogies recouvrent ensuite."""
        for x in self._centres_roues():
            self.roue.peindre_rayons(painter, x, tours, tours_par_image)

    # --------------------------------------------------------------------------
    # Châssis
    # --------------------------------------------------------------------------

    def _peindre_bogie(self, painter: QPainter, x: float) -> None:
        """Flanc d'un bogie : longeron, boîtes d'essieu et ressort à lames."""
        clair = _eclaircir(self.couleur_bas, 0.20)

        flanc = QPolygonF(
            [
                QPointF(x + dx, y)
                for dx, y in (
                    (-42, 112),
                    (42, 112),
                    (42, 116),
                    (20, 118),
                    (13, 125),
                    (-13, 125),
                    (-20, 118),
                    (-42, 116),
                )
            ]
        )
        painter.setPen(QPen(_assombrir(self.couleur_bas, 0.35), 0.8))
        painter.setBrush(_vertical(112, 125, (0.0, clair), (1.0, self.couleur_bas)))
        painter.drawPolygon(flanc)

        # Ressort à lames, au centre
        for i, demi in enumerate((11.0, 8.0, 5.0)):
            _trait(
                painter,
                _eclaircir(self.couleur_bas, 0.38),
                1.3,
                (x - demi, 115.0 + i * 2.2),
                (x + demi, 115.0 + i * 2.2),
            )

        # Boîtes d'essieu, dans l'axe exact des roues
        for xe in (x - 30.0, x + 30.0):
            _bloc(
                painter,
                xe - 5.0,
                114.0,
                xe + 5.0,
                125.0,
                _vertical(
                    114,
                    125,
                    (0.0, _eclaircir(self.couleur_bas, 0.32)),
                    (1.0, self.couleur_bas),
                ),
                1.8,
            )
            _bloc(painter, xe - 2.4, 117.5, xe + 2.4, 122.0, self.couleur_filet, 1.2)

    def _peindre_chassis(self, painter: QPainter) -> None:
        """Longeron, tirants, coffres, marchepieds et tampons."""
        largeur = self.largeur_recommandee()
        milieu = largeur / 2
        gauche, droite = self._centres_bogies()
        clair = _eclaircir(self.couleur_bas, 0.24)

        # Tirants qui raidissent le châssis entre les bogies
        _trait(
            painter,
            _eclaircir(self.couleur_bas, 0.12),
            1.6,
            (gauche + 46, 110),
            (milieu - 44, 121),
            (milieu + 44, 121),
            (droite - 46, 110),
        )
        for x in (milieu - 44, milieu + 44):
            _bloc(painter, x - 1.4, 109, x + 1.4, 122, clair)

        # Coffre à batteries et réservoir d'air
        _bloc(painter, milieu - 34, 109, milieu + 4, 119, _tole(109, 119, clair), 1.4)
        for x in (milieu - 25, milieu - 15, milieu - 5):
            _trait(painter, self.couleur_bas, 1.0, (x, 111), (x, 117))
        _bloc(
            painter, milieu + 10, 110, milieu + 36, 119, _cylindre(110, 119, clair), 4.0
        )

        # Longeron
        _bloc(
            painter,
            9,
            103.5,
            largeur - 9,
            110.5,
            _vertical(
                103.5,
                110.5,
                (0.0, clair),
                (0.4, self.couleur_bas),
                (1.0, _assombrir(self.couleur_bas, 0.4)),
            ),
            1.0,
        )

        # Marchepieds sous les portes
        for x in (31.0, largeur - 31.0):
            for y, demi in ((114.0, 10.0), (122.5, 11.0)):
                _bloc(painter, x - demi, y, x + demi, y + 2.2, self.couleur_bois, 0.6)
            for cote in (-9.0, 9.0):
                _trait(painter, clair, 1.2, (x + cote, 110), (x + cote, 123))

        _tampon(painter, 0.0, -1, clair)
        _tampon(painter, largeur, 1, clair)

    # --------------------------------------------------------------------------
    # Caisse
    # --------------------------------------------------------------------------

    def _peindre_toit(self, painter: QPainter) -> None:
        """Toit bombé et lanterneau vitré."""
        largeur = self.largeur_recommandee()
        teintes = (
            (0.0, _eclaircir(self.couleur_toit, 0.36)),
            (0.35, _eclaircir(self.couleur_toit, 0.10)),
            (1.0, _assombrir(self.couleur_toit, 0.30)),
        )

        # Aérateurs
        for i in range(self.nb_fenetres):
            x = 60 + (largeur - 120) * (i + 0.5) / self.nb_fenetres
            _bloc(painter, x - 2, 10, x + 2, 15, self.couleur_toit)
            _bloc(
                painter,
                x - 6,
                8,
                x + 6,
                11.5,
                _cylindre(8, 11.5, self.couleur_toit),
                1.7,
            )

        # Lanterneau
        _bloc(painter, 32, 13, largeur - 32, 28, _vertical(13, 27, *teintes), 5.0)
        x = 44.0
        while x + 14 <= largeur - 44:
            _bloc(painter, x, 18.5, x + 12, 22.5, QColor("#2D383F"), 1.0)
            _bloc(painter, x + 1, 19.2, x + 11, 20.4, QColor(190, 214, 224, 150), 0.5)
            x += (largeur - 88 + 2) / max(1, int((largeur - 88) // 17))

        # Versants
        toit = QPainterPath(QPointF(5, 38))
        toit.cubicTo(QPointF(7, 28), QPointF(18, 24), QPointF(34, 24))
        toit.lineTo(largeur - 34, 24)
        toit.cubicTo(
            QPointF(largeur - 18, 24),
            QPointF(largeur - 7, 28),
            QPointF(largeur - 5, 38),
        )
        toit.closeSubpath()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(_vertical(24, 38, *teintes))
        painter.drawPath(toit)

        # Corniche
        _bloc(
            painter,
            5,
            36.6,
            largeur - 5,
            39.6,
            _assombrir(self.couleur_toit, 0.42),
            1.2,
        )
        _trait(painter, self.couleur_filet, 0.9, (8, 40.2), (largeur - 8, 40.2))

    def _peindre_fenetre(
        self, painter: QPainter, x1: float, x2: float, allumee: bool
    ) -> None:
        """Fenêtre à châssis de bois, avec imposte, rideaux et lampe de table."""
        y1, y2 = 47.0, 75.0
        milieu = (x1 + x2) / 2

        if allumee:
            halo = QRadialGradient(QPointF(milieu, 61), (x2 - x1) * 0.72)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(
                _etapes(
                    halo,
                    (
                        (0.0, QColor(255, 214, 130, 120)),
                        (1.0, QColor(255, 206, 120, 0)),
                    ),
                )
            )
            painter.drawEllipse(QPointF(milieu, 61), (x2 - x1) * 0.72, 27.0)

        # Châssis
        _bloc(
            painter,
            x1 - 2.6,
            y1 - 2.6,
            x2 + 2.6,
            y2 + 2.6,
            _tole(y1 - 3, y2 + 3, self.couleur_bois),
            4.0,
        )

        vitre = QPainterPath()
        vitre.addRoundedRect(QRectF(x1, y1, x2 - x1, y2 - y1), 2.4, 2.4)

        painter.save()
        painter.setClipPath(vitre, Qt.ClipOperation.IntersectClip)

        # Intérieur
        if allumee:
            fond = _vertical(
                y1, y2, (0.0, "#FFF0C2"), (0.55, "#FBCB73"), (1.0, "#D98F3F")
            )
        else:
            fond = _vertical(
                y1, y2, (0.0, "#8FAAB6"), (0.45, "#4C626D"), (1.0, "#2B3A43")
            )
        _bloc(painter, x1, y1, x2, y2, fond)

        # Dossiers des banquettes
        dossier = _qcolor(_assombrir(self.couleur_caisse, 0.35), 200)
        for x in (x1 + (x2 - x1) * 0.27, x2 - (x2 - x1) * 0.27):
            _bloc(painter, x - 4.5, y2 - 12, x + 4.5, y2 + 4, dossier, 3.0)

        # Lampe de table
        _bloc(painter, milieu - 0.7, y2 - 7, milieu + 0.7, y2, self.couleur_filet)
        abat_jour = QPolygonF(
            [
                QPointF(milieu - 2.2, y2 - 12.5),
                QPointF(milieu + 2.2, y2 - 12.5),
                QPointF(milieu + 4.4, y2 - 6.5),
                QPointF(milieu - 4.4, y2 - 6.5),
            ]
        )
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#FFF6D8" if allumee else "#C98C5A"))
        painter.drawPolygon(abat_jour)

        # Rideaux relevés de chaque côté
        tissu = _melanger(
            self.couleur_bandeau, "#E9B45E" if allumee else "#8E9AA0", 0.35
        )
        for bord, sens in ((x1, 1), (x2, -1)):
            rideau = QPainterPath(QPointF(bord, y1))
            rideau.lineTo(bord + sens * 11, y1)
            rideau.quadTo(bord + sens * 9.5, y1 + 13, bord + sens * 3.5, y1 + 17)
            rideau.lineTo(bord + sens * 5.0, y2)
            rideau.lineTo(bord, y2)
            rideau.closeSubpath()
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(tissu)
            painter.drawPath(rideau)
            _trait(
                painter,
                self.couleur_filet,
                1.1,
                (bord, y1 + 17),
                (bord + sens * 4, y1 + 17),
            )

        # Reflets du ciel
        if not allumee:
            for dx, epaisseur in ((0.0, 9.0), (13.0, 3.5)):
                x = x1 + (x2 - x1) * 0.42 + dx
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor(255, 255, 255, 46))
                painter.drawPolygon(
                    QPolygonF(
                        [
                            QPointF(x + 10, y1),
                            QPointF(x + 10 + epaisseur, y1),
                            QPointF(x - 8 + epaisseur, y2),
                            QPointF(x - 8, y2),
                        ]
                    )
                )

        painter.restore()

        # Imposte et bord intérieur
        _trait(painter, self.couleur_bois, 1.8, (x1, y1 + 6.5), (x2, y1 + 6.5))
        _filet(painter, x1, y1, x2, y2, _assombrir(self.couleur_bois, 0.55), 0.8, 2.4)

    def _peindre_porte(self, painter: QPainter, x: float) -> None:
        """Porte à vitre cintrée, avec sa poignée et ses mains courantes."""
        couleur = self.couleur_portes

        _bloc(painter, x - 13, 43, x + 13, 104, _assombrir(couleur, 0.45), 3.0)
        _bloc(
            painter,
            x - 11.8,
            44.2,
            x + 11.8,
            103.4,
            _tole(44, 103, _eclaircir(couleur, 0.05)),
            2.4,
        )

        # Vitre
        _bloc(
            painter, x - 8.4, 47.6, x + 8.4, 74.4, _tole(47, 75, self.couleur_bois), 7.0
        )
        _bloc(
            painter,
            x - 6,
            50,
            x + 6,
            72,
            _vertical(50, 72, (0.0, "#B9D0DA"), (0.5, "#6F8A97"), (1.0, "#465C68")),
            5.0,
        )
        _filet(painter, x - 7.6, 80, x + 7.6, 99, self.couleur_filet, 1.0, 2.0)

        # Poignée et mains courantes
        _trait(
            painter,
            _eclaircir(self.couleur_filet, 0.25),
            1.8,
            (x + 6.5, 77),
            (x + 9.5, 77),
        )
        for bord in (x - 16.2, x + 16.2):
            _trait(
                painter,
                _assombrir(self.couleur_filet, 0.35),
                2.0,
                (bord + 0.5, 60),
                (bord + 0.5, 95),
            )
            _trait(
                painter,
                _eclaircir(self.couleur_filet, 0.20),
                1.4,
                (bord, 60),
                (bord, 95),
            )

    def peindre_caisse(self, painter: QPainter) -> None:
        """Dessine toute la voiture, sauf les rayons des roues."""
        largeur = self.largeur_recommandee()

        for x in self._centres_roues():
            self.roue.peindre_bandage(painter, x)
        _ombre_au_sol(painter, 12, largeur - 12)
        for x in self._centres_bogies():
            self._peindre_bogie(painter, x)
        self._peindre_chassis(painter)

        # Caisse
        painter.setPen(QPen(_assombrir(self.couleur_caisse, 0.50), 1.0))
        painter.setBrush(_tole(38, 105, self.couleur_caisse))
        painter.drawRoundedRect(QRectF(10, 38, largeur - 20, 67), 3.0, 3.0)

        # Bandeau clair, à hauteur des fenêtres
        _bloc(
            painter, 10.5, 43, largeur - 10.5, 79, _tole(43, 79, self.couleur_bandeau)
        )
        for y in (43.0, 79.0):
            _trait(painter, self.couleur_filet, 1.2, (11, y), (largeur - 11, y))

        # Fenêtres, et panneau à filet doré sous chacune
        debut, pas = 60.0, (largeur - 120.0) / self.nb_fenetres
        for i, allumee in enumerate(self.fenetres_allumees):
            x = debut + i * pas
            self._peindre_fenetre(painter, x + 8, x + pas - 8, allumee)
            _filet(painter, x + 6, 84, x + pas - 6, 99, self.couleur_filet, 1.0, 2.5)

        for x in (31.0, largeur - 31.0):
            self._peindre_porte(painter, x)

        # Vernis : reflet le long de la tôle
        _bloc(painter, 12, 81, largeur - 12, 83, QColor(255, 255, 255, 38), 1.0)

        self._peindre_toit(painter)


# 4 -- Classe de locomotive à vapeur -------------------------------------------


class MotriceRegionale:
    """
    Petite locomotive-tender à vapeur, tournée vers la droite.

    De gauche à droite : soute à charbon, abri, caisses à eau de part et
    d'autre de la chaudière, dômes, boîte à fumée et cheminée. Trois essieux
    moteurs reliés par des bielles, et un petit essieu porteur à chaque bout.

    Toutes les méthodes de dessin utilisent le repère du train.
    """

    RAYON_MOTRICE = 21.5
    RAYON_PORTEUSE = 13.0
    X_MOTRICES = (84.0, 133.0, 182.0)
    X_PORTEUSES = (42.0, 232.0)

    # Ouverture de la cheminée
    CHEMINEE = (234.5, 11.0)

    # Embiellage
    MANIVELLE = 9.0
    LONGUEUR_BIELLE = 70.0
    Y_CYLINDRE = 107.0

    def __init__(
        self,
        couleur_caisse: QColor | str = "#7A2032",
        couleur_bandeau: QColor | str = "#E6DDCF",
        couleur_toit: QColor | str = "#58636B",
        couleur_bas: QColor | str = "#2A3035",
        couleur_bois: QColor | str = "#8A6445",
        couleur_filet: QColor | str = "#C9A86A",
        cabine_allumee: bool = False,
    ):
        self.couleur_caisse = _qcolor(couleur_caisse)
        self.couleur_bandeau = _qcolor(couleur_bandeau)
        self.couleur_toit = _qcolor(couleur_toit)
        self.couleur_bas = _qcolor(couleur_bas)
        self.couleur_bois = _qcolor(couleur_bois)
        self.couleur_filet = _qcolor(couleur_filet)
        self.cabine_allumee = cabine_allumee

        # Le laiton poli est plus chaud et plus vif que les filets peints.
        self.couleur_laiton = _melanger(self.couleur_filet, "#E0A62E", 0.45)

        rouge = _melanger(self.couleur_caisse, "#B03A3A", 0.25)
        self.roue_motrice = RoueTrain(
            self.RAYON_MOTRICE, rouge, nb_rayons=14, contrepoids=True
        )
        self.roue_porteuse = RoueTrain(self.RAYON_PORTEUSE, rouge, nb_rayons=9)

    def largeur_recommandee(self) -> float:
        """Longueur de la locomotive, tampons compris."""
        return 275.0

    def _roues(self) -> list[tuple[RoueTrain, float]]:
        """Toutes les roues, avec leur abscisse."""
        return [(self.roue_porteuse, x) for x in self.X_PORTEUSES] + [
            (self.roue_motrice, x) for x in self.X_MOTRICES
        ]

    # --------------------------------------------------------------------------
    # Parties mobiles
    # --------------------------------------------------------------------------

    def peindre_roues(
        self, painter: QPainter, tours: float, tours_par_image: float = 0.0
    ) -> None:
        """
        Dessine le fond du châssis, puis les rayons des roues.

        `tours` est compté pour les roues de la voiture. Une roue plus grande
        tourne plus lentement : toutes roulent ainsi sans glisser.
        """
        _bloc(painter, 20, 90, 256, 114, _assombrir(self.couleur_bas, 0.35))

        for roue, x in self._roues():
            rapport = RAYON_ROUE / roue.rayon
            roue.peindre_rayons(painter, x, tours * rapport, tours_par_image * rapport)

    def peindre_bielles(self, painter: QPainter, tours: float) -> None:
        """Dessine l'embiellage, devant les roues et la caisse."""
        angle = 2 * math.pi * tours * RAYON_ROUE / self.RAYON_MOTRICE
        dx = self.MANIVELLE * math.cos(angle)
        y = RAIL - self.RAYON_MOTRICE + self.MANIVELLE * math.sin(angle)

        boutons = [(x + dx, y) for x in self.X_MOTRICES]

        # La crosse coulisse dans l'axe du cylindre.
        crosse = boutons[1][0] + math.sqrt(
            self.LONGUEUR_BIELLE**2 - (self.Y_CYLINDRE - y) ** 2
        )

        ombre, acier, clair = "#4E565C", "#AEB6BB", "#E4E9EC"

        # Tige de piston et crosse
        _trait(painter, clair, 2.2, (crosse, self.Y_CYLINDRE), (219, self.Y_CYLINDRE))
        _bloc(
            painter,
            crosse - 5,
            self.Y_CYLINDRE - 5,
            crosse + 5,
            self.Y_CYLINDRE + 5,
            _vertical(
                self.Y_CYLINDRE - 5, self.Y_CYLINDRE + 5, (0.0, clair), (1.0, "#7F888E")
            ),
            1.4,
        )

        # Bielle d'accouplement, puis bielle motrice
        for points, epaisseur in (
            (boutons, 4.4),
            ([boutons[1], (crosse, self.Y_CYLINDRE)], 3.6),
        ):
            _trait(painter, ombre, epaisseur + 1.2, *points)
            _trait(painter, acier, epaisseur, *points)
            _trait(painter, clair, 1.1, *((px, py - 1.0) for px, py in points))

        painter.setPen(QPen(QColor(ombre), 0.8))
        for x, yb in boutons:
            painter.setBrush(QColor(clair))
            painter.drawEllipse(QPointF(x, yb), 3.6, 3.6)
            painter.setBrush(self.couleur_laiton)
            painter.drawEllipse(QPointF(x, yb), 1.7, 1.7)

    # --------------------------------------------------------------------------
    # Chaudière
    # --------------------------------------------------------------------------

    def _peindre_domes(self, painter: QPainter) -> None:
        """Soupapes, sifflet, dôme de vapeur, sablière et cheminée."""
        laiton = self.couleur_laiton

        # Soupapes et sifflet
        for x in (111.0, 118.0):
            _bloc(
                painter,
                x - 2.2,
                30,
                x + 2.2,
                44,
                _colonne(x - 2.2, x + 2.2, laiton),
                1.2,
            )
        _bloc(painter, 101.2, 27, 104.4, 44, _colonne(101, 104.5, laiton), 1.4)
        _trait(painter, laiton, 1.3, (99.5, 32), (106, 32))

        # Dôme de vapeur en laiton, puis sablière peinte
        for x, demi, haut, couleur in (
            (150.0, 11.5, 21.0, laiton),
            (194.0, 8.5, 27.0, self.couleur_caisse),
        ):
            dome = QPainterPath(QPointF(x - demi - 2.5, 45))
            dome.quadTo(x - demi, 43, x - demi, 38)
            dome.lineTo(x - demi, haut + demi * 0.8)
            dome.cubicTo(
                QPointF(x - demi, haut - 1.5),
                QPointF(x + demi, haut - 1.5),
                QPointF(x + demi, haut + demi * 0.8),
            )
            dome.lineTo(x + demi, 38)
            dome.quadTo(x + demi, 43, x + demi + 2.5, 45)
            dome.closeSubpath()
            painter.setPen(QPen(_assombrir(couleur, 0.55), 0.8))
            painter.setBrush(_colonne(x - demi, x + demi, couleur))
            painter.drawPath(dome)
        _trait(painter, laiton, 1.8, (185.8, 37), (202.2, 37))

        # Cheminée évasée, coiffée de laiton
        noir = _eclaircir(self.couleur_bas, 0.05)
        fut = QPainterPath(QPointF(222, 43))
        fut.quadTo(227.5, 39, 227.5, 33)
        fut.lineTo(226, 15)
        fut.lineTo(243, 15)
        fut.lineTo(241.5, 33)
        fut.quadTo(241.5, 39, 247, 43)
        fut.closeSubpath()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(_colonne(226, 243, noir))
        painter.drawPath(fut)
        _bloc(painter, 224, 11, 245, 16.5, _colonne(224, 245, laiton), 2.4)
        _bloc(
            painter,
            225.5,
            9.5,
            243.5,
            12,
            _colonne(225, 244, _assombrir(laiton, 0.3)),
            1.2,
        )

    def _peindre_chaudiere(self, painter: QPainter) -> None:
        """Corps cylindrique, boîte à fumée et caisse à eau latérale."""
        noir = _eclaircir(self.couleur_bas, 0.03)

        _bloc(painter, 88, 41, 222, 90, _cylindre(41, 90, self.couleur_caisse))
        for x in (176.0, 212.0):
            _bloc(
                painter, x, 40.6, x + 2.6, 90, _cylindre(40.6, 90, self.couleur_laiton)
            )

        # Selle, boîte à fumée et porte bombée
        _bloc(painter, 220, 84, 248, 100, _assombrir(noir, 0.25))
        porte = QPainterPath(QPointF(249, 44))
        porte.cubicTo(QPointF(257, 50), QPointF(257, 79), QPointF(249, 85))
        porte.closeSubpath()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(_cylindre(42, 87, _eclaircir(noir, 0.10)))
        painter.drawPath(porte)
        _bloc(painter, 216, 38.8, 250, 90, _cylindre(38.8, 90, noir), 1.6)
        _bloc(
            painter,
            247,
            39.6,
            249.6,
            89,
            _cylindre(39.6, 89, _eclaircir(noir, 0.22)),
            1.0,
        )
        _trait(painter, self.couleur_laiton, 2.0, (255.6, 60), (255.6, 69))

        # Main courante
        _trait(painter, "#C9D0D4", 1.4, (176, 56), (246, 56))
        for x in (184.0, 208.0, 240.0):
            _bloc(painter, x - 1.3, 54.4, x + 1.3, 58.2, self.couleur_laiton, 1.0)

        # Caisse à eau
        painter.setPen(QPen(_assombrir(self.couleur_caisse, 0.55), 0.9))
        painter.setBrush(_tole(59, 89, self.couleur_caisse))
        painter.drawRoundedRect(QRectF(90, 59, 82, 30), 3.0, 3.0)
        _bloc(painter, 92, 60.4, 170, 62.2, QColor(255, 255, 255, 60), 0.9)
        _filet(painter, 95, 65, 167, 84.5, self.couleur_filet, 1.1, 3.0)
        _bloc(painter, 124, 56.4, 136, 60, _colonne(124, 136, self.couleur_laiton), 1.0)

        # Plaque de laiton
        _bloc(painter, 113, 69.5, 149, 80, _assombrir(self.couleur_laiton, 0.45), 2.4)
        _bloc(
            painter, 114.2, 70.6, 147.8, 78.9, _tole(70, 79, self.couleur_laiton), 1.8
        )
        for x1, x2 in ((118, 126), (128.5, 133.5), (136, 144)):
            _trait(
                painter,
                _assombrir(self.couleur_caisse, 0.2),
                1.9,
                (x1, 74.8),
                (x2, 74.8),
            )

    # --------------------------------------------------------------------------
    # Abri
    # --------------------------------------------------------------------------

    def _peindre_abri(self, painter: QPainter) -> None:
        """Soute à charbon et abri du mécanicien."""
        bord = QPen(_assombrir(self.couleur_caisse, 0.55), 0.9)

        # Charbon
        charbon = QPolygonF(
            [
                QPointF(x, y)
                for x, y in (
                    (15, 60),
                    (17, 53),
                    (21, 50),
                    (24, 51.5),
                    (28, 47),
                    (33, 48.5),
                    (38, 46),
                    (38, 60),
                )
            ]
        )
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#1B1E21"))
        painter.drawPolygon(charbon)
        for x, y in ((20, 53.5), (26, 52.5), (31, 51), (35, 54), (23, 57)):
            _bloc(painter, x - 1.5, y - 1.0, x + 1.5, y + 0.8, QColor("#4A5157"), 0.7)

        # Tôles : la soute est plus basse que l'abri.
        tole = QPainterPath(QPointF(13, 89))
        tole.lineTo(13, 58)
        tole.lineTo(34, 58)
        tole.quadTo(38, 58, 38, 53)
        tole.lineTo(38, 34)
        tole.lineTo(92, 34)
        tole.lineTo(92, 89)
        tole.closeSubpath()
        painter.setPen(bord)
        painter.setBrush(_tole(34, 89, self.couleur_caisse))
        painter.drawPath(tole)
        _filet(painter, 17, 65, 88, 84.5, self.couleur_filet, 1.1, 3.0)
        _trait(painter, self.couleur_laiton, 1.6, (13.5, 58), (33.5, 58))

        # Deux baies à châssis de bois
        if self.cabine_allumee:
            fond = _vertical(41, 59, (0.0, "#FFEDB8"), (1.0, "#E59C48"))
        else:
            fond = _vertical(
                41, 59, (0.0, "#9DB7C2"), (0.5, "#556C78"), (1.0, "#33434C")
            )

        for x1, x2 in ((44.0, 61.0), (68.0, 85.0)):
            _bloc(
                painter,
                x1 - 2.4,
                38.6,
                x2 + 2.4,
                61.4,
                _tole(38, 62, self.couleur_bois),
                5.0,
            )
            _bloc(painter, x1, 41, x2, 59, fond, 3.4)

        # Mécanicien à la fenêtre avant
        painter.save()
        baie = QPainterPath()
        baie.addRoundedRect(QRectF(68, 41, 17, 18), 3.4, 3.4)
        painter.setClipPath(baie, Qt.ClipOperation.IntersectClip)
        _bloc(painter, 71, 53.5, 84, 64, QColor("#2F4C6B"), 4.0)
        painter.setBrush(QColor("#E3B694"))
        painter.drawEllipse(QPointF(77.8, 50), 3.7, 4.2)
        _bloc(painter, 73.6, 44.2, 81.6, 48.4, QColor("#20272D"), 1.8)
        _bloc(painter, 79, 47, 84, 48.6, QColor("#20272D"), 0.7)
        painter.restore()

        # Reflet dans la vitre arrière
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(255, 255, 255, 60))
        painter.drawPolygon(
            QPolygonF(
                [QPointF(55, 41), QPointF(59, 41), QPointF(51, 59), QPointF(47, 59)]
            )
        )

        # Toit bombé débordant
        toit = QPainterPath(QPointF(30, 36.5))
        toit.cubicTo(QPointF(34, 24), QPointF(96, 24), QPointF(100, 36.5))
        toit.quadTo(100, 38, 98, 38)
        toit.lineTo(32, 38)
        toit.quadTo(30, 38, 30, 36.5)
        painter.setBrush(
            _vertical(
                26,
                38,
                (0.0, _eclaircir(self.couleur_toit, 0.36)),
                (0.45, self.couleur_toit),
                (1.0, _assombrir(self.couleur_toit, 0.40)),
            )
        )
        painter.drawPath(toit)
        _bloc(painter, 57, 22.5, 73, 27.5, _cylindre(22, 28, self.couleur_toit), 1.8)

    # --------------------------------------------------------------------------
    # Châssis
    # --------------------------------------------------------------------------

    def _peindre_chassis(self, painter: QPainter) -> None:
        """Tablier, cylindre, glissières, traverses et tampons."""
        clair = _eclaircir(self.couleur_bas, 0.24)
        y = self.Y_CYLINDRE

        # Conduite de vapeur, glissières puis cylindre
        _bloc(painter, 226, 90, 234, 101, _colonne(226, 234, clair))
        for dy in (-6.6, 6.6):
            _trait(painter, "#8D969C", 1.8, (190, y + dy), (219, y + dy))
        _bloc(painter, 187.6, y - 8.5, 190.6, y + 8.5, clair, 1.0)

        _bloc(
            painter,
            219,
            y - 9,
            251,
            y + 9,
            _cylindre(y - 9, y + 9, self.couleur_caisse),
            2.0,
        )
        for x in (218.0, 248.6):
            _bloc(
                painter,
                x,
                y - 10,
                x + 3.6,
                y + 10,
                _cylindre(y - 10, y + 10, self.couleur_laiton),
                1.2,
            )

        # Tablier
        _bloc(
            painter,
            11,
            88,
            262,
            93,
            _vertical(
                88,
                93,
                (0.0, clair),
                (0.4, self.couleur_bas),
                (1.0, _assombrir(self.couleur_bas, 0.4)),
            ),
            1.0,
        )
        _trait(painter, self.couleur_filet, 0.9, (12, 92.4), (261, 92.4))

        # Marchepied de l'abri
        for ym in (104.0, 114.0):
            _bloc(painter, 13, ym, 25, ym + 2.2, self.couleur_bois, 0.6)
        for x in (14.5, 23.5):
            _trait(painter, clair, 1.2, (x, 93), (x, 115))

        # Traverses, tampons et chasse-pierres
        rouge = QColor("#B23A2E")
        _tampon(painter, 0.0, -1, clair)
        _tampon(painter, 275.0, 1, clair)
        _bloc(painter, 9.5, 91, 13.5, 111, _tole(91, 111, rouge), 0.8)
        _bloc(painter, 260, 88, 264.5, 112, _tole(88, 112, rouge), 0.8)
        _trait(painter, clair, 2.4, (261, 112), (258, 122), (263, 130))

        # Lanterne
        lueur = QRadialGradient(QPointF(264, 81), 13)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(
            _etapes(
                lueur,
                ((0.0, QColor(255, 238, 176, 170)), (1.0, QColor(255, 238, 176, 0))),
            )
        )
        painter.drawEllipse(QPointF(264, 81), 13, 13)
        _bloc(painter, 255.5, 86, 260.5, 88.4, self.couleur_bas)
        _bloc(painter, 253.5, 75.5, 262, 86.5, _tole(75, 87, self.couleur_laiton), 2.0)
        _bloc(painter, 256, 72.6, 259.6, 76, self.couleur_laiton, 1.0)
        _bloc(painter, 261, 76.6, 264, 85.4, QColor("#FFF6D2"), 1.4)

    def peindre_caisse(self, painter: QPainter) -> None:
        """Dessine toute la locomotive, sauf les rayons et les bielles."""
        for roue, x in self._roues():
            roue.peindre_bandage(painter, x)
        _ombre_au_sol(painter, 14, 260)

        self._peindre_domes(painter)
        self._peindre_chaudiere(painter)
        self._peindre_abri(painter)
        self._peindre_chassis(painter)


# 5 -- Classe de panache de vapeur ---------------------------------------------


@lru_cache(maxsize=None)
def _image_bouffee(modele: int, couleur: str) -> QImage:
    """Bouffée de vapeur aux bords fondus, faite de quelques volutes."""
    rng = random.Random(modele)
    volutes = [(0.0, 0.0, 40.0)]
    for i in range(6):
        angle = 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / 6
        ecart = rng.uniform(17.0, 25.0)
        volutes.append(
            (ecart * math.cos(angle), ecart * math.sin(angle), rng.uniform(22.0, 30.0))
        )

    image = QImage(112, 112, QImage.Format.Format_ARGB32_Premultiplied)
    image.fill(0)

    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.translate(56.0, 56.0)

    for x, y, rayon in volutes:
        degrade = QRadialGradient(QPointF(x, y), rayon)
        degrade.setColorAt(0.0, _qcolor(couleur, 200))
        degrade.setColorAt(0.6, _qcolor(couleur, 140))
        degrade.setColorAt(1.0, _qcolor(couleur, 0))
        painter.setBrush(degrade)
        painter.drawEllipse(QPointF(x, y), rayon, rayon)

    painter.end()
    return image


@dataclass
class Bouffee:
    """Bouffée de vapeur, à l'abscisse `x` du repère de la locomotive."""

    x: float
    age: float
    elan: float  # vitesse du train quand elle est sortie de la cheminée
    force: float
    taille: float
    phase: float
    modele: int


class PanacheVapeur:
    """
    Vapeur qui s'échappe de la cheminée.

    Les bouffées sortent au rythme des roues, puis restent sur place dans le
    paysage : c'est le train qui s'en éloigne. Le panache est dense quand la
    locomotive tire, très léger quand elle freine. À l'arrêt, un filet de vapeur
    monte tout droit.
    """

    ESPACEMENT = 22.0  # chemin parcouru entre deux bouffées
    BOUFFEES_REPOS = 5.0  # par seconde, même à l'arrêt
    FORCE_REPOS = 0.25

    # Couleur, décalage vers le haut et taille, en part du rayon de la bouffée
    COUCHES = (
        ("#93A7BC", -0.10, 1.0),
        ("#E6EDF3", 0.10, 0.88),
        ("#FFFFFF", 0.30, 0.62),
    )

    MODELES = 3
    RAPPORT_TAILLES = 1.06  # entre deux tailles d'image gardées en mémoire

    def __init__(self):
        self._rng = random.Random()
        self._images: dict[tuple, QImage] = {}
        self.vider()

    def vider(self) -> None:
        """Retire toute la vapeur."""
        self._bouffees: list[Bouffee] = []
        self._vitesse = 0.0
        self._force = self.FORCE_REPOS
        self._attente = 0.0  # part de la prochaine bouffée déjà accumulée

    @property
    def visible(self) -> bool:
        """Indique s'il reste de la vapeur dans l'air."""
        return bool(self._bouffees)

    @staticmethod
    def _duree(bouffee: Bouffee) -> float:
        """Temps que met une bouffée à se dissiper, en secondes."""
        return 0.9 + 1.0 * bouffee.force

    def animer(self, duree: float, avance: float, limite: float = 1.0) -> None:
        """
        Fait évoluer la vapeur pendant `duree` secondes.

        `avance` est le chemin fait par le train, dans son repère. `limite`
        plafonne la densité du panache, de 0 à 1 : à 0, la vapeur déjà sortie se
        dissipe sans être remplacée.
        """
        if duree <= 0:
            return

        vitesse = avance / duree
        effort = (vitesse - self._vitesse) / duree / 300.0
        effort += 0.75 if vitesse > 0 else 0.0
        effort = max(self.FORCE_REPOS, min(limite, effort))
        self._force += (effort - self._force) * min(1.0, 5.0 * duree)
        self._vitesse = vitesse

        for bouffee in self._bouffees:
            bouffee.age += duree
            bouffee.x -= avance
        self._bouffees = [b for b in self._bouffees if b.age < self._duree(b)]

        if limite <= 0:
            return

        sorties = avance / self.ESPACEMENT + self.BOUFFEES_REPOS * duree
        self._attente += sorties
        while self._attente >= 1.0:
            self._attente -= 1.0

            # Part du trajet faite depuis que cette bouffée est sortie
            part = self._attente / sorties
            self._bouffees.append(
                Bouffee(
                    x=MotriceRegionale.CHEMINEE[0] - avance * part,
                    age=duree * part,
                    elan=vitesse,
                    force=self._force,
                    taille=self._rng.uniform(0.70, 1.35),
                    phase=self._rng.uniform(0.0, 2 * math.pi),
                    modele=self._rng.randrange(self.MODELES),
                )
            )

    def peindre(self, painter: QPainter) -> None:
        """
        Dessine le panache.

        Les ombres de toutes les bouffées passent avant leurs lumières, plus
        petites et plus hautes : elles se fondent ainsi en un seul nuage.

        Les images sont posées pixel pour pixel : les redimensionner à chaque
        fois serait bien plus lent.
        """
        ratio = painter.device().devicePixelRatioF()
        repere = painter.worldTransform()
        echelle = abs(repere.m11()) * ratio

        painter.save()
        painter.resetTransform()
        painter.scale(1 / ratio, 1 / ratio)

        bouffees = [(b.modele, *self._placer(b)) for b in self._bouffees]

        for couleur, hauteur, reduction in self.COUCHES:
            for modele, x, y, rayon, opacite in bouffees:
                image = self._image(modele, couleur, 2 * rayon * reduction * echelle)
                centre = repere.map(QPointF(x, y - rayon * hauteur)) * ratio
                demi = image.width() / 2
                painter.setOpacity(opacite)
                painter.drawImage(
                    QPoint(round(centre.x() - demi), round(centre.y() - demi)), image
                )

        painter.restore()

    def _image(self, modele: int, couleur: str, largeur: float) -> QImage:
        """Image d'une bouffée, à la taille disponible la plus proche."""
        rang = round(math.log(max(1.0, largeur), self.RAPPORT_TAILLES))
        cle = (modele, couleur, rang)

        if cle not in self._images:
            cote = round(self.RAPPORT_TAILLES**rang)
            self._images[cle] = _image_bouffee(modele, couleur).scaled(
                cote,
                cote,
                transformMode=Qt.TransformationMode.SmoothTransformation,
            )
        return self._images[cle]

    def _placer(self, b: Bouffee) -> tuple[float, float, float, float]:
        """Centre, rayon et opacité d'une bouffée selon son âge."""
        age = b.age

        # Elle jaillit, puis ralentit et s'étale.
        etalement = 1.0 - math.exp(-age / 0.38)
        rayon = 9.0 + ((13.0 + 31.0 * b.force) * etalement + 9.0 * age) * b.taille
        montee = (30.0 + 46.0 * b.force) * (1.0 - math.exp(-age / 0.36)) + 20.0 * age
        montee *= 1.0 + 0.16 * math.sin(b.phase)

        # L'élan du train l'entraîne encore un court instant.
        x = b.x + b.elan * 0.10 * (1.0 - math.exp(-age / 0.10))
        x += 5.0 * age * math.sin(b.phase + 2.5 * age)

        reste = 1.0 - age / self._duree(b)
        opacite = min(1.0, 0.30 + 0.80 * b.force) * reste**1.2

        return x, MotriceRegionale.CHEMINEE[1] - montee, rayon, opacite


# 6 -- Classe de train complet -------------------------------------------------


class TrainRegional:
    """
    Assemble une locomotive à vapeur et une voiture ancienne.

    Le train peut être utilisé :
        - avec motrice + wagon ;
        - avec wagon seul ;
        - en conservant des proportions fixes.

    Le dessin comporte quatre couches, dans cet ordre : `peindre_vapeur`,
    `peindre_roues`, `peindre_caisse` (immobile, donc facile à garder en image),
    puis `peindre_bielles`. `peindre` les enchaîne.

    `phase_roues` est le nombre de tours faits par les roues de la voiture,
    dont le rayon vaut 11 % de la hauteur du train. Il ne faut pas le ramener
    entre 0 et 1 : les roues motrices, plus grandes, tournent moins vite.
    `tours_par_image`, facultatif, sert à flouter les rayons à vive allure.

    La vapeur n'apparaît que si `animer_vapeur` est appelée à chaque image.
    """

    def __init__(
        self,
        avec_motrice: bool = True,
        nb_fenetres_wagon: int = 4,
        fenetres_wagon_allumees: list[bool] | None = None,
        cabine_allumee: bool = False,
        couleur_caisse: QColor | str = "#7A2032",
        couleur_bandeau: QColor | str = "#E6DDCF",
        couleur_toit: QColor | str = "#58636B",
        couleur_bas: QColor | str = "#2A3035",
        couleur_bois: QColor | str = "#8A6445",
        couleur_filet: QColor | str = "#C9A86A",
    ):
        self.avec_motrice = avec_motrice

        couleurs = {
            "couleur_caisse": couleur_caisse,
            "couleur_bandeau": couleur_bandeau,
            "couleur_toit": couleur_toit,
            "couleur_bas": couleur_bas,
            "couleur_bois": couleur_bois,
            "couleur_filet": couleur_filet,
        }
        self.wagon = VoitureRegionale(
            nb_fenetres=nb_fenetres_wagon,
            fenetres_allumees=fenetres_wagon_allumees,
            **couleurs,
        )
        self.motrice = MotriceRegionale(cabine_allumee=cabine_allumee, **couleurs)
        self.panache = PanacheVapeur()

    def definir_fenetres_wagon(self, valeurs: list[bool]) -> None:
        """Met à jour les fenêtres du wagon."""
        self.wagon.definir_fenetres_allumees(valeurs)

    def definir_cabine_allumee(self, allumee: bool) -> None:
        """Allume ou éteint l'abri de la locomotive."""
        self.motrice.cabine_allumee = allumee

    def largeur_recommandee(self) -> float:
        """Largeur du train complet pour une hauteur de 140."""
        largeur = self.wagon.largeur_recommandee()
        if self.avec_motrice:
            largeur += self.motrice.largeur_recommandee()
        return largeur

    def animer_vapeur(self, duree: float, tours: float, limite: float = 1.0) -> None:
        """
        Fait évoluer la vapeur de la cheminée pendant `duree` secondes.

        `tours` compte les tours faits pendant ce temps par les roues de la
        voiture. `limite` plafonne la densité du panache : à 0, il se dissipe.
        """
        if self.avec_motrice:
            self.panache.animer(duree, tours * 2 * math.pi * RAYON_ROUE, limite)

    # --------------------------------------------------------------------------
    # Dessin
    # --------------------------------------------------------------------------

    def _ouvrir_repere(self, painter: QPainter, rect: QRectF) -> bool:
        """
        Place le painter dans le repère du train, centré dans `rect`.

        Renvoie False si `rect` est vide. Sinon, il faut ensuite appeler
        `painter.restore()`.
        """
        if rect.width() <= 0 or rect.height() <= 0:
            return False

        largeur = self.largeur_recommandee()
        echelle = min(rect.width() / largeur, rect.height() / HAUTEUR)

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.translate(rect.center())
        painter.scale(echelle, echelle)
        painter.translate(-largeur / 2, -HAUTEUR / 2)

        return True

    def peindre(
        self,
        painter: QPainter,
        rect: QRectF,
        sens: int = 1,
        phase_roues: float = 0.0,
        tours_par_image: float = 0.0,
    ) -> None:
        """
        Dessine le train complet.

        `sens = 1`  : le train regarde vers la droite
        `sens = -1` : symétrie horizontale complète
        """
        painter.save()

        if sens < 0:
            painter.translate(rect.center().x(), 0)
            painter.scale(-1, 1)
            painter.translate(-rect.center().x(), 0)

        self.peindre_vapeur(painter, rect)
        self.peindre_roues(painter, rect, phase_roues, tours_par_image)
        self.peindre_caisse(painter, rect)
        self.peindre_bielles(painter, rect, phase_roues)

        painter.restore()

    def peindre_vapeur(self, painter: QPainter, rect: QRectF) -> None:
        """Première couche : la vapeur, qui sort de derrière la cheminée."""
        if not self.panache.visible or not self._ouvrir_repere(painter, rect):
            return

        painter.translate(self.wagon.largeur_recommandee(), 0.0)
        self.panache.peindre(painter)

        painter.restore()

    def peindre_roues(
        self,
        painter: QPainter,
        rect: QRectF,
        phase_roues: float = 0.0,
        tours_par_image: float = 0.0,
    ) -> None:
        """Deuxième couche : les rayons des roues, en partie cachés ensuite."""
        if not self._ouvrir_repere(painter, rect):
            return

        self.wagon.peindre_roues(painter, phase_roues, tours_par_image)

        if self.avec_motrice:
            painter.translate(self.wagon.largeur_recommandee(), 0.0)
            self.motrice.peindre_roues(painter, phase_roues, tours_par_image)

        painter.restore()

    def peindre_caisse(self, painter: QPainter, rect: QRectF) -> None:
        """Troisième couche : tout ce qui ne bouge pas quand le train roule."""
        if not self._ouvrir_repere(painter, rect):
            return

        self.wagon.peindre_caisse(painter)

        if self.avec_motrice:
            painter.translate(self.wagon.largeur_recommandee(), 0.0)

            # Attelage et conduite de frein, entre les deux véhicules
            _trait(
                painter, "#3B4247", 2.6, (-11, 106.5), (-4, 109), (4, 109), (11, 106.5)
            )
            conduite = QPainterPath(QPointF(-10, 109))
            conduite.cubicTo(QPointF(-6, 121), QPointF(6, 121), QPointF(11, 109))
            painter.setPen(QPen(QColor("#1F2428"), 1.7))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(conduite)

            self.motrice.peindre_caisse(painter)

        painter.restore()

    def peindre_bielles(
        self, painter: QPainter, rect: QRectF, phase_roues: float = 0.0
    ) -> None:
        """Dernière couche : les bielles de la locomotive."""
        if not self.avec_motrice or not self._ouvrir_repere(painter, rect):
            return

        painter.translate(self.wagon.largeur_recommandee(), 0.0)
        self.motrice.peindre_bielles(painter, phase_roues)

        painter.restore()
