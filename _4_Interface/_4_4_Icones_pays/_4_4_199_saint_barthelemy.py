################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.199 – Saint-Barthélemy                                                   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from contextlib import contextmanager

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QGradient,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)


# 1 -- Fonction de création du dessin ------------------------------------------


def draw_saint_barthelemy_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    À Corossol, les tresseuses de latanier portaient la quichenotte, une coiffe à visière si
    profonde que son nom viendrait, dit-on, de « kiss me not » : personne ne peut approcher leur
    joue. Personne, sauf le pélican, l'oiseau des armoiries de l'île, dont le bec est juste assez
    long ! L'iguane, éconduit, reste avec son bouquet fané. Derrière, le port de Gustavia, ses
    toits rouges, ses voiliers et son clocher suédois, et l'avion qui plonge par-dessus la colline
    vers l'une des pistes les plus courtes du monde. Frise en dentelle de paille ; drapeau local
    (non officiel) et drapeau français.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (58.0, 4.0)

    # 1.1 -- Outils ------------------------------------------------------------

    def nombre(n):
        """Nombre d'éléments de texture, adapté à la taille."""
        return max(4, int(n * densite))

    def rgba(couleur, alpha=255):
        q = QColor(couleur)
        q.setAlpha(max(0, min(255, int(alpha))))
        return q

    def mix(c1, c2, t):
        a, b = QColor(c1), QColor(c2)
        t = max(0.0, min(1.0, t))
        return QColor(
            int(a.red() + (b.red() - a.red()) * t),
            int(a.green() + (b.green() - a.green()) * t),
            int(a.blue() + (b.blue() - a.blue()) * t),
        )

    def trace(depart, *segments, ferme=True):
        """Contour : 2 valeurs = droite, 4 = quadratique, 6 = cubique."""
        path = QPainterPath(QPointF(*depart))
        for s in segments:
            if len(s) == 2:
                path.lineTo(*s)
            elif len(s) == 4:
                path.quadTo(*s)
            else:
                path.cubicTo(*s)
        if ferme:
            path.closeSubpath()
        return path

    def rect(x, y, l, h):
        return trace((x, y), (x + l, y), (x + l, y + h), (x, y + h))

    def degrade(x1, y1, x2, y2, *couleurs):
        g = QLinearGradient(x1, y1, x2, y2)
        for i, c in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(c))
        return g

    def radial(x, y, r, *couleurs):
        g = QRadialGradient(QPointF(x, y), r)
        for i, c in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(c))
        return g

    def remplir(path, couleur):
        painter.fillPath(
            path, QBrush(QColor(couleur) if isinstance(couleur, str) else couleur)
        )

    def trait(path, couleur, epaisseur):
        pen = (
            QPen(QBrush(couleur), epaisseur)
            if isinstance(couleur, QGradient)
            else QPen(QColor(couleur), epaisseur)
        )
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)

    def ligne(x1, y1, x2, y2, couleur, epaisseur):
        trait(trace((x1, y1), (x2, y2), ferme=False), couleur, epaisseur)

    def courbe(x1, y1, cx, cy, x2, y2, couleur, epaisseur):
        trait(trace((x1, y1), (cx, cy, x2, y2), ferme=False), couleur, epaisseur)

    def ovale(x, y, rx, ry, couleur):
        painter.setBrush(
            QBrush(QColor(couleur) if isinstance(couleur, str) else couleur)
        )
        painter.drawEllipse(QPointF(x, y), rx, ry)

    @contextmanager
    def repere(x, y, e=1.0, angle=0.0, sens=1):
        """Repère local : origine en (x, y), échelle, rotation et miroir."""
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        painter.scale(e * sens, e)
        try:
            yield
        finally:
            painter.restore()

    @contextmanager
    def decoupe(path):
        """Limite le dessin à l'intérieur d'un contour."""
        painter.save()
        painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
        try:
            yield
        finally:
            painter.restore()

    def lisser(points, n=10):
        """Courbe de Catmull-Rom passant par tous les points."""
        pts = [points[0], *points, points[-1]]
        sortie = []
        for p0, p1, p2, p3 in zip(pts, pts[1:], pts[2:], pts[3:]):
            for k in range(n):
                t = k / n
                sortie.append(
                    tuple(
                        0.5
                        * (
                            2 * b
                            + (c - a) * t
                            + (2 * a - 5 * b + 4 * c - d) * t**2
                            + (3 * b - a - 3 * c + d) * t**3
                        )
                        for a, b, c, d in zip(p0, p1, p2, p3)
                    )
                )
        return sortie + [points[-1]]

    def ruban(axe, largeurs, de=-1.0, a=1.0):
        """Bande suivant un axe, de demi-largeur variable, entre deux côtés."""
        n, m = len(axe) - 1, len(largeurs) - 1
        bord_1, bord_2 = [], []
        for i, (x, y) in enumerate(axe):
            xa, ya = axe[max(0, i - 1)]
            xb, yb = axe[min(n, i + 1)]
            d = math.hypot(xb - xa, yb - ya) or 1
            nx, ny = -(yb - ya) / d, (xb - xa) / d
            k = min(int(i / n * m), m - 1)
            t = i / n * m - k
            l = largeurs[k] + (largeurs[k + 1] - largeurs[k]) * t
            bord_1.append((x + nx * l * de, y + ny * l * de))
            bord_2.append((x + nx * l * a, y + ny * l * a))
        return trace(bord_1[0], *bord_1[1:], *bord_2[::-1])

    def vers_soleil(x, y):
        """Direction unitaire du point vers le soleil."""
        dx, dy = SOLEIL[0] - x, SOLEIL[1] - y
        n = math.hypot(dx, dy) or 1
        return dx / n, dy / n

    def bouffees(liste, vif, chaud, ombre):
        """Nuage : silhouette à l'ombre, puis volutes gagnées par la lumière."""
        silhouette = QPainterPath()
        silhouette.setFillRule(Qt.FillRule.WindingFill)
        for x, y, r in liste:
            silhouette.addEllipse(QPointF(x, y), r, r * 0.86)
        remplir(silhouette, ombre)
        with decoupe(silhouette):
            for decalage, rayon, couleur, alpha in (
                (0.22, 1.0, chaud, 175),
                (0.46, 0.6, vif, 190),
            ):
                for x, y, r in liste:
                    ux, uy = vers_soleil(x, y)
                    cx, cy = x + ux * r * decalage, y + (uy * 0.6 - 0.4) * r * decalage
                    g = QRadialGradient(QPointF(cx, cy), r * rayon)
                    g.setColorAt(0, rgba(couleur, alpha))
                    g.setColorAt(0.55, rgba(couleur, alpha * 0.72))
                    g.setColorAt(1, rgba(couleur, 0))
                    ovale(cx, cy, r * rayon, r * rayon, g)
            zone = silhouette.boundingRect()
            painter.fillRect(
                zone,
                degrade(
                    0,
                    zone.top(),
                    0,
                    zone.bottom(),
                    rgba(ombre, 0),
                    rgba(ombre, 30),
                    rgba(ombre, 160),
                ),
            )

    def nuage(x, y, l, h, vif, chaud, ombre, alea, n=26):
        """Cumulus à base plate, de demi-largeur l et de hauteur h."""
        n = n if detail else n // 2
        m = max(7, int(5 * l / h) + 2)
        liste = []
        for i in range(m):  # socle continu
            t = -0.88 + 1.76 * i / (m - 1)
            liste.append(
                (
                    x + t * l,
                    y - (0.05 + 0.08 * alea.random()) * h,
                    0.22 + h * (0.07 + 0.36 * (1 - t * t)),
                )
            )
        for _ in range(n):  # bourgeons
            t = max(-0.8, min(0.8, alea.gauss(0, 0.36)))
            k = 1 - t * t
            liste.append(
                (
                    x + t * l,
                    y - alea.uniform(0.1, 0.9) * h * k**1.6,
                    0.35 + h * alea.uniform(0.26, 0.5) * k,
                )
            )
        liste.sort(key=lambda b: b[1] + b[2] * 0.4)
        bouffees(liste, vif, chaud, ombre)

    def vagues(y1, y2, couleurs, alea, n=420, x1=-3, x2=103):
        """Clapotis en perspective, de l'horizon y1 vers le premier plan y2."""
        lots = {}
        for _ in range(nombre(n)):
            p = alea.random() ** 1.3
            y = y1 + p * (y2 - y1)
            x, l = alea.uniform(x1, x2), 0.5 + p * 4.6 * alea.uniform(0.4, 1.2)
            lot = lots.setdefault((alea.choice(couleurs), int(p * 4)), QPainterPath())
            lot.moveTo(x - l / 2, y)
            lot.quadTo(x, y - 0.3 * p, x + l / 2, y)
        for (c, k), lot in lots.items():
            trait(lot, rgba(c, 105), 0.12 + 0.085 * k)

    def feuillu(x, y, rx, ry, fond, moyen, clair, alea, finesse=1.0):
        """Masse de feuillage en petites touches, éclairée du côté du soleil."""
        ux = vers_soleil(x, y)[0]
        ovale(x, y, rx, ry, fond)
        lots = [[], [], []]
        for _ in range(int(rx * ry * 3.2 * densite) + 6):
            a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * 1.07
            dx, dy = d * math.cos(a), d * math.sin(a)
            v = dx * ux * 0.8 - dy * 0.75 + alea.uniform(-0.4, 0.4)
            t = finesse * alea.uniform(0.75, 1.3)
            lots[2 if v > 0.62 else 1 if v > -0.15 else 0].append(
                (QPointF(x + dx * rx, y + dy * ry), 0.62 * t, 0.42 * t)
            )
        for touches, couleur in zip(lots, (fond, moyen, clair)):
            painter.setBrush(QColor(couleur))
            for touche in touches:
                painter.drawEllipse(*touche)

    def plume(x, y, angle, l, w, couleur, rachis=None):
        """Plume arrondie, pointée dans la direction de l'angle."""
        with repere(x, y, 1, angle):
            remplir(
                trace(
                    (0, 0),
                    (l * 0.25, -w, l * 0.8, -w, l, 0),
                    (l * 0.8, w, l * 0.25, w, 0, 0),
                ),
                couleur,
            )
            if rachis and detail:
                ligne(0, 0, l * 0.92, 0, rachis, 0.05 + 0.02 * l)

    def plumes(axe_1, axe_2, rangs, n, angle, l, w, couleurs, rachis=None):
        """
        Rangées de plumes imbriquées entre deux lignes (listes de points) ; le premier
        rang est posé en dernier, comme sur une aile.
        """
        a1, a2 = lisser(axe_1, 8), lisser(axe_2, 8)
        for r in range(rangs - 1, -1, -1):
            t = r / max(1, rangs - 1)
            c = mix(couleurs[0], couleurs[1], t)
            for i in range(n):
                s = (i + 0.5 * (r % 2)) / n
                x1, y1 = a1[min(len(a1) - 1, int(s * (len(a1) - 1)))]
                x2, y2 = a2[min(len(a2) - 1, int(s * (len(a2) - 1)))]
                plume(
                    x1 + (x2 - x1) * t,
                    y1 + (y2 - y1) * t,
                    angle(s, t) if callable(angle) else angle,
                    l,
                    w,
                    c if (i + r) % 2 else mix(c, couleurs[2], 0.28),
                    rachis,
                )

    def corolle(
        x, y, r, n, angle, bord, coeur, forme=0.5, pointe=0.0, aplati=1.0, ecart=0.0
    ):
        """
        Fleur à n pétales : forme = largeur relative, pointe = 0 (rond) à 1 (aigu),
        ecart = décalage hélicoïdal des pétales.
        """
        painter.save()
        painter.translate(x, y)
        painter.scale(1, aplati)
        painter.rotate(angle)
        g = radial(0, 0, r, coeur, mix(coeur, bord, 0.55), bord, bord)
        w = r * forme
        for i in range(n):
            painter.save()
            painter.rotate(i * 360 / n)
            petale = trace(
                (0, 0),
                (
                    r * 0.25,
                    -w * 0.9,
                    r * (0.72 - 0.1 * pointe),
                    -w,
                    r * (1 - 0.02 * pointe),
                    -w * 0.34 * (1 - pointe),
                ),
                (r * (1.04 + 0.05 * pointe), 0, r, w * (0.42 * (1 - pointe) + ecart)),
                (r * (0.7 - 0.1 * pointe), w * (1 + ecart), r * 0.25, w * 0.9, 0, 0),
            )
            remplir(petale, g)
            if detail and r > 1.2:
                trait(petale, rgba(mix(bord, "#30102A", 0.45), 90), 0.05 + 0.02 * r)
                courbe(
                    r * 0.2,
                    0,
                    r * 0.5,
                    w * 0.12,
                    r * 0.85,
                    0,
                    rgba(mix(bord, "#30102A", 0.3), 70),
                    0.03 + 0.02 * r,
                )
            painter.restore()
        painter.restore()

    def voilier(
        x, y, e, grand="#FFF6E2", foc="#F7B79C", coque="#B53A3E", eau="#0A4668"
    ):
        ovale(x, y + 0.3 * e, 2.6 * e, 0.34 * e, rgba(eau, 130))
        for h in (0.6, 1.6, 2.6):
            ligne(
                x - 0.9 * e,
                y + h * e,
                x + 1.1 * e,
                y + h * e,
                rgba(grand, 120),
                0.2 * e,
            )
        ligne(x, y - 0.4 * e, x, y - 6.6 * e, "#6B4A44", 0.18 * e)
        remplir(
            trace(
                (x + 0.25 * e, y - 6.4 * e),
                (x + 2.0 * e, y - 3.4 * e, x + 2.5 * e, y - 1.1 * e),
                (x + 0.25 * e, y - 1.0 * e),
            ),
            grand,
        )
        remplir(
            trace(
                (x - 0.25 * e, y - 5.7 * e),
                (x - 1.6 * e, y - 3.0 * e, x - 1.9 * e, y - 1.1 * e),
                (x - 0.25 * e, y - 1.0 * e),
            ),
            foc,
        )
        remplir(
            trace(
                (x - 2.3 * e, y - 0.7 * e),
                (x + 2.6 * e, y - 0.8 * e),
                (x + 1.7 * e, y + 0.35 * e),
                (x - 1.6 * e, y + 0.35 * e),
            ),
            coque,
        )
        ligne(x - 2.3 * e, y - 0.7 * e, x + 2.6 * e, y - 0.8 * e, "#FFF3DC", 0.24 * e)

    @contextmanager
    def cadre_drapeau(l, h, x=3.0, y=3.0, lisere="#FFF1D6"):
        """Cartouche arrondi du drapeau, dans le repère du drapeau."""
        painter.save()
        painter.translate(x, y)
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, l, h), 1.3, 1.3)
        trait(fond, lisere, 1.5)
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        try:
            yield
        finally:
            painter.restore()

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Le port de Gustavia -----------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou patte, articulations arrondies."""
        p = ruban(lisser(points, 8), largeurs)
        for k, q in enumerate(points):
            r = largeurs[round(k * (len(largeurs) - 1) / (len(points) - 1))]
            p.addEllipse(QPointF(*q), r, r)
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 50),
            degrade(0, 0, 0, 44, "#1E9ADA", "#6ED2EA", "#D2F6EE", "#FFF2DA"),
        )
        alea = random.Random(4)
        nuage(60.0, 12.6, 9.0, 4.4, "#FFFFFF", "#FFF6EA", "#A2D2EA", alea, 18)
        nuage(12.0, 28.0, 11.0, 4.6, "#FFFFFF", "#FFF6EA", "#A2D2EA", alea, 18)

    def morne(pts, base, tons, graine, n):
        """Colline sèche piquée d'arbustes."""
        axe = lisser(pts, 8)
        forme = trace(*axe, (axe[-1][0], base), (axe[0][0], base))
        haut = min(y for _, y in axe)
        remplir(forme, degrade(0, haut, 0, base, *tons))
        alea = random.Random(graine)
        with decoupe(forme):
            for _ in range(nombre(n)):
                x, y = axe[alea.randrange(len(axe))]
                y += alea.uniform(0.6, 0.9 * (base - haut))
                feuillu(
                    x,
                    y,
                    alea.uniform(1.0, 2.2),
                    alea.uniform(0.6, 1.2),
                    "#1E7E62",
                    "#4EAE62",
                    "#B2DE72",
                    alea,
                    0.6,
                )

    def maison(x, y, l, h, toit="#E2443E", mur="#FFF6E6"):
        """Case à toit rouge."""
        remplir(
            rect(x - l / 2, y - h, l, h),
            degrade(x - l / 2, 0, x + l / 2, 0, mur, mix(mur, "#A28EB2", 0.35)),
        )
        remplir(
            trace(
                (x - 0.62 * l, y - h + 0.2),
                (x - 0.34 * l, y - 1.75 * h),
                (x + 0.34 * l, y - 1.75 * h),
                (x + 0.62 * l, y - h + 0.2),
            ),
            degrade(
                x - l / 2,
                0,
                x + l / 2,
                0,
                mix(toit, "#FFFFFF", 0.16),
                mix(toit, "#5E1E4E", 0.25),
            ),
        )
        for k in (-0.26, 0.26):
            remplir(
                rect(x + k * l - 0.09 * l, y - 0.72 * h, 0.18 * l, 0.42 * h), "#4E8EA8"
            )

    def baie():
        painter.fillRect(
            QRectF(0, 40, 100, 40),
            degrade(0, 40, 0, 72, "#1E8EC2", "#2EBED2", "#8EEADA"),
        )
        morne(
            [(44, 41.0), (52, 38.6), (60, 39.8), (68, 41.0)],
            42,
            ("#6EB2B2", "#8ECEBE"),
            2,
            0,
        )
        morne(
            [(-4, 34.0), (8, 31.6), (18, 35.0), (28, 40.0), (37, 43.6)],
            46,
            ("#7ECA72", "#3E9E6A"),
            3,
            40,
        )
        morne(
            [(62, 43.6), (70, 37.0), (78, 31.0), (86, 30.0), (94, 24.6), (104, 22.0)],
            48,
            ("#8ED272", "#3E9E6A"),
            5,
            60,
        )
        for x, y, l in (
            (3, 44.8, 5.0),
            (10.4, 45.6, 4.6),
            (18.0, 46.4, 5.0),
            (25.4, 47.2, 4.2),
            (31.0, 47.6, 3.6),
        ):
            maison(x, y, l, 0.52 * l)
        for x, y, l in (
            (68.4, 47.6, 3.8),
            (74.6, 47.4, 4.6),
            (81.6, 46.8, 4.8),
            (96.8, 46.0, 5.6),
        ):
            maison(x, y, l, 0.52 * l)
        vagues(43, 72, ("#FFFFFF", "#A2F2EA", "#1E8EBE"), random.Random(9), 380)
        for x, y, e in (
            (60.4, 46.4, 0.9),
            (22.0, 53.6, 1.4),
            (64.6, 54.6, 1.5),
            (30.6, 51.0, 1.0),
        ):
            voilier(x, y, e, "#FFFFFF", "#F2F6FF", "#2E5E9E", "#1E7EA2")

    def clocher(x, y):
        """Clocher suédois : base de pierre, abat-sons de bois, flèche de bardeaux."""
        with repere(x, y):
            remplir(
                rect(-3.8, -7.0, 7.6, 8.0), degrade(-4, 0, 4, 0, "#E2D2C2", "#A28E9A")
            )
            for yy, d in ((-5.0, 0), (-3.0, 1), (-1.0, 0)):
                ligne(-3.8, yy, 3.8, yy, rgba("#7E6A7E", 150), 0.3)
                for k in range(3):
                    ligne(
                        -2.4 + 2.2 * k + d,
                        yy,
                        -2.4 + 2.2 * k + d,
                        yy + 2.0,
                        rgba("#7E6A7E", 150),
                        0.3,
                    )
            remplir(
                rect(-3.2, -13.6, 6.4, 6.8), degrade(-3, 0, 3, 0, "#FFFFFF", "#C2CEDA")
            )
            ovale(0, -10.2, 1.9, 1.9, "#3E5E72")
            ovale(0, -10.2, 1.5, 1.5, "#FFFFFF")
            ligne(0, -10.2, 0, -11.3, "#2E3E52", 0.3)
            ligne(0, -10.2, 0.8, -9.9, "#2E3E52", 0.3)
            remplir(
                trace((-4.2, -13.4), (0, -22.6), (4.2, -13.4)),
                degrade(-4, 0, 4, 0, "#8E9EAE", "#4E5E72"),
            )
            for k in range(1, 5):
                ligne(
                    -0.86 * k,
                    -22.6 + 2.0 * k,
                    0.86 * k,
                    -22.6 + 2.0 * k,
                    rgba("#2E3E52", 110),
                    0.26,
                )
            ovale(0, -22.8, 0.6, 0.6, "#FFD25E")

    def avion():
        """Petit bimoteur qui plonge derrière la colline."""
        for k in range(9):
            t = k / 8
            ovale(
                98 - 12 * t + 3 * t * t, 3.6 + 9.6 * t, 0.34, 0.34, rgba("#FFFFFF", 230)
            )
        with repere(84.0, 17.4, 0.92, -28):
            remplir(
                trace((6.2, -0.8), (10.4, -4.8), (12.0, -4.6), (9.4, 0.4)), "#E2344E"
            )
            fuselage = trace(
                (-7.6, 0.6),
                (-6.8, -1.4, -3.4, -1.9),
                (3.0, -2.0, 10.6, -0.6),
                (10.4, 0.6, 4.0, 1.9),
                (-5.4, 2.8, -7.6, 0.6),
            )
            remplir(fuselage, degrade(0, -2, 0, 2.4, "#FFFFFF", "#E2ECF6", "#8EA6C2"))
            remplir(
                trace((-6.4, -0.5), (-5.0, -1.5, -3.6, -1.6), (-3.8, -0.4)), "#2E4E72"
            )
            for k in range(5):
                ovale(-2.2 + 1.5 * k, -0.5, 0.46, 0.46, "#2E4E72")
            ligne(-5.0, 1.2, 9.0, 0.5, "#E2344E", 0.5)
            remplir(
                trace((-2.6, -1.7), (-6.4, 5.6), (-3.6, 6.0), (1.4, -1.7)),
                degrade(0, -2, 0, 6, "#FFFFFF", "#C2D2E2"),
            )
            remplir(
                trace((-2.0, -1.8), (2.0, -7.0), (4.0, -6.8), (1.6, -1.8)), "#D2DEEA"
            )
            for x, y in ((-6.6, 2.4), (-1.4, -4.4)):
                remplir(
                    trace(
                        (x, y - 0.8),
                        (x + 3.6, y - 0.7),
                        (x + 3.6, y + 0.7),
                        (x, y + 0.8),
                    ),
                    "#5E7A9A",
                )
                ovale(x - 0.4, y, 0.3, 2.2, rgba("#FFFFFF", 200))

    def terrasse():
        painter.fillRect(
            QRectF(0, 69, 100, 26),
            degrade(0, 69, 0, 94, "#FFE8BE", "#F2C692", "#D29A72"),
        )
        remplir(
            trace(
                (-1, 69.4),
                (22, 67.6, 48, 69.2),
                (76, 70.6, 101, 68.6),
                (101, 70.8),
                (76, 72.6, 48, 71.0),
                (22, 69.6, -1, 71.4),
            ),
            rgba("#FFFFFF", 200),
        )
        alea = random.Random(12)
        for _ in range(nombre(90)):
            x, y = alea.uniform(0, 100), alea.uniform(73, 92)
            ovale(
                x,
                y,
                alea.uniform(0.3, 1.0),
                0.22,
                rgba(alea.choice(("#FFFFFF", "#C28E6A")), 130),
            )

    def eventail(x, y, angle, r, tons):
        """Feuille de latanier en éventail."""
        with repere(x, y, r, angle):
            for k in range(13):
                a = -84 + 14 * k
                c = tons[k % 2]
                plume(
                    0,
                    0,
                    a,
                    1.0 - 0.12 * abs(k - 6) / 6,
                    0.075,
                    c,
                    mix(c, "#FFFFFF", 0.4),
                )

    def latanier():
        stipe = ruban(lisser([(4.6, 93), (3.0, 66), (6.0, 42)], 8), (1.9, 1.4, 1.2))
        remplir(stipe, degrade(2, 0, 8, 0, "#D2A27E", "#8E6256"))
        with decoupe(stipe):
            for k in range(16):
                ligne(
                    1.0, 90 - 3.0 * k, 8.0, 89.2 - 3.0 * k, rgba("#5E3E42", 130), 0.36
                )
        for a, r, t in (
            (170, 13.0, ("#1E7E5E", "#2E9562")),
            (10, 14.0, ("#1E7E5E", "#2E9562")),
            (-130, 13.6, ("#2E9562", "#4EB262")),
            (-50, 14.0, ("#2E9562", "#4EB262")),
            (-90, 14.6, ("#4EB262", "#8ED26A")),
            (45, 11.0, ("#2E9562", "#6EC266")),
        ):
            x2, y2 = 6.0 + 5.0 * math.cos(math.radians(a)), 41.6 + 5.0 * math.sin(
                math.radians(a)
            )
            ligne(6.0, 41.6, x2, y2, "#6EA24E", 0.8)
            eventail(x2, y2, a, r * 0.86, t)

    # 1.3 -- La tresseuse ------------------------------------------------------

    PAILLE = ("#FFF2C2", "#F2CE82", "#C28E4E")

    def chapeau(x, y, e, ruban_c, angle=0):
        """Chapeau de paille fine à bord ajouré."""
        with repere(x, y, e, angle):
            ovale(0, 0.8, 11.0, 2.7, "#8E5E4E")
            ovale(0, 0, 11.2, 2.7, degrade(-11, 0, 11, 0, *PAILLE))
            for r in (0.86, 0.72):
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.setPen(QPen(QColor(PAILLE[2]), 0.34, Qt.PenStyle.DashLine))
                painter.drawEllipse(QPointF(0, 0), 11.2 * r, 2.7 * r)
            painter.setPen(Qt.PenStyle.NoPen)
            calotte = trace(
                (-6.0, -0.2),
                (-6.0, -6.2, -3.4, -6.6),
                (0, -7.4, 3.4, -6.6),
                (6.0, -6.2, 6.0, -0.2),
                (0, 1.6, -6.0, -0.2),
            )
            remplir(calotte, degrade(-6, 0, 6, 0, *PAILLE))
            with decoupe(calotte):
                for k in range(5):
                    courbe(
                        -7,
                        -1.8 - 1.2 * k,
                        0,
                        0.2 - 1.2 * k,
                        7,
                        -1.8 - 1.2 * k,
                        rgba(PAILLE[2], 170),
                        0.3,
                    )
                remplir(
                    trace(
                        (-7, -2.4), (0, -0.4, 7, -2.4), (7, -0.4), (0, 1.6, -7, -0.4)
                    ),
                    ruban_c,
                )

    def tresseuse():
        """Assise de face, un chapeau en cours sur les genoux."""
        ovale(43, 91.6, 19, 1.8, rgba("#8E4E4E", 120))
        for s in (-1, 1):
            remplir(
                trace(
                    (43 + 1.6 * s, 89.4),
                    (43 + 3.4 * s, 88.0, 43 + 6.4 * s, 89.6),
                    (43 + 7.6 * s, 91.8, 43 + 4.6 * s, 92.0),
                    (43 + 1.4 * s, 92.0, 43 + 1.6 * s, 89.4),
                ),
                "#5E3A4A",
            )
        robe = trace(
            (33.4, 61.0),
            (43, 57.0, 52.6, 61.0),
            (55.0, 68.0, 57.4, 72.0),
            (62.0, 78.0, 61.4, 90.0),
            (43, 92.6, 24.6, 90.0),
            (24.0, 78.0, 28.6, 72.0),
            (31.0, 68.0, 33.4, 61.0),
        )
        remplir(robe, degrade(24, 0, 62, 0, "#3E7ED2", "#5EA2EA", "#3E72C2", "#2A4E96"))
        with decoupe(robe):
            alea = random.Random(7)
            for _ in range(nombre(70)):
                x, y = alea.uniform(24, 62), alea.uniform(60, 90)
                for a in range(4):
                    ovale(
                        x + 0.42 * math.cos(1.57 * a),
                        y + 0.42 * math.sin(1.57 * a),
                        0.36,
                        0.36,
                        rgba("#FFFFFF", 200),
                    )
            for x1, x2 in ((30, 26.4), (36, 35), (50, 51), (56, 59.6)):
                courbe(x1, 78, (x1 + x2) / 2, 84, x2, 91, rgba("#1E2E6E", 90), 0.7)
        tablier = trace(
            (36.6, 66.0),
            (49.4, 66.0),
            (54.6, 76.0, 54.0, 87.0),
            (43, 89.2, 32.0, 87.0),
            (31.4, 76.0, 36.6, 66.0),
        )
        remplir(tablier, degrade(32, 0, 54, 0, "#FFFFFF", "#FFF6EE", "#D2CEE2"))
        for k in range(11):
            ovale(
                33.0 + 2.0 * k,
                87.6 + 0.9 * math.sin(math.pi * k / 10),
                1.15,
                0.8,
                "#FFFFFF",
            )
        for x1, x2 in ((38.6, 36), (47.4, 50)):
            courbe(x1, 72, (x1 + x2) / 2, 80, x2, 86, rgba("#8E8EB2", 110), 0.5)

    def bras():
        """Manches bleues, mains sur la paille ; brins qui dépassent."""
        alea = random.Random(5)
        for k in range(13):
            a = 30 + 10 * k
            x, y = 43 + 10.6 * math.cos(math.radians(a)), 77.6 + 2.4 * math.sin(
                math.radians(a)
            )
            courbe(
                x,
                y,
                x + 2.4 * math.cos(math.radians(a)),
                y + 3,
                x + alea.uniform(-1, 1) + 3.0 * math.cos(math.radians(a)),
                y + alea.uniform(4.0, 7.4),
                "#F2D28E" if k % 2 else "#FFF2C2",
                0.5,
            )
        chapeau(43, 77.6, 1.0, "#E2344E")
        for s in (-1, 1):
            membre(
                [(43 + 9.0 * s, 63.4), (43 + 14.0 * s, 71.6), (43 + 10.8 * s, 76.0)],
                (3.3, 3.0, 2.0),
                (
                    degrade(43 + 6 * s, 0, 43 + 17 * s, 0, "#5EA2EA", "#2E5EB2")
                    if s > 0
                    else degrade(26, 0, 37, 0, "#5EA2EA", "#3E7ED2")
                ),
            )
            ovale(43 + 10.4 * s, 76.6, 2.1, 0.9, "#FFFFFF")
            with repere(43 + 9.4 * s, 77.8, 1, 24 * s):
                ovale(0, 0, 2.0, 1.6, "#F2BE9E")
                for d in range(4):
                    membre(
                        [
                            (-1.2 * s + 0.0, -0.9 + 0.62 * d),
                            (-3.2 * s, -0.6 + 0.62 * d),
                        ],
                        (0.44, 0.38),
                        "#F2BE9E",
                    )

    def quichenotte():
        """Coiffe-tunnel : le visage est tout au fond."""
        # Bavolet sur les épaules
        remplir(
            trace(
                (30.4, 52.0),
                (27.4, 60.0, 29.0, 66.4),
                (43, 71.6, 57.0, 66.4),
                (58.6, 60.0, 55.6, 52.0),
            ),
            degrade(28, 0, 58, 0, "#F2F2FA", "#FFFFFF", "#D2D6EA", "#A2AACE"),
        )
        for k in range(9):
            x = 30.4 + 3.15 * k
            courbe(
                43 + 0.8 * (x - 43),
                56,
                x,
                61,
                43 + 1.06 * (x - 43),
                67.0 + 1.6 * math.cos((x - 43) / 9),
                rgba("#7E8ABA", 100),
                0.5,
            )
        # Calotte à l'arrière
        remplir(
            trace(
                (28.4, 46.0),
                (26.0, 24.0, 41.0, 22.8),
                (56.0, 22.4, 58.6, 40.0),
                (58.0, 56.0, 43.0, 59.0),
                (30.0, 58.0, 28.4, 46.0),
            ),
            degrade(28, 0, 58, 0, "#E2E6F6", "#FFFFFF", "#C2CAE6"),
        )
        # Bord extérieur et fond du tunnel
        ovale(
            43.4,
            44.6,
            15.8,
            17.6,
            degrade(28, 28, 58, 62, "#FFFFFF", "#F6F6FF", "#B2BADE"),
        )
        ovale(
            43.4,
            44.6,
            14.4,
            16.2,
            radial(42.6, 45.6, 16.6, "#3E3E72", "#6E72A8", "#B2BADE", "#F2F4FF"),
        )
        for k in range(24):
            a = math.radians(15 * k + 7)
            ligne(
                42.6 + 7.4 * math.cos(a),
                45.8 + 8.4 * math.sin(a),
                43.4 + 14.2 * math.cos(a),
                44.6 + 16.0 * math.sin(a),
                rgba("#FFFFFF" if k % 2 else "#5E62A2", 110),
                0.5,
            )
        # Visage
        ovale(42.6, 42.0, 8.0, 7.6, "#E2E2EA")
        for k in range(7):
            courbe(
                35.4 + 2.4 * k,
                41.0,
                37.8 + 1.7 * k,
                36.4,
                42.6,
                34.8,
                rgba("#A2A2BA", 170),
                0.36,
            )
        remplir(
            trace(
                (35.6, 43.6),
                (36.2, 38.4, 42.6, 38.2),
                (49.0, 38.4, 49.6, 43.6),
                (50.0, 53.6, 42.6, 54.6),
                (35.2, 53.6, 35.6, 43.6),
            ),
            radial(41.4, 44.0, 11, "#FFDEC2", "#F6C6A6", "#E2A28A"),
        )
        for s in (-1, 1):
            ovale(
                42.6 + 4.6 * s, 49.4, 1.9, 1.4, rgba("#FF5E7E", 170 if s > 0 else 130)
            )
            ovale(42.6 + 3.1 * s, 45.2, 2.3, 2.3, "#FFFFFF")
            ovale(42.6 + 3.1 * s + 0.75, 45.2, 1.15, 1.2, "#2E5E8E")
            ovale(42.6 + 3.1 * s + 0.8, 45.2, 0.66, 0.7, "#1E1A2E")
            ovale(42.6 + 3.1 * s + 0.5, 44.7, 0.34, 0.34, "#FFFFFF")
            courbe(
                42.6 + 1.4 * s,
                41.6,
                42.6 + 3.2 * s,
                40.0,
                42.6 + 5.2 * s,
                41.6,
                "#B2AEBE",
                0.8,
            )
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor("#C2862E"), 0.44))
            painter.drawEllipse(QPointF(42.6 + 3.1 * s, 45.3), 2.55, 2.5)
            painter.setPen(Qt.PenStyle.NoPen)
        ligne(42.2, 45.0, 43.0, 45.0, "#C2862E", 0.44)
        courbe(42.4, 46.6, 43.6, 48.4, 42.2, 48.6, "#D28A72", 0.5)
        ovale(42.4, 51.4, 1.2, 1.4, "#A22E42")
        ovale(42.4, 52.1, 0.8, 0.6, "#F27E8E")
        # Nœud sous le menton
        for s in (-1, 1):
            remplir(
                trace(
                    (43.2, 62.0),
                    (43.2 + 3.0 * s, 59.4, 43.2 + 5.2 * s, 60.6),
                    (43.2 + 5.0 * s, 64.0, 43.2, 62.0),
                ),
                "#FFFFFF",
            )
            remplir(
                trace(
                    (43.2, 62.0),
                    (43.2 + 2.6 * s, 64.0, 43.2 + 3.0 * s, 67.4),
                    (43.2 + 1.0 * s, 67.0, 43.2, 62.0),
                ),
                "#E2E6F6",
            )
        ovale(43.2, 62.0, 1.0, 1.0, "#D2D6EA")

    # 1.4 -- Le pélican et l'iguane --------------------------------------------

    def pile():
        """Pile de chapeaux, juste assez haute."""
        ovale(80, 91.8, 14, 1.6, rgba("#8E4E4E", 130))
        for k, c in enumerate(("#2E9EC2", "#E2344E", "#2E9E72", "#F2A23E")):
            chapeau(
                80 + (0.7, -0.6, 0.5, 0)[k],
                90.4 - 3.7 * k,
                1.12 - 0.05 * k,
                c,
                (0, 1.6, -1.6, 0)[k],
            )

    def pelican():
        brun, gris, clair = "#5E4E5E", "#8E7E8A", "#C2B2B2"
        # Pattes palmées
        for x in (77.4, 82.6):
            ligne(x, 66, x - 0.4, 72.0, "#3E3642", 1.2)
            remplir(
                trace(
                    (x + 0.6, 71.4), (x - 4.0, 73.2), (x - 1.6, 73.8), (x + 1.8, 73.4)
                ),
                "#3E3642",
            )
        # Queue, corps, ailes
        for a in (4, 16, 28):
            plume(90, 62, a, 9.0, 1.6, brun, gris)
        # Cou en S, puis corps
        membre(
            [(74.4, 58.0), (70.8, 50.0), (75.8, 43.6), (74.0, 37.8)],
            (5.0, 3.4, 2.7, 2.7),
            degrade(69, 0, 79, 0, "#FFF6E2", "#C26E3E", "#7E3E32"),
        )
        corps = trace(
            (69.4, 57.0),
            (72.6, 54.4, 76.4, 51.0),
            (80.0, 48.6, 84.6, 51.2),
            (92.0, 55.0, 94.0, 62.4),
            (90.0, 69.6, 80.0, 69.4),
            (69.6, 68.0, 69.4, 57.0),
        )
        remplir(corps, degrade(70, 50, 92, 68, clair, gris, brun))
        for k in range(6):  # collerette
            plume(
                70.6 + 1.2 * k,
                55.8 - 0.5 * k,
                98 - 9 * k,
                4.6,
                0.95,
                mix("#FFF2DE", clair, k / 5),
            )
        plumes(
            [(77, 53), (85, 54), (91, 60)],
            [(74.6, 58), (82, 62), (90, 64.6)],
            3,
            9,
            34,
            6.4,
            1.3,
            (gris, "#A2929E", clair),
            "#E2D6D2",
        )
        # Nœud papillon
        for s in (-1, 1):
            remplir(
                trace((72.6, 50.6), (72.6 + 4.0 * s, 47.8), (72.6 + 4.0 * s, 53.4)),
                "#E2344E",
            )
        ovale(72.6, 50.6, 1.1, 1.2, "#A21E3E")
        # Bec : poche, puis mandibule ; la pointe touche la joue
        remplir(
            trace(
                (71.6, 38.6),
                (69.6, 47.4, 60.0, 48.4),
                (53.0, 49.4, 48.6, 48.8),
                (58.0, 45.0, 71.6, 38.6),
            ),
            degrade(0, 40, 0, 49, "#E28A5E", "#C25E4E", "#8E3E4E"),
        )
        for k in range(4):
            courbe(
                69.6 - 3.4 * k,
                40.8 + 1.2 * k,
                66.4 - 3.0 * k,
                44.6,
                60.6 - 2.6 * k,
                47.4 + 0.3 * k,
                rgba("#FFD2A2", 100),
                0.4,
            )
        remplir(
            trace(
                (73.0, 35.0),
                (62.0, 40.6, 49.0, 47.2),
                (47.2, 48.4, 47.8, 49.6),
                (50.0, 49.4, 51.4, 48.6),
                (62.0, 44.6, 72.6, 39.6),
            ),
            degrade(48, 0, 73, 0, "#F29E3E", "#FFE2B2", "#D2C2BE"),
        )
        courbe(50.6, 48.6, 62.0, 43.8, 72.4, 39.4, "#7E4E52", 0.4)
        # Tête, œil fermé de bonheur, huppe
        for a in (-24, -6, 12):
            plume(77.0, 34.6, a, 4.6, 0.7, "#FFE8A2")
        remplir(
            trace(
                (71.4, 37.0),
                (71.6, 31.6, 75.6, 31.4),
                (79.8, 31.8, 79.0, 37.0),
                (77.6, 41.4, 73.8, 40.8),
                (71.2, 40.0, 71.4, 37.0),
            ),
            degrade(71, 31, 79, 41, "#FFFFFF", "#FFF2C2", "#F2C67E"),
        )
        courbe(73.4, 35.6, 75.0, 33.8, 76.6, 35.8, "#3E2A3A", 0.7)
        ovale(75.8, 38.0, 1.3, 0.8, rgba("#FF5E7E", 150))

    def coeur(x, y, e, angle=0, c="#F2345E"):
        with repere(x, y, e, angle):
            remplir(
                trace(
                    (0, 3.0),
                    (-4.6, -0.4, -3.0, -2.6),
                    (-1.2, -4.0, 0, -1.6),
                    (1.2, -4.0, 3.0, -2.6),
                    (4.6, -0.4, 0, 3.0),
                ),
                c,
            )
            ovale(-1.6, -1.6, 0.6, 0.5, rgba("#FFFFFF", 180))

    def iguane():
        """Assis sur un panier retourné, bouquet en berne."""
        vert, clair, sombre = "#7E9E72", "#B2C28E", "#4E6A5E"
        with repere(16.4, 92.0):
            ovale(0, 0, 9, 1.4, rgba("#8E4E4E", 130))
            remplir(
                trace((-5.4, -9.0), (5.4, -9.0), (7.4, 0), (0, 1.2, -7.4, 0)),
                degrade(-7, 0, 7, 0, *PAILLE),
            )
            for k in range(1, 5):
                courbe(
                    -5.4 - 0.42 * k,
                    -9 + 1.9 * k,
                    0,
                    -8.2 + 1.9 * k,
                    5.4 + 0.42 * k,
                    -9 + 1.9 * k,
                    rgba(PAILLE[2], 200),
                    0.44,
                )
            # Queue annelée
            axe = lisser(
                [
                    (-3.0, -11.0),
                    (-9.4, -10.0),
                    (-12.6, -4.0),
                    (-7.6, -0.6),
                    (-2.0, -1.2),
                ],
                8,
            )
            remplir(
                ruban(axe, (2.2, 1.7, 1.3, 0.8, 0.2)),
                degrade(0, -12, 0, 0, vert, sombre),
            )
            # Crête dorsale puis corps
            for k in range(9):
                t = k / 8
                plume(
                    -5.0 + 3.4 * t * t,
                    -12.0 - 14.4 * t,
                    200 + 26 * t,
                    3.0,
                    0.5,
                    "#E2D2A2",
                )
            remplir(
                trace(
                    (-5.2, -11.0),
                    (-7.0, -19.0, -2.6, -25.4),
                    (2.0, -27.0, 3.6, -23.0),
                    (6.4, -16.0, 5.0, -9.4),
                    (0, -7.6, -5.2, -11.0),
                ),
                degrade(-6, 0, 5, 0, vert, clair, vert),
            )
            for k in range(5):
                courbe(
                    0.8,
                    -20.6 + 2.2 * k,
                    3.0,
                    -19.8 + 2.2 * k,
                    5.0,
                    -20.4 + 2.2 * k,
                    rgba(sombre, 110),
                    0.4,
                )
            for x in (-3.0, 4.4):
                membre(
                    [(x, -11.4), (x + 2.4, -9.6), (x + 2.0, -6.6)],
                    (2.2, 1.7, 1.0),
                    degrade(0, -13, 0, -6, vert, sombre),
                )
                for d in (-1.0, 0.2, 1.4):
                    membre(
                        [(x + 2.0, -6.4), (x + 2.2 + d * 1.2, -5.0)],
                        (0.5, 0.36),
                        sombre,
                    )
            # Fanon, tête de profil
            remplir(
                trace((1.0, -25.0), (4.4, -21.0, 7.0, -20.4), (8.6, -23.0, 7.4, -26.0)),
                degrade(0, -26, 0, -20, "#E2C2A2", "#B28E82"),
            )
            remplir(
                trace(
                    (-2.6, -26.0),
                    (-2.4, -32.4, 3.4, -32.8),
                    (8.0, -32.6, 11.6, -28.4),
                    (12.0, -26.0, 9.6, -25.4),
                    (3.6, -23.4, -2.6, -26.0),
                ),
                degrade(0, -33, 0, -24, clair, vert),
            )
            remplir(
                trace(
                    (3.4, -26.6),
                    (8.0, -27.4, 11.8, -27.6),
                    (12.0, -25.8, 9.6, -25.2),
                    (4.6, -24.0, 3.4, -26.6),
                ),
                "#FFF2DE",
            )
            ovale(1.0, -26.4, 1.5, 1.5, "#FFE2CE")
            for k in range(4):
                plume(-2.0 + 1.6 * k, -31.2 - 0.4 * k, 236 + 9 * k, 2.4, 0.5, "#E2D2A2")
            courbe(5.8, -25.4, 8.6, -27.4, 11.4, -26.0, "#5E3E42", 0.5)
            ovale(5.2, -29.4, 1.7, 1.7, "#FFFFFF")
            ovale(5.9, -29.4, 0.9, 1.0, "#C2622E")
            ovale(6.0, -29.4, 0.44, 0.7, "#1E1A2E")
            remplir(
                trace((3.2, -31.4), (5.2, -31.6, 7.2, -30.2), (6.4, -29.4, 3.2, -30.2)),
                sombre,
            )
            # Bouquet fané
            for (x1, y1, x2, y2), c in zip(
                (
                    (10.6, -22.4, 13.6, -18.6),
                    (9.4, -23.8, 14.6, -22.6),
                    (8.6, -21.4, 11.0, -14.6),
                ),
                ("#F2467E", "#FF8E3E", "#FFC23E"),
            ):
                courbe(7.2, -14.6, x1, y1 - 2, x2, y2, "#5E9E4E", 0.6)
                with repere(x2, y2, 1, 150):
                    corolle(0, 0, 2.0, 5, 0, c, mix(c, "#FFFFFF", 0.4), 0.5)
            ovale(9.4, -0.9, 0.9, 0.5, "#F2467E")
            membre(
                [(2.0, -21.0), (6.6, -17.4), (7.2, -14.4)],
                (1.7, 1.4, 1.1),
                degrade(0, -22, 0, -13, clair, vert),
            )
            remplir(
                trace((6.0, -14.6), (8.4, -14.6), (7.8, -10.6), (6.2, -10.8)), "#5E9E4E"
            )
            for d in range(3):
                membre(
                    [(6.0, -14.6 + 0.9 * d), (8.4, -14.4 + 0.9 * d)], (0.5, 0.4), vert
                )

    # 1.5 -- Frise et drapeaux -------------------------------------------------

    def frise():
        """Dentelle de paille : arceaux et tresse sur fond lagon."""
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#0E6E82"))
        pas = 100 / 18
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for k in range(-1, 19):
            x = pas * (k + 0.5)
            for y, a in ((93.2, 180), (100.2, 0)):
                painter.setPen(QPen(QColor(PAILLE[1]), 0.5))
                painter.drawArc(
                    QRectF(x - 0.5 * pas, y - 2.0, pas, 4.0), a * 16, 180 * 16
                )
                painter.drawArc(
                    QRectF(x - 0.26 * pas, y - 1.0, 0.52 * pas, 2.0), a * 16, 180 * 16
                )
        painter.setPen(Qt.PenStyle.NoPen)
        for d, c in ((0, PAILLE[2]), (math.pi, PAILLE[0])):
            trait(
                trace(
                    *[
                        (x / 2, 96.7 + 1.25 * math.sin(math.pi * x / pas + d))
                        for x in range(-2, 204)
                    ],
                    ferme=False
                ),
                c,
                0.9,
            )
        for k in range(-1, 19):
            ovale(pas * (k + 0.5), 96.7, 0.62, 0.62, "#FFFFFF")
        ligne(-1, 92.9, 101, 92.9, PAILLE[1], 0.8)

    def saint_barth(l):
        """Drapeau local : armoiries sur fond blanc (repère du blason : 740 de large)."""
        painter.fillRect(QRectF(0, 0, l, l), QColor("#FFFFFF"))
        or_, bleu, rouge = "#E9C51E", "#1650B4", "#D01026"
        with repere(0, 0, l / 740):
            remplir(
                trace(
                    (190, 318),
                    (184, 384, 240, 392),
                    (370, 520, 500, 392),
                    (556, 384, 550, 318),
                    (500, 350, 510, 420),
                    (370, 478, 230, 420),
                    (240, 350, 190, 318),
                ),
                "#F2DEB4",
            )
            trait(trace((250, 420), (370, 478, 490, 420), ferme=False), "#8E6A3E", 12)
            for s in (-1, 1):
                remplir(
                    trace(
                        (370 + 134 * s, 374), (370 + 96 * s, 372), (370 + 100 * s, 402)
                    ),
                    rouge,
                )
                for k in range(6):  # pélican blanc, aile levée
                    with repere(370 + 160 * s, 290, 1, -90 + s * (4 + 15 * k)):
                        for x, w, c in ((0, 21, "#8E94A6"), (3, 14, "#FFFFFF")):
                            plume(x, 0, 0, 172 - 8 * k - 2 * x, w, c)
                for e, c in ((9, "#8E94A6"), (0, "#FFFFFF")):
                    membre(
                        [
                            (370 + 168 * s, 306),
                            (370 + 140 * s, 250),
                            (370 + 164 * s, 200),
                            (370 + 152 * s, 152),
                        ],
                        (30 + e, 30 + e, 13 + e, 16 + e),
                        c,
                    )
                remplir(
                    trace(
                        (370 + 152 * s, 140), (370 + 102 * s, 204), (370 + 146 * s, 172)
                    ),
                    or_,
                )
            remplir(
                trace(
                    (229, 45),
                    (262, 47),
                    (293, 31),
                    (300, 46),
                    (340, 42),
                    (340, 26),
                    (400, 26),
                    (400, 42),
                    (440, 46),
                    (447, 31),
                    (478, 47),
                    (511, 45),
                    (475, 120),
                    (265, 120),
                ),
                or_,
            )
            for x in (272, 370, 468):
                remplir(rect(x - 8, 58, 16, 24), "#5E4E1E")
            ecu = trace(
                (265, 120),
                (475, 120),
                (475, 272),
                (470, 340, 370, 372),
                (270, 340, 265, 272),
            )
            remplir(ecu, bleu)
            painter.fillRect(QRectF(265, 196, 210, 76), QColor(rouge))
            for x in (302, 370, 438):
                ovale(x, 156, 8, 26, or_)
                for s in (-1, 1):
                    ovale(x + 14 * s, 156, 7, 13, or_)
                remplir(rect(x - 17, 163, 34, 7), or_)
            for a in (0, 90, 180, 270):
                with repere(370, 234, 1, a):
                    remplir(trace((0, 0), (-14, -28), (0, -20), (14, -28)), "#FFFFFF")
            for x, y in ((331, 304), (409, 304), (370, 350)):
                remplir(
                    trace(
                        (x - 20, y),
                        (x - 24, y - 24),
                        (x - 10, y - 12),
                        (x, y - 28),
                        (x + 10, y - 12),
                        (x + 24, y - 24),
                        (x + 20, y),
                    ),
                    or_,
                )

    def france(l, h):
        for k, c in enumerate(("#002654", "#FFFFFF", "#CE1126")):
            painter.fillRect(QRectF(k * l / 3, 0, l / 3, h), QColor(c))

    def drapeau():
        """Drapeau local, puis drapeau français."""
        with cadre_drapeau(15.6, 10.4):
            saint_barth(15.6)
        with cadre_drapeau(15.6, 10.4, 21.2):
            france(15.6, 10.4)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        baie()
        avion()
        clocher(93.0, 58.0)
        maison(98.6, 60.0, 7.0, 4.0)
        maison(85.0, 59.0, 8.0, 4.4)
        terrasse()
        latanier()
        tresseuse()
        quichenotte()
        bras()
        pile()
        pelican()
        for x, y, e, a in (
            (63.4, 32.6, 1.0, 12),
            (59.4, 24.6, 0.72, -14),
            (68.0, 25.0, 1.3, 8),
        ):
            coeur(x, y, e, a)
        iguane()
        assombrir_bords("#0E4A6E", 50)
        frise()
        drapeau()
    finally:
        painter.restore()
