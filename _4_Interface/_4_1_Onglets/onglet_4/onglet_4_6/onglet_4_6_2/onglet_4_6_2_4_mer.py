################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_2                   #
# Onglet 4.6.2.4 – Mer du port : eau, reflets et sillage                       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random
from collections.abc import Callable

import numpy as np
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QImage, QLinearGradient, QPainter, QPainterPath, QPixmap

from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import melanger, translucide


# 1 -- Classe de la mer --------------------------------------------------------


class Mer:
    """
    Surface de l'eau vue d'un peu haut, de l'horizon jusqu'au quai.

    Une quinzaine de vagues de tailles et de directions différentes se croisent.
    Leur pente décide de tout : elle éclaire ou assombrit l'eau, y fait briller
    le soleil ou la lune, et déforme le reflet de la côte. Vers l'horizon, la
    perspective les resserre jusqu'à les confondre.

    L'eau est calculée en plus petit que l'écran, puis agrandie : elle y gagne
    en douceur et ne coûte presque rien. Les mouvements sont lents.
    """

    # Points d'écran par point calculé
    FINESSE = 1.5

    N_VAGUES = 15

    def __init__(self, horizon: float, quai: float) -> None:

        self._horizon, self._quai = horizon, quai
        self._temps = 0.0
        self._forme = None
        self._cle_couleurs = None

        # Longueur d'onde (1 = largeur de la carte, vue de près) et direction :
        # surtout vers nous, avec assez d'écart pour que les vagues se croisent
        rng = random.Random(11)
        self._vagues = []
        for i in range(self.N_VAGUES):
            longueur = 0.46 * (0.052 / 0.46) ** (i / (self.N_VAGUES - 1))
            angle = math.radians(rng.uniform(12, 58) * (1 if i % 2 else -1))
            k = math.tau / longueur
            self._vagues.append(
                {
                    "kx": k * math.sin(angle),
                    "kz": k * math.cos(angle),
                    # Les longues vagues vont plus vite, comme en vrai
                    "vitesse": 0.95 * math.sqrt(0.46 / longueur),
                    "phase": rng.uniform(0.0, math.tau),
                    "poids": rng.uniform(0.75, 1.15) * (longueur / 0.46) ** 0.18,
                }
            )

        # Écume du sillage : (écart au milieu, rayon, opacité)
        rng = random.Random()
        self._bulles = [
            (rng.uniform(-1.0, 1.0), rng.uniform(0.5, 1.0), rng.uniform(0.55, 1.0))
            for _ in range(97)
        ]

    def avancer(self, delta_s: float) -> None:
        self._temps += delta_s

    # 1.1 -- Géométrie ---------------------------------------------------------

    def _distance(self, y):
        """Éloignement d'une hauteur de la carte : 1 tout près, 8 au large."""

        return 1.0 / (
            0.125 + 0.875 * (y - self._horizon) / (self._quai - self._horizon)
        )

    def surface(self, rect: QRectF, y: float, x: float) -> float:
        """
        Ordonnée de l'eau à l'abscisse x, pour un objet posé à la hauteur y.

        y est en part de la carte. Seules les longues vagues soulèvent un objet.
        """

        distance = self._distance(y)
        t = ((x - rect.left()) / max(1.0, rect.width()) - 0.5) * distance
        niveau = 0.0
        for vague in self._vagues[:4]:
            niveau += math.sin(
                vague["kx"] * t
                + vague["kz"] * distance
                + vague["phase"]
                + vague["vitesse"] * self._temps
            )
        # Une houle lente soulève l'ensemble
        niveau += 1.3 * math.sin(self._temps * 0.55 + distance * 2.0)
        amplitude = rect.height() * 0.0055 / distance**0.5

        return rect.top() + rect.height() * y + amplitude * niveau

    def pente(self, rect: QRectF, y: float, x: float, longueur: float) -> float:
        """Inclinaison de l'eau sous un objet qui flotte, en degrés."""

        demi = longueur / 2
        ecart = self.surface(rect, y, x + demi) - self.surface(rect, y, x - demi)
        return math.degrees(math.atan2(ecart, longueur))

    # 1.2 -- Préparation -------------------------------------------------------

    def _couleurs(self, palette: dict, haut: float, bas: float) -> QLinearGradient:
        """Couleur de l'eau calme, du ciel qui s'y mire jusqu'aux profondeurs."""

        clair, fonce = palette["mer_haut"], palette["mer_bas"]
        eau = QLinearGradient(0, haut, 0, bas)
        eau.setColorAt(0.0, melanger(clair, palette["ciel_bas"], 0.42))
        eau.setColorAt(0.10, melanger(clair, fonce, 0.14))
        eau.setColorAt(0.45, melanger(clair, fonce, 0.52))
        eau.setColorAt(1.0, melanger(fonce, "#0B2F55", 0.12))
        return eau

    def _preparer_vagues(self, h: int, l: int) -> None:
        """Calcule les vagues pour une image de h lignes et l colonnes."""

        if (h, l) == self._forme:
            return
        self._forme = (h, l)

        # Position de chaque point sur l'eau, une fois la perspective défaite
        lignes = (np.arange(h, dtype=np.float32) + 0.5) / h
        colonnes = (np.arange(l, dtype=np.float32) + 0.5) / l
        distance = 1.0 / (0.125 + 0.875 * lignes)[:, None]
        x = (colonnes[None, :] - 0.5) * distance
        z = np.broadcast_to(distance, x.shape)
        pas_x, pas_z = distance / l, distance**2 * 0.875 / h

        # Chaque vague est la somme de deux images fixes, dosées par le temps
        images = []
        for vague in self._vagues:
            angle = vague["kx"] * x + vague["kz"] * z + vague["phase"]
            # Une vague plus petite qu'un point disparaît en douceur
            force = vague["poids"] * np.exp(
                -1.1 * ((vague["kx"] * pas_x) ** 2 + (vague["kz"] * pas_z) ** 2)
            )
            images += [force * np.sin(angle), force * np.cos(angle)]
        self._images = np.stack([i.ravel() for i in images]).astype(np.float32)
        norme = math.sqrt(sum(v["poids"] ** 2 for v in self._vagues) / 2)
        self._images /= norme

        # Un reflet s'étire d'autant plus qu'il est près de nous
        self._derive = np.broadcast_to(l * (0.004 + 0.012 * lignes[:, None]), x.shape)
        self._derive = self._derive.astype(np.float32).ravel()
        self._colonne = np.tile(np.arange(l, dtype=np.int32), h)
        self._debut_ligne = np.arange(l * h, dtype=np.int32) - self._colonne
        self._pixels = np.full((l * h, 4), 255, dtype=np.uint8)

    def _preparer_couleurs(
        self,
        rect: QRectF,
        palette: dict,
        dessiner_cote: Callable,
        x_astre: float,
        x_phare: float,
    ) -> None:
        """Calcule les couleurs de l'eau, les reflets et la place des éclats."""

        cle = (
            rect.width(),
            rect.height(),
            self._forme,
            *(v.rgba() if isinstance(v, QColor) else v for v in palette.values()),
        )
        if cle == self._cle_couleurs:
            return
        self._cle_couleurs = cle

        h, l = self._forme
        profondeur = rect.height() * (self._quai - self._horizon)

        # Eau calme, où se reflète la côte
        fond = QImage(l, h, QImage.Format.Format_RGB32)
        painter = QPainter(fond)
        painter.fillRect(0, 0, l, h, self._couleurs(palette, 0, h))
        reflet = QImage(l, h, QImage.Format.Format_ARGB32_Premultiplied)
        reflet.fill(Qt.GlobalColor.transparent)
        p = QPainter(reflet)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.scale(l / rect.width(), -0.80 * h / profondeur)
        p.translate(-rect.left(), -(rect.top() + rect.height() * self._horizon))
        dessiner_cote(p)
        p.resetTransform()
        p.setCompositionMode(QPainter.CompositionMode.CompositionMode_DestinationIn)
        fondu = QLinearGradient(0, 0, 0, h * 0.42)
        fondu.setColorAt(0.0, translucide("#000000", 165))
        fondu.setColorAt(1.0, translucide("#000000", 0))
        p.fillRect(0, 0, l, h, fondu)
        p.end()
        painter.drawImage(0, 0, reflet)
        painter.end()
        octets = np.frombuffer(fond.constBits().asarray(l * h * 4), np.uint8)
        # Une ligne par couleur : les calculs y sont bien plus rapides
        self._fond = octets.reshape(-1, 4)[:, :3].T.astype(np.float32).copy()

        # Éclats : partout un peu, et surtout sous le soleil ou la lune
        nuit = palette["nuit"]
        lignes = (np.arange(h, dtype=np.float32) + 0.5) / h
        colonnes = (np.arange(l, dtype=np.float32) + 0.5) / l
        t = colonnes[None, :]
        y = lignes[:, None]
        trainee = np.exp(-(((t - x_astre) / (0.035 + 0.085 * y)) ** 2)) * (1 - 0.55 * y)
        phare = nuit * np.exp(-(((t - x_phare) / (0.014 + 0.03 * y)) ** 2))
        phare = phare * np.clip(1 - 1.7 * y, 0, 1)
        eclat = (0.34 - 0.12 * nuit) * (0.45 + 0.55 * y) + 0.62 * trainee + 0.8 * phare
        self._force_eclat = np.clip(eclat, 0, 0.95).astype(np.float32).ravel()

        def bgr(couleur: QColor | str) -> np.ndarray:
            c = QColor(couleur)
            return np.array([[c.blue()], [c.green()], [c.red()]], dtype=np.float32)

        chaleur = np.clip(phare * 1.4, 0, 1).ravel()
        astre = trainee.ravel()
        couleur = bgr(palette["ecume"]) * (1 - 0.5 * astre)
        couleur = couleur + bgr(palette["halo"]) * 0.5 * astre
        couleur = couleur * (1 - chaleur) + bgr("#FFE7A6") * chaleur
        self._couleur_eclat = couleur.astype(np.float32)

    # 1.3 -- Eau ---------------------------------------------------------------

    def _calculer(self) -> QImage:
        """Image de l'eau à cet instant."""

        dosage = []
        for vague in self._vagues:
            angle = vague["vitesse"] * self._temps
            dosage += [math.cos(angle), math.sin(angle)]
        pente = np.array(dosage, dtype=np.float32) @ self._images

        # Reflets déformés par la pente, sans sortir de leur ligne
        h, l = self._forme
        colonne = self._colonne + (pente * self._derive).astype(np.int32)
        np.clip(colonne, 0, l - 1, out=colonne)
        colonne += self._debut_ligne

        # Faces éclairées ou à l'ombre, puis éclats sur les plus inclinées
        ombrage = 1.0 + 0.085 * np.clip(pente, -2.0, 1.6)
        eclat = np.clip((pente - 0.85) / 1.15, 0.0, 1.0)
        eclat = eclat * (3.0 - 2.0 * eclat) * self._force_eclat
        for i, (fond, couleur) in enumerate(
            zip(self._fond, self._couleur_eclat, strict=True)
        ):
            eau = fond.take(colonne)
            eau *= ombrage
            eau += (couleur - eau) * eclat
            np.clip(eau, 0, 255, out=eau)
            self._pixels[:, i] = eau

        return QImage(self._pixels, l, h, l * 4, QImage.Format.Format_RGB32)

    def dessiner(
        self,
        painter: QPainter,
        rect: QRectF,
        palette: dict,
        dessiner_cote: Callable,
        x_astre: float,
        x_phare: float,
    ) -> None:
        """
        Dessine l'eau, de l'horizon jusqu'au quai.

        dessiner_cote : dessine le rivage qui s'y reflète.
        x_astre, x_phare : abscisses des lumières qui y brillent, en parts de la
            largeur.
        """

        ratio = painter.device().devicePixelRatioF()
        haut = rect.top() + rect.height() * self._horizon
        bas = rect.top() + rect.height() * self._quai

        # Des tailles arrondies : pendant qu'on étire la fenêtre, les mêmes vagues
        # servent plusieurs fois de suite
        echelle = ratio / self.FINESSE
        self._preparer_vagues(
            h=max(1, round((bas - haut) * echelle / 24)) * 24,
            l=max(1, round(rect.width() * echelle / 48)) * 48,
        )
        self._preparer_couleurs(rect, palette, dessiner_cote, x_astre, x_phare)

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.drawImage(
            QRectF(rect.left(), haut, rect.width(), bas - haut + 1), self._calculer()
        )
        painter.restore()

    # 1.4 -- Objets qui flottent -----------------------------------------------

    def hors_de_l_eau(
        self, rect: QRectF, y: float, x_min: float, x_max: float, enfoncement: float
    ) -> QPainterPath:
        """Zone au-dessus de la vague, pour ne dessiner que ce qui émerge."""

        zone = QPainterPath(QPointF(x_min, rect.top()))
        n = 14
        for i in range(n + 1):
            x = x_min + (x_max - x_min) * i / n
            zone.lineTo(x, self.surface(rect, y, x) + enfoncement)
        zone.lineTo(x_max, rect.top())
        zone.closeSubpath()
        return zone

    def refleter(
        self,
        painter: QPainter,
        image: QPixmap,
        origine: QPointF,
        pied: float,
        hauteur: float,
        force: float,
    ) -> None:
        """
        Dessine le reflet d'un objet, en tranches qui ondulent.

        origine : coin de l'image de l'objet, posée sur la scène.
        pied : ligne d'eau, mesurée depuis le haut de l'image.
        hauteur : part de l'objet, au-dessus de l'eau, qui se reflète.
        """

        ratio = image.devicePixelRatioF()
        largeur = image.width() / ratio
        n, tassement = 16, 0.52
        tranche = hauteur / n
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        for i in range(n):
            t = (i + 0.5) / n
            ecart = (
                largeur * (0.004 + 0.016 * t) * math.sin(self._temps * 1.0 - i * 0.95)
            )
            painter.setOpacity(force * (1 - t) ** 1.25)
            haut = origine.y() + pied + tranche * tassement * i
            # La tranche est retournée : le bas de l'objet touche l'eau
            painter.save()
            painter.translate(origine.x() + ecart, haut + tranche * tassement)
            painter.scale(1.0, -tassement)
            painter.drawPixmap(
                QRectF(0, 0, largeur, tranche * 1.04),
                image,
                QRectF(
                    0,
                    (pied - tranche * (i + 1)) * ratio,
                    largeur * ratio,
                    tranche * 1.04 * ratio,
                ),
            )
            painter.restore()
        painter.restore()

    # 1.5 -- Sillage -----------------------------------------------------------

    def dessiner_sillage(
        self,
        painter: QPainter,
        rect: QRectF,
        palette: dict,
        y: float,
        x_poupe: float,
        taille: float,
        parcours: float,
    ) -> None:
        """
        Dessine l'écume laissée derrière la poupe, vers la gauche.

        y : hauteur de la route du voilier, en part de la carte.
        taille : longueur du voilier.
        parcours : distance déjà parcourue. Les bulles restent là où la coque
            les a fait naître, s'écartent doucement, puis se dissipent.
        """

        ecume = palette["ecume"]
        longueur = taille * 1.15
        bas = taille * 0.030

        # Nappe qui s'ouvre en V
        n = 16
        nappe = QPainterPath()
        for signe in (-1, 1):
            for i in range(n + 1):
                t = i / n if signe < 0 else 1 - i / n
                x = x_poupe + taille * 0.05 - longueur * t
                demi = taille * (0.012 + 0.066 * t**0.8)
                point = QPointF(x, self.surface(rect, y, x) + bas + signe * demi)
                nappe.lineTo(point) if nappe.elementCount() else nappe.moveTo(point)
        nappe.closeSubpath()
        voile = QLinearGradient(x_poupe, 0, x_poupe - longueur, 0)
        for t, alpha in ((0.0, 200), (0.12, 120), (0.45, 48), (1.0, 0)):
            voile.setColorAt(t, translucide(ecume, alpha))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(voile)
        painter.drawPath(nappe)

        # Bulles semées à intervalles réguliers le long de la route
        pas = taille * 0.026
        premiere = math.floor(parcours / pas)
        for numero in range(premiere, premiere - math.ceil(longueur / pas), -1):
            ecart, rayon, force = self._bulles[numero % len(self._bulles)]
            t = (parcours - numero * pas) / longueur
            if not 0 <= t < 1:
                continue
            x = x_poupe - longueur * t
            demi = taille * (0.014 + 0.070 * t**0.8)
            # Elles naissent et disparaissent en douceur
            alpha = 235 * force * min(1.0, t * 14) * (1 - t) ** 1.3
            r = taille * 0.0125 * rayon * (1.1 - 0.5 * t)
            painter.setBrush(translucide(ecume, round(alpha)))
            painter.drawEllipse(
                QPointF(x, self.surface(rect, y, x) + bas + ecart * demi), r, r * 0.75
            )

    def dessiner_moustache(
        self,
        painter: QPainter,
        rect: QRectF,
        palette: dict,
        y: float,
        x_poupe: float,
        x_etrave: float,
        taille: float,
    ) -> None:
        """Dessine l'écume le long de la coque, plus haute à l'étrave."""

        n = 26
        haut, bas = [], []
        for i in range(n + 1):
            t = i / n
            x = x_poupe + (x_etrave - x_poupe) * t
            eau = self.surface(rect, y, x)
            frise = math.sin(t * 22 - self._temps * 1.6) * taille * 0.004
            haut.append(QPointF(x, eau - taille * (0.006 + 0.016 * t**8) + frise))
            creux = 0.012 + 0.016 * (2 * t - 1) ** 2
            creux *= min(1.0, 7 * (1 - t)) ** 0.6
            bas.append(QPointF(x, eau + taille * creux - frise * 0.6))

        ecume = QPainterPath(haut[0])
        for point in haut[1:] + bas[::-1]:
            ecume.lineTo(point)
        ecume.closeSubpath()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(translucide(palette["ecume"], 235))
        painter.drawPath(ecume)

    # 1.6 -- Ressac ------------------------------------------------------------

    def dessiner_ressac(
        self, painter: QPainter, rect: QRectF, palette: dict, quai: float
    ) -> None:
        """Dessine l'eau qui vient lécher le pied du quai, puis se retire."""

        n = 36
        flux = 0.5 + 0.5 * math.sin(self._temps * 0.55 - 7.0)
        for retard, alpha in ((0.0, 120), (0.9, 60)):
            bord = QPainterPath(QPointF(rect.left(), quai + 2))
            for i in range(n + 1):
                t = i / n
                onde = math.sin(t * 23 - self._temps * 0.5 + retard * 2)
                onde += 0.5 * math.sin(t * 41 + self._temps * 0.4)
                portee = 0.012 + 0.010 * flux + 0.0045 * onde + 0.008 * retard
                bord.lineTo(
                    rect.left() + rect.width() * t, quai - rect.height() * portee
                )
            bord.lineTo(rect.right(), quai + 2)
            bord.closeSubpath()
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(translucide(palette["ecume"], alpha))
            painter.drawPath(bord)
