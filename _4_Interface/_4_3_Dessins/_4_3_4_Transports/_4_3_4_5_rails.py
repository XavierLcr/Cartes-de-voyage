################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_4_Transports                                  #
# 4.3.4.5 – Classe de création de rails                                        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen, QPolygonF


# 1 -- Fonctions utilitaires ---------------------------------------------------


def _avec_alpha(couleur: QColor | str, alpha: int) -> QColor:
    """Retourne une copie de la couleur avec l'alpha demandé."""
    c = QColor(couleur)
    c.setAlpha(max(0, min(255, alpha)))
    return c


def _melanger(couleur_1: QColor | str, couleur_2: QColor | str, t: float) -> QColor:
    """Mélange deux couleurs en RGB : `t=0` donne la première, `t=1` la seconde."""
    c1, c2 = QColor(couleur_1), QColor(couleur_2)
    t = max(0.0, min(1.0, t))

    return QColor(
        round(c1.red() * (1 - t) + c2.red() * t),
        round(c1.green() * (1 - t) + c2.green() * t),
        round(c1.blue() * (1 - t) + c2.blue() * t),
    )


def _eclaircir(couleur: QColor | str, t: float = 0.20) -> QColor:
    """Éclaircit une couleur."""
    return _melanger(couleur, "#FFFFFF", t)


def _assombrir(couleur: QColor | str, t: float = 0.20) -> QColor:
    """Assombrit une couleur."""
    return _melanger(couleur, "#000000", t)


def _vertical(y1: float, y2: float, *etapes: tuple) -> QLinearGradient:
    """Dégradé du haut vers le bas, à partir de couples (position, couleur)."""
    degrade = QLinearGradient(0.0, y1, 0.0, y2)
    for position, couleur in etapes:
        degrade.setColorAt(position, QColor(couleur))
    return degrade


# 2 -- Classe de création des rails --------------------------------------------


class Rails:
    """
    Dessine une voie ferrée vue de côté et légèrement d'en haut.

    De l'arrière vers l'avant :
        - le dessus du ballast, optionnel ;
        - les traverses en bois, posées en travers de la voie ;
        - le rail arrière, un peu plus haut que le rail avant à l'écran ;
        - le rail avant, sur lequel roule le train ;
        - le talus de ballast.

    Le paramètre `decalage` permet de faire défiler la voie sous un train
    immobile afin de donner une impression de mouvement. Un décalage croissant
    la fait défiler vers la gauche, ce qui correspond à un train avançant vers
    la droite.

    Le dessin se répète à l'identique tous les `periode` pixels.
    """

    # Nombre de traverses avant que le motif ne se répète
    TRAVERSES_PAR_MOTIF = 8

    # Altitudes, en fraction de la hauteur de la voie
    Y_FOND = 0.125  # bord arrière du ballast
    Y_RAIL_ARRIERE = 0.075
    Y_RAIL_AVANT = 0.18
    Y_BOUT = 0.385  # arête avant du dessus des traverses
    Y_TALUS = 0.455  # haut du talus
    Y_PIED = 0.905  # pied du talus, d'où quelques pierres débordent

    def __init__(
        self,
        couleur_rail: QColor | str = "#515A60",
        couleur_traverse: QColor | str = "#70513A",
        couleur_ballast: QColor | str = "#A6A7A3",
        couleur_boulon: QColor | str = "#30363A",
        espacement_traverses: float = 46.0,
        ballast: bool = True,
        boulons: bool = True,
        texture_bois: bool = True,
    ):
        self.couleur_rail = QColor(couleur_rail)
        self.couleur_traverse = QColor(couleur_traverse)
        self.couleur_ballast = QColor(couleur_ballast)
        self.couleur_boulon = QColor(couleur_boulon)

        self.espacement_traverses = max(10.0, espacement_traverses)

        self.ballast = ballast
        self.boulons = boulons
        self.texture_bois = texture_bois

        # Décalage utilisé lors de l'animation.
        self.decalage = 0.0

        # Pierres du ballast, calculées une seule fois par taille de voie
        self._cle_pierres = None
        self._pierres = ([], [])

    # --------------------------------------------------------------------------
    # Animation
    # --------------------------------------------------------------------------

    @property
    def periode(self) -> float:
        """Distance au bout de laquelle le dessin se répète."""
        return self.espacement_traverses * self.TRAVERSES_PAR_MOTIF

    def avancer(self, distance: float) -> None:
        """
        Fait avancer visuellement la voie.

        Une distance positive fait défiler les traverses vers la gauche.
        """
        self.decalage = (self.decalage + distance) % self.periode

    def reinitialiser(self) -> None:
        """Replace la voie à sa position initiale."""
        self.decalage = 0.0

    # --------------------------------------------------------------------------
    # Géométrie
    # --------------------------------------------------------------------------

    @classmethod
    def y_roulement(cls, rect: QRectF) -> float:
        """
        Retourne l'altitude à laquelle doit toucher le bas des roues.

        Cette valeur est utile pour positionner précisément le train.
        """
        return rect.top() + rect.height() * cls.Y_RAIL_AVANT

    # --------------------------------------------------------------------------
    # Ballast
    # --------------------------------------------------------------------------

    def _semer_pierres(self, h: float, y1: float, y2: float, graine: int) -> list:
        """
        Répartit des pierres entre deux altitudes, sur une période.

        Renvoie des couples (couleur, tracé). Les pierres grossissent vers
        l'avant, et celles qui dépassent d'un bord reviennent par l'autre.
        """
        alea = random.Random(graine)
        periode = self.periode

        teintes = [
            _assombrir(self.couleur_ballast, 0.24),
            _assombrir(self.couleur_ballast, 0.14),
            _assombrir(self.couleur_ballast, 0.04),
            _melanger(self.couleur_ballast, "#A08B74", 0.40),
            _eclaircir(self.couleur_ballast, 0.14),
            _eclaircir(self.couleur_ballast, 0.32),
        ]
        traces = [QPainterPath() for _ in teintes]
        ombres = QPainterPath()
        for trace in (*traces, ombres):
            trace.setFillRule(Qt.FillRule.WindingFill)

        y = y1
        while y < y2:
            rayon = max(1.1, h * (0.013 + 0.020 * y / h))
            nombre = max(1, round(periode / (rayon * 2.9)))

            for i in range(nombre):
                x = (i + alea.uniform(0.1, 0.9)) * periode / nombre
                yc = y + alea.uniform(-0.7, 0.7) * rayon
                r = rayon * alea.uniform(0.65, 1.25)
                cotes = alea.randint(5, 7)
                angle = alea.uniform(0, math.pi)

                pierre = QPolygonF()
                for k in range(cotes):
                    a = angle + 2 * math.pi * k / cotes
                    d = r * alea.uniform(0.78, 1.12)
                    pierre.append(
                        QPointF(x + d * math.cos(a), yc + 0.72 * d * math.sin(a))
                    )
                pierre.append(pierre.first())

                trace = alea.choices(traces, weights=(2, 4, 5, 3, 4, 2))[0]
                copies = [0.0]
                if x < 2 * rayon:
                    copies.append(periode)
                elif x > periode - 2 * rayon:
                    copies.append(-periode)

                for dx in copies:
                    trace.addPolygon(pierre.translated(dx, 0.0))
                    ombres.addPolygon(pierre.translated(dx + r * 0.18, r * 0.42))

            y += rayon * 1.35

        return [(_assombrir(self.couleur_ballast, 0.42), ombres), *zip(teintes, traces)]

    def _preparer_pierres(self, h: float) -> None:
        """Calcule les pierres du dessus et du talus pour cette taille de voie."""
        cle = (h, self.espacement_traverses, self.couleur_ballast.rgb())
        if cle == self._cle_pierres:
            return

        self._cle_pierres = cle
        self._pierres = (
            self._semer_pierres(h, h * (self.Y_FOND + 0.015), h * self.Y_TALUS, 11),
            self._semer_pierres(h, h * (self.Y_TALUS + 0.01), h * 0.96, 23),
        )

    def _dessiner_pierres(
        self, painter: QPainter, rect: QRectF, x_motif: float, pierres: list
    ) -> None:
        """Répète une couche de pierres sur toute la longueur de la voie."""
        painter.setPen(Qt.PenStyle.NoPen)

        x = x_motif
        while x < rect.right():
            painter.save()
            painter.translate(x, rect.top())
            for couleur, trace in pierres:
                painter.setBrush(couleur)
                painter.drawPath(trace)
            painter.restore()
            x += self.periode

    def _dessiner_dessus(self, painter: QPainter, rect: QRectF, x_motif: float) -> None:
        """Dessine le dessus du ballast, entre les traverses."""
        h = rect.height()
        y1, y2 = rect.top() + h * self.Y_FOND, rect.top() + h * (self.Y_TALUS + 0.02)

        painter.fillRect(
            QRectF(rect.left(), y1, rect.width(), y2 - y1),
            _assombrir(self.couleur_ballast, 0.22),
        )
        self._dessiner_pierres(painter, rect, x_motif, self._pierres[0])

    def _dessiner_talus(self, painter: QPainter, rect: QRectF, x_motif: float) -> None:
        """Dessine le talus, plus sombre vers le bas, et son ombre au sol."""
        h = rect.height()
        y1 = rect.top() + h * self.Y_TALUS

        painter.fillRect(
            QRectF(rect.left(), y1, rect.width(), h * (self.Y_PIED - self.Y_TALUS)),
            _assombrir(self.couleur_ballast, 0.30),
        )
        self._dessiner_pierres(painter, rect, x_motif, self._pierres[1])

        painter.fillRect(
            QRectF(rect.left(), y1, rect.width(), rect.bottom() - y1),
            _vertical(
                y1,
                rect.bottom(),
                (0.0, QColor(255, 255, 255, 30)),
                (0.30, QColor(40, 36, 32, 0)),
                (0.86, QColor(40, 36, 32, 80)),
                (1.0, QColor(40, 36, 32, 0)),
            ),
        )

    # --------------------------------------------------------------------------
    # Traverses
    # --------------------------------------------------------------------------

    def _dessiner_traverse(
        self, painter: QPainter, rect: QRectF, x: float, numero: int
    ) -> None:
        """Dessine une traverse : son dessus, puis son bout tourné vers nous."""
        h = rect.height()
        alea = random.Random(numero)

        couleur = _melanger(
            self.couleur_traverse,
            alea.choice(("#8C7B6A", "#4E3A2C")),
            alea.uniform(0, 0.4),
        )
        demi = min(self.espacement_traverses * 0.20, h * 0.125)
        fond = demi * 0.90

        y_fond = rect.top() + h * (self.Y_FOND + 0.012)
        y_bout = rect.top() + h * (self.Y_BOUT + alea.uniform(-0.008, 0.008))
        y_bas = rect.top() + h * (self.Y_TALUS + 0.045)

        # Ombre portée sur les pierres, à droite
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(20, 16, 12, 75))
        painter.drawRect(QRectF(x, y_fond, demi * 1.30, y_bas - y_fond))

        # Dessus
        painter.setBrush(
            _vertical(
                y_fond,
                y_bout,
                (0.0, _assombrir(couleur, 0.16)),
                (1.0, _eclaircir(couleur, 0.20)),
            )
        )
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(x - fond, y_fond),
                    QPointF(x + fond, y_fond),
                    QPointF(x + demi, y_bout),
                    QPointF(x - demi, y_bout),
                ]
            )
        )

        # Bout scié
        painter.setBrush(
            _vertical(
                y_bout,
                y_bas,
                (0.0, _assombrir(couleur, 0.18)),
                (1.0, _assombrir(couleur, 0.50)),
            )
        )
        painter.drawRect(QRectF(x - demi, y_bout, 2 * demi, y_bas - y_bout))

        # Fil du bois, dans la longueur de la traverse
        if self.texture_bois:
            painter.setPen(
                QPen(_avec_alpha(_assombrir(couleur, 0.55), 110), max(0.5, h * 0.006))
            )
            for k in (-0.55, -0.12, 0.38, 0.70):
                k += alea.uniform(-0.12, 0.12)
                painter.drawLine(
                    QPointF(x + k * fond, y_fond), QPointF(x + k * demi, y_bout)
                )

        painter.setPen(QPen(_eclaircir(couleur, 0.38), max(0.6, h * 0.008)))
        painter.drawLine(QPointF(x - demi, y_bout), QPointF(x + demi, y_bout))

    # --------------------------------------------------------------------------
    # Rails métalliques
    # --------------------------------------------------------------------------

    def _dessiner_attaches(
        self,
        painter: QPainter,
        rect: QRectF,
        positions: list[float],
        y: float,
        taille: float,
    ) -> None:
        """Dessine les selles et les tirefonds qui tiennent le rail."""
        if not self.boulons:
            return

        demi = min(self.espacement_traverses * 0.155, rect.height() * 0.095) * taille
        haut = rect.height() * 0.030 * taille

        painter.setPen(Qt.PenStyle.NoPen)
        for x in positions:
            painter.setBrush(_melanger(self.couleur_boulon, "#6B4A38", 0.35))
            painter.drawRect(QRectF(x - demi, y - haut * 0.4, 2 * demi, haut * 1.2))

            for cote in (-0.58, 0.58):
                centre = QPointF(x + cote * demi, y + haut * 0.05)
                painter.setBrush(self.couleur_boulon)
                painter.drawEllipse(centre, haut * 0.72, haut * 0.62)
                painter.setBrush(_eclaircir(self.couleur_boulon, 0.42))
                painter.drawEllipse(
                    centre - QPointF(0.0, haut * 0.18), haut * 0.40, haut * 0.26
                )

    def _dessiner_rail(
        self, painter: QPainter, rect: QRectF, y: float, hauteur: float, recul: float
    ) -> None:
        """
        Dessine un rail : champignon poli, âme rouillée et patin.

        `recul` atténue le contraste du rail arrière (0 : aucun recul).
        """
        rouille = _melanger(self.couleur_rail, "#7B4B33", 0.55)

        def teinte(couleur: QColor) -> QColor:
            return _melanger(couleur, self.couleur_ballast, recul)

        for debut, fin, haut, bas in (
            # Ombre sous le patin
            (1.00, 1.22, QColor(18, 14, 11, 120), QColor(18, 14, 11, 0)),
            # Patin
            (
                0.80,
                1.00,
                teinte(_eclaircir(rouille, 0.22)),
                teinte(_assombrir(rouille, 0.30)),
            ),
            # Âme, dans l'ombre du champignon
            (
                0.38,
                0.82,
                teinte(_assombrir(rouille, 0.58)),
                teinte(_assombrir(rouille, 0.12)),
            ),
            # Champignon et table de roulement
            (
                0.10,
                0.42,
                teinte(_eclaircir(self.couleur_rail, 0.24)),
                teinte(_assombrir(self.couleur_rail, 0.25)),
            ),
            (0.00, 0.15, teinte(QColor("#F2F6F8")), teinte(QColor("#B9C3C9"))),
        ):
            y1, y2 = y + debut * hauteur, y + fin * hauteur
            painter.fillRect(
                QRectF(rect.left(), y1, rect.width(), y2 - y1),
                _vertical(y1, y2, (0.0, haut), (1.0, bas)),
            )

    def _dessiner_joint(
        self, painter: QPainter, x: float, y: float, hauteur: float
    ) -> None:
        """Dessine une éclisse boulonnée, à la jonction de deux barres de rail."""
        demi = hauteur * 1.5

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(
            _eclaircir(_melanger(self.couleur_rail, "#7B4B33", 0.40), 0.12)
        )
        painter.drawRect(QRectF(x - demi, y + hauteur * 0.44, 2 * demi, hauteur * 0.36))

        if self.boulons:
            painter.setBrush(self.couleur_boulon)
            for k in (-0.75, -0.28, 0.28, 0.75):
                painter.drawEllipse(
                    QPointF(x + k * demi, y + hauteur * 0.62),
                    hauteur * 0.12,
                    hauteur * 0.12,
                )

        # Fente entre les deux barres
        painter.setBrush(QColor(25, 22, 20, 210))
        painter.drawRect(QRectF(x - hauteur * 0.05, y, hauteur * 0.10, hauteur * 0.44))

    # --------------------------------------------------------------------------
    # Dessin principal
    # --------------------------------------------------------------------------

    def peindre(
        self, painter: QPainter, rect: QRectF, decalage: float | None = None
    ) -> None:
        """
        Dessine la voie ferrée dans `rect`.

        `decalage` :
            - None : utilise `self.decalage` ;
            - valeur positive : décale la voie vers la gauche.
        """
        if rect.width() <= 0 or rect.height() <= 0:
            return

        h = rect.height()
        decalage = self.decalage if decalage is None else decalage

        # Le motif commence une période avant le bord gauche : les traverses à
        # demi sorties de l'écran restent ainsi dessinées.
        x_motif = rect.left() - decalage % self.periode - self.periode
        nombre = math.ceil((rect.right() - x_motif) / self.espacement_traverses) + 1
        traverses = [
            (
                x_motif + (i + 0.5) * self.espacement_traverses,
                i % self.TRAVERSES_PAR_MOTIF,
            )
            for i in range(nombre)
        ]
        marge = self.espacement_traverses
        traverses = [
            t for t in traverses if rect.left() - marge < t[0] < rect.right() + marge
        ]
        positions = [x for x, _ in traverses]

        y_arriere, h_arriere = rect.top() + h * self.Y_RAIL_ARRIERE, h * 0.085
        y_avant, h_avant = self.y_roulement(rect), h * 0.115

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(rect, Qt.ClipOperation.IntersectClip)

        if self.ballast:
            self._preparer_pierres(h)
            self._dessiner_dessus(painter, rect, x_motif)

        for x, numero in traverses:
            self._dessiner_traverse(painter, rect, x, numero)

        self._dessiner_rail(painter, rect, y_arriere, h_arriere, recul=0.18)
        self._dessiner_attaches(painter, rect, positions, y_arriere + h_arriere, 0.8)

        self._dessiner_rail(painter, rect, y_avant, h_avant, recul=0.0)
        self._dessiner_attaches(painter, rect, positions, y_avant + h_avant, 1.0)

        x = x_motif
        while x < rect.right() + self.periode:
            self._dessiner_joint(painter, x, y_avant, h_avant)
            x += self.periode

        if self.ballast:
            self._dessiner_talus(painter, rect, x_motif)

        painter.restore()
