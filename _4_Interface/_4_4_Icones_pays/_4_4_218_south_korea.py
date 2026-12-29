################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.218 – Corée du Sud                                                       #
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


def draw_south_korea_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Sur les photos, beaucoup de Coréens disent « kimchi ! » plutôt que « cheese ». Un couple en hanbok
    pose les doigts en cœur devant le palais Gyeongbokgung, un tigre prend la consigne au mot et arrive
    avec un bol bien garni, et la pie appuie sur le bouton : le tigre et la pie sont le duo vedette de
    la peinture populaire coréenne. Automne à Séoul, avec la tour Namsan et la tour Lotte ; frise de
    dancheong, le décor peint des palais.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (30.0, 13.0)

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

    def halo(x, y, rx, ry, couleur, alpha=255):
        """Lueur ou ombre aux bords fondus."""
        painter.save()
        painter.translate(x, y)
        painter.scale(rx, ry)
        g = QRadialGradient(QPointF(0, 0), 1)
        g.setColorAt(0, rgba(couleur, alpha))
        g.setColorAt(0.5, rgba(couleur, alpha * 0.55))
        g.setColorAt(1, rgba(couleur, 0))
        ovale(0, 0, 1, 1, g)
        painter.restore()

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

    def zigzag(x0, y0, x1, y1, n, ecart, alea):
        """Ligne brisée irrégulière d'un point à un autre."""
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        pts = [(x0, y0)]
        for i in range(1, n):
            t, k = i / n + alea.uniform(-0.3, 0.3) / n, alea.uniform(-ecart, ecart)
            pts.append((x0 + (x1 - x0) * t + nx * k, y0 + (y1 - y0) * t + ny * k))
        return pts + [(x1, y1)]

    def etoile(x, y, r, creux=0.382, n=5, angle=-90.0):
        pts = []
        for i in range(2 * n):
            a, k = math.radians(angle + i * 180 / n), r if i % 2 == 0 else r * creux
            pts.append((x + k * math.cos(a), y + k * math.sin(a)))
        return trace(*pts)

    def vers_soleil(x, y):
        """Direction unitaire du point vers le soleil."""
        dx, dy = SOLEIL[0] - x, SOLEIL[1] - y
        n = math.hypot(dx, dy) or 1
        return dx / n, dy / n

    def rayons(x, y, n, portee, couleur, alpha):
        """Rayons de lumière en éventail."""
        for i in range(n):
            a, d = math.radians(i * 360 / n + 6), (0.35 + 0.3 * (i % 3)) / n
            remplir(
                trace(
                    (x, y),
                    (x + portee * math.cos(a - d), y + portee * math.sin(a - d)),
                    (x + portee * math.cos(a + d), y + portee * math.sin(a + d)),
                ),
                rgba(couleur, alpha),
            )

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

    def montagne(
        sommets, base, jour, ombre, alea, neige=None, limite=0.0, rugosite=1.0
    ):
        """
        Massif à facettes : cols et sommets alternés de gauche à droite, chaque pic
        masquant en partie les plus hauts. neige = (jour, ombre), au-dessus de la
        ligne moyenne limite.
        """
        pics = [
            i
            for i, (x, y) in enumerate(sommets)
            if all(sommets[k][1] >= y for k in (i - 1, i + 1) if 0 <= k < len(sommets))
        ]
        for i in sorted(pics, key=lambda i: sommets[i][1]):
            x, y = sommets[i]
            haut = base - y
            cote = -1 if SOLEIL[0] > x else 1  # côté à l'ombre
            bords, pentes = {}, {}
            for s in (-1, 1):
                j = i + s
                xc, yc = (
                    sommets[j]
                    if 0 <= j < len(sommets)
                    else (x + s * haut * 0.4, y + haut * 0.5)
                )
                pentes[s] = max(0.45, min(1.5, abs(xc - x) / max(0.5, yc - y)))
                d = math.hypot(xc - x, yc - y)
                pts = zigzag(x, y, xc, yc, max(3, int(d / 1.2)), 0.3 * rugosite, alea)
                xb = xc + s * 0.75 * pentes[s] * (base - yc)
                bords[s] = (
                    pts
                    + zigzag(
                        xc,
                        yc,
                        xb,
                        base,
                        max(3, int((base - yc) / 1.6)),
                        0.4 * rugosite,
                        alea,
                    )[1:]
                )
            contour = trace(*bords[-1][::-1], *bords[1][1:])
            m = max(4, int(haut / 3.4))
            derive, arete = alea.uniform(-0.1, 0.1) * haut, [(x, y)]
            for k in range(1, m + 1):
                t = k / m
                pli = (
                    (0.03 + 0.1 * t)
                    * haut
                    * alea.uniform(0.4, 1.1)
                    * (1 if k % 2 else -1)
                )
                arete.append((x + derive * t + pli, y + haut * t))
            facettes = []
            for k in range(1, m):
                xk, yk = arete[k]
                s = 1 if k % 2 else -1
                l = (base - yk) * alea.uniform(0.3, 0.75)
                bout = (xk + s * pentes[s] * l * alea.uniform(0.8, 1.1), yk + l)
                facettes.append(
                    (
                        s == cote,
                        trace(
                            (xk, yk),
                            *zigzag(xk, yk, *bout, 4, 0.3 * rugosite, alea)[1:],
                            arete[k + 1]
                        ),
                    )
                )
            for _ in range(nombre(haut * 0.9)):  # couloirs et arêtes secondaires
                s, t = alea.choice((-1, 1)), alea.uniform(0.05, 0.9)
                u, l = alea.uniform(0.1, 0.95), haut * alea.uniform(0.05, 0.16)
                xa, ya = x + s * u * pentes[s] * haut * t, y + haut * t
                facettes.append(
                    (
                        s == cote,
                        trace(
                            (xa, ya),
                            (xa + s * pentes[s] * l, ya + l),
                            (xa + s * pentes[s] * l * 0.45, ya + l * 1.15),
                        ),
                    )
                )

            def relief(c_jour, c_ombre):
                remplir(contour, c_jour)
                remplir(trace(*bords[cote], *arete[::-1]), c_ombre)
                for a_l_ombre, f in facettes:
                    remplir(
                        f,
                        (
                            rgba(mix(c_ombre, c_jour, 0.3), 170)
                            if a_l_ombre
                            else rgba(mix(c_ombre, c_jour, 0.12), 185)
                        ),
                    )

            with decoupe(contour):
                relief(jour, ombre)
                if neige and y < limite:
                    x0, x1 = x - 2 * haut, x + 2 * haut
                    dents, xd, k = [(x0, limite)], x0, 0
                    while xd < x1:
                        k += 1
                        xd += alea.uniform(0.5, 2.4)
                        onde = 1.6 * math.sin(xd * 0.37 + i) + 1.1 * math.sin(xd * 0.9)
                        dents.append(
                            (
                                xd,
                                limite
                                + (
                                    onde
                                    + (1.5 if k % 2 else -1.5) * alea.random() ** 1.5
                                )
                                * rugosite,
                            )
                        )
                    with decoupe(trace((x0, y - 2), (x1, y - 2), *dents[::-1])):
                        relief(*neige)
            lisere = bords[-cote][: max(3, len(bords[-cote]) * 2 // 3)]
            trait(
                trace(*lisere, ferme=False),
                rgba(mix(neige[0] if neige else jour, "#FFFFFF", 0.4), 150),
                0.18,
            )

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

    def branche(points, largeurs, sombre, moyen, clair, graine=1):
        """Branche ou tronc, éclairé d'un côté, avec quelques fibres."""
        axe = lisser(points, 9)
        remplir(ruban(axe, largeurs), sombre)
        remplir(ruban(axe, largeurs, 0.0, 1), moyen)
        remplir(ruban(axe, largeurs, 0.5, 0.95), clair)
        if not detail:
            return
        alea = random.Random(graine)
        fibres = QPainterPath()
        for _ in range(nombre(10 + 1.5 * len(axe))):
            i = alea.randint(0, len(axe) - 4)
            x, y = axe[i]
            xb, yb = axe[min(len(axe) - 1, i + alea.randint(3, 8))]
            d = alea.uniform(-0.7, 0.7) * min(largeurs[0], largeurs[-1])
            fibres.moveTo(x + d, y + d)
            fibres.lineTo(xb + d, yb + d)
        trait(fibres, rgba(sombre, 130), 0.14)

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

    # 1.2 -- Séoul en automne --------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 48, "#1E78CE", "#56AEE6", "#B6E2EE", "#FFF0CC"),
        )
        x, y = SOLEIL
        rayons(x, y, 26, 130, "#FFFFFF", 66)
        halo(x, y, 21, 19, "#FFF3AE", 245)
        ovale(x, y, 4.6, 4.6, "#FFFDE4")
        alea = random.Random(2018)
        for cx, cy, l, h in ((58.0, 9.0, 8.0, 3.0), (72.0, 17.6, 6.4, 2.2)):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFF8EC", "#9CC8E2", alea, 24)

    def montagnes():
        """Le Bugaksan derrière le palais, le Namsan à droite."""
        alea = random.Random(1395)
        montagne(
            (
                (-8, 46),
                (4, 36.4),
                (13, 33),
                (24, 30),
                (33, 21.4),
                (38, 24),
                (46, 31.6),
                (60, 26),
                (72, 34),
                (84, 38),
                (108, 44),
            ),
            48,
            "#9AC2A6",
            "#4E8A92",
            alea,
            rugosite=0.8,
        )
        remplir(
            rect(-1, 32, 102, 18),
            degrade(0, 32, 0, 49, rgba("#F2F4DA", 0), rgba("#FFF3D2", 190)),
        )

    def ville():
        """Immeubles, tour Lotte et tour de Séoul."""
        alea = random.Random(555)
        for k in range(26):
            x = -2 + 4.1 * k + alea.uniform(-0.8, 0.8)
            l, h = alea.uniform(2.6, 3.8), alea.uniform(3.0, 8.4)
            c = alea.choice(("#C8DCE8", "#DDE6EA", "#B4CCE0", "#F0E6D8"))
            remplir(
                rect(x, 48 - h, l, h + 4),
                degrade(x, 0, x + l, 0, mix(c, "#5E7AA6", 0.3), c),
            )
            for j in range(int(h / 1.1)):
                ligne(
                    x + 0.5,
                    48.4 - h + 1.1 * j,
                    x + l - 0.5,
                    48.4 - h + 1.1 * j,
                    rgba("#5E86B2", 120),
                    0.3,
                )
        # Tour Lotte, fuseau de verre
        lotte = trace(
            (73.0, 50),
            (73.4, 34, 75.6, 21.0),
            (76.0, 19.6),
            (76.5, 21.4),
            (76.7, 19.6),
            (77.1, 21.0),
            (79.3, 34, 79.7, 50),
        )
        remplir(
            lotte, degrade(73, 0, 79.7, 0, "#6E9CC2", "#E2F2FA", "#A8CCE2", "#7EAACA")
        )
        with decoupe(lotte):
            for k in range(22):
                ligne(72, 23 + 1.25 * k, 81, 23 + 1.25 * k, rgba("#4E7EAA", 100), 0.22)
            trait(
                trace((76.3, 20), (75.0, 36, 74.9, 50), ferme=False),
                rgba("#FFFFFF", 180),
                0.4,
            )
        # Namsan rougeoyant
        colline = trace(
            (78, 52), (84, 42.0, 91, 40.0), (97, 39.0, 101, 42.0), (101, 54), (78, 54)
        )
        remplir(colline, "#3E7E5A")
        for _ in range(34):
            x = alea.uniform(79, 101)
            y = 41.6 + 0.09 * (x - 92) ** 2 + alea.uniform(0, 8)
            c = alea.choice(
                (
                    ("#8E3A2A", "#D2562E", "#FF8E4E"),
                    ("#A8761E", "#E2A62E", "#FFDA5E"),
                    ("#2E6E4E", "#4E9A5E", "#8EC87E"),
                )
            )
            feuillu(x, y, 2.2, 1.6, *c, alea, 0.7)
        remplir(rect(90.4, 36.4, 7.2, 4.0), degrade(90, 0, 98, 0, "#A2AEC0", "#E6ECF2"))
        remplir(
            trace((93.1, 38), (93.3, 25.6), (94.7, 25.6), (94.9, 38)),
            degrade(93, 0, 95, 0, "#C2CCDA", "#FFFFFF"),
        )
        remplir(
            trace(
                (91.6, 26.0),
                (91.0, 24.0),
                (91.4, 22.0),
                (96.6, 22.0),
                (97.0, 24.0),
                (96.4, 26.0),
            ),
            degrade(91, 0, 97, 0, "#5E6E8A", "#C2CEDC", "#7E8EA8"),
        )
        for y in (22.9, 24.0, 25.1):
            ligne(91.4, y, 96.6, y, rgba("#2E3E5E", 150), 0.34)
        remplir(rect(92.6, 20.8, 2.8, 1.4), "#DCE4EC")
        for k in range(7):
            y1, y2 = 20.8 - 1.5 * k, 20.8 - 1.5 * (k + 1)
            e1, e2 = 0.62 - 0.075 * k, 0.62 - 0.075 * (k + 1)
            remplir(
                trace((94 - e1, y1), (94 - e2, y2), (94 + e2, y2), (94 + e1, y1)),
                "#E23E3E" if k % 2 == 0 else "#FFFFFF",
            )

    # 1.3 -- Le palais Gyeongbokgung -------------------------------------------

    def avant_toit(xc, y, l, h, courbure):
        """Consoles peintes en dancheong, sous la courbe du toit."""
        zone = trace(
            (xc - l, y - courbure),
            (xc - 0.6 * l, y - 0.2, xc, y),
            (xc + 0.6 * l, y - 0.2, xc + l, y - courbure),
            (xc + 0.86 * l, y + h),
            (xc - 0.86 * l, y + h),
        )
        remplir(zone, degrade(0, y - courbure, 0, y + h, "#0E4E4E", "#1E8E7A"))
        with decoupe(zone):
            n = int(l / 0.85)
            for k in range(-n, n + 1):
                x = xc + 0.85 * l / n * k
                haut = y - courbure * (k / n) ** 2 + 0.3
                remplir(
                    trace(
                        (x - 0.42, haut + 0.2),
                        (x + 0.42, haut + 0.2),
                        (x + 0.2, haut + 1.3),
                        (x - 0.2, haut + 1.3),
                    ),
                    "#E2563E" if k % 2 else "#3E9EDA",
                )
                ovale(x, haut + 0.3, 0.3, 0.3, "#FFF2C2")
            ligne(xc - l, y + h - 0.3, xc + l, y + h - 0.3, "#C23A32", 0.8)

    def toit(xc, y1, y2, l1, l2, courbure):
        """Toit à croupes, arêtes blanchies à la chaux, coins relevés."""
        forme = trace(
            (xc - l1, y1),
            (xc, y1 + 0.7, xc + l1, y1),
            (xc + 1.16 * l1, y1 + 0.66 * (y2 - y1), xc + l2, y2 - courbure),
            (xc + l2 - 0.5, y2 - courbure + 1.0),
            (xc + 0.6 * l2, y2 + 0.5, xc, y2 + 0.6),
            (xc - 0.6 * l2, y2 + 0.5, xc - l2 + 0.5, y2 - courbure + 1.0),
            (xc - l2, y2 - courbure),
            (xc - 1.16 * l1, y1 + 0.66 * (y2 - y1), xc - l1, y1),
        )
        remplir(forme, degrade(0, y1, 0, y2, "#8492A8", "#5A667E", "#3A435A"))
        with decoupe(forme):
            n = 26
            for k in range(-n, n + 1):
                t = k / n
                x1, x2 = xc + 0.98 * l1 * t, xc + 1.02 * l2 * t
                courbe(
                    x1,
                    y1,
                    x1 + 0.3 * (x2 - x1),
                    y1 + 0.62 * (y2 - y1),
                    x2,
                    y2 + 1.2,
                    rgba("#1E263A", 150),
                    0.34,
                )
                courbe(
                    x1 + 0.3,
                    y1,
                    x1 + 0.3 + 0.3 * (x2 - x1),
                    y1 + 0.62 * (y2 - y1),
                    x2 + 0.4,
                    y2 + 1.2,
                    rgba("#C2CEDE", 70),
                    0.2,
                )
        trait(
            trace(
                (xc - l2 + 0.3, y2 - courbure + 0.7),
                (xc - 0.6 * l2, y2 + 0.4, xc, y2 + 0.5),
                (xc + 0.6 * l2, y2 + 0.4, xc + l2 - 0.3, y2 - courbure + 0.7),
                ferme=False,
            ),
            "#A8B4C6",
            0.5,
        )
        trait(
            trace((xc - l1 - 0.2, y1), (xc, y1 + 0.7, xc + l1 + 0.2, y1), ferme=False),
            "#E6EAEE",
            1.0,
        )
        for s in (-1, 1):
            trait(
                trace(
                    (xc + s * l1, y1),
                    (
                        xc + 1.16 * s * l1,
                        y1 + 0.66 * (y2 - y1),
                        xc + s * l2,
                        y2 - courbure,
                    ),
                    ferme=False,
                ),
                "#E6EAEE",
                0.8,
            )
            remplir(
                trace(
                    (xc + s * (l1 - 0.7), y1 + 0.3),
                    (xc + s * (l1 - 0.4), y1 - 1.7),
                    (xc + s * (l1 + 0.9), y1 - 1.9),
                    (xc + s * (l1 + 0.6), y1 + 0.5),
                ),
                "#4A556C",
            )
            for k in range(4):  # japsang, figurines gardiennes
                t = 0.66 + 0.09 * k
                px = (1 - t) ** 2 * l1 + 2 * t * (1 - t) * 1.16 * l1 + t * t * l2
                py = (
                    (1 - t) ** 2 * y1
                    + 2 * t * (1 - t) * (y1 + 0.66 * (y2 - y1))
                    + t * t * (y2 - courbure)
                )
                ovale(xc + s * px, py - 0.75, 0.32, 0.55, "#4A556C")

    def palais():
        xc = 48.0
        # Terrasses de pierre et balustrades
        for k, (l, y) in enumerate(((30.0, 57.6), (27.0, 54.0))):
            remplir(
                rect(xc - l, y, 2 * l, 4.4),
                degrade(0, y, 0, y + 4.4, "#F0EADC", "#BEB4A6"),
            )
            for j in range(int(l / 1.5) + 1):
                for s in (-1, 1):
                    remplir(
                        rect(xc + 1.5 * j * s - 0.24, y - 1.9, 0.48, 2.0), "#E6DECC"
                    )
            ligne(xc - l, y - 1.5, xc + l, y - 1.5, "#FFF8EA", 0.44)
            ligne(xc - l, y + 0.2, xc + l, y + 0.2, "#FFFCF2", 0.5)
        # Rez-de-chaussée : colonnes rouges, portes à treillis
        remplir(
            rect(xc - 21.0, 41.0, 42.0, 11.6),
            degrade(0, 41, 0, 52, "#123E44", "#1E5E5A"),
        )
        for k in range(7):
            x = xc - 21.0 + 6.0 * k
            for j in range(3):
                remplir(
                    rect(x + 0.9 + 1.5 * j, 43.6, 1.2, 6.4),
                    degrade(0, 43, 0, 50, "#3EA28A", "#5EC2A2"),
                )
                for q in range(5):
                    ligne(
                        x + 0.9 + 1.5 * j,
                        44.6 + 1.1 * q,
                        x + 2.1 + 1.5 * j,
                        44.6 + 1.1 * q,
                        "#14504E",
                        0.2,
                    )
                ligne(x + 1.5 + 1.5 * j, 43.6, x + 1.5 + 1.5 * j, 50.0, "#14504E", 0.2)
        for k in range(8):
            x = xc - 21.0 + 6.0 * k
            remplir(
                rect(x - 0.6, 40.6, 1.2, 12.2),
                degrade(x - 0.6, 0, x + 0.6, 0, "#8E2A2A", "#DA4E3E", "#A2322E"),
            )
        remplir(rect(xc - 21.6, 52.2, 43.2, 1.9), "#D8CEBC")
        avant_toit(xc, 39.6, 25.0, 3.0, 2.6)
        toit(xc, 33.4, 39.4, 18.6, 27.4, 3.0)
        # Étage
        remplir(rect(xc - 16.4, 30.4, 32.8, 3.4), "#123E44")
        for k in range(17):
            remplir(rect(xc - 15.8 + 1.9 * k, 31.0, 1.3, 2.4), "#3EA28A")
        for k in range(8):
            remplir(rect(xc - 16.6 + 4.6 * k, 30.2, 0.9, 3.6), "#C23A32")
        avant_toit(xc, 28.8, 20.0, 2.4, 2.3)
        toit(xc, 20.4, 28.6, 12.4, 22.6, 2.8)
        # Écriteau
        remplir(rect(xc - 2.5, 29.0, 5.0, 2.9), "#E2B23E")
        remplir(rect(xc - 2.1, 29.4, 4.2, 2.1), "#16202E")
        for k in range(3):
            px = xc - 1.3 + 1.3 * k
            ligne(px - 0.4, 30.0, px + 0.4, 30.0, "#FFE27E", 0.22)
            ligne(px, 29.8, px, 31.2, "#FFE27E", 0.22)
            ligne(px - 0.4, 30.9, px + 0.4, 30.7, "#FFE27E", 0.22)

    def arbres():
        """Ginkgos d'or et érables rouges de part et d'autre."""
        alea = random.Random(11)
        for x, y, r, ton in (
            (3.0, 47.0, 7.0, 1),
            (12.6, 50.0, 5.6, 0),
            (20.0, 53.6, 3.6, 1),
            (80.6, 52.0, 4.8, 1),
            (89.0, 50.0, 6.0, 0),
            (98.0, 49.0, 6.6, 1),
        ):
            ligne(x, y + 0.4 * r, x, 60.0, "#5E3E32", 0.16 * r)
            tons = (
                ("#B2282E", "#E2463A", "#FF8E5E")
                if ton == 0
                else ("#D28E1E", "#F6BE2E", "#FFE97E")
            )
            for dx, dy, q in (
                (0, 0, 1.0),
                (-0.6, 0.35, 0.66),
                (0.6, 0.35, 0.66),
                (0, -0.5, 0.66),
            ):
                feuillu(x + dx * r, y + dy * r, q * r, 0.8 * q * r, *tons, alea, 1.0)

    def cour():
        """Parvis de grandes dalles irrégulières."""
        alea = random.Random(66)
        sol = rect(-1, 60, 102, 35)
        remplir(sol, degrade(0, 60, 0, 93, "#EADCC2", "#DCC6A6", "#BC9E86"))
        with decoupe(sol):
            ys = [60 + 34 * (k / 9) ** 1.6 for k in range(10)]
            for k in range(9):
                y1, y2 = ys[k], ys[k + 1]
                ligne(
                    -1,
                    y1,
                    101,
                    y1 + alea.uniform(-0.2, 0.2),
                    rgba("#8E6E5E", 120),
                    0.2 + 0.04 * k,
                )
                n = 15 - k
                for j in range(n + 1):
                    x = 50 + (j - n / 2) * (112 / n) + alea.uniform(-1, 1)
                    ligne(
                        50 + (x - 50) * 0.96,
                        y1,
                        x,
                        y2,
                        rgba("#8E6E5E", 120),
                        0.2 + 0.04 * k,
                    )
                    if alea.random() < 0.34:
                        remplir(
                            trace(
                                (x + 0.4, y1 + 0.3),
                                (x + 100 / n - 0.4, y1 + 0.3),
                                (x + 100 / n - 0.2, y2 - 0.3),
                                (x + 0.6, y2 - 0.3),
                            ),
                            rgba(alea.choice(("#FFF6E2", "#A2826E")), 70),
                        )
            for _ in range(nombre(46)):
                x, y = alea.uniform(0, 100), alea.uniform(62, 92)
                if alea.random() < 0.5:
                    feuille_ginkgo(x, y, 0.5 + 0.03 * (y - 60), alea.uniform(0, 360))
                else:
                    feuille_erable(
                        x,
                        y,
                        0.5 + 0.03 * (y - 60),
                        alea.uniform(0, 360),
                        alea.choice(("#E2463A", "#F2703E")),
                    )

    def feuille_ginkgo(x, y, r, angle):
        with repere(x, y, r, angle):
            remplir(
                trace(
                    (0, 1.2),
                    (-0.5, 0.2, -1.5, -0.5),
                    (-0.9, -1.4, -0.15, -1.2),
                    (0, -0.7),
                    (0.15, -1.2),
                    (0.9, -1.4, 1.5, -0.5),
                    (0.5, 0.2, 0, 1.2),
                ),
                "#FFCE3E",
            )
            ligne(0, 1.0, 0.2, 2.2, "#D29A1E", 0.24)

    def feuille_erable(x, y, r, angle, couleur):
        with repere(x, y, r, angle):
            pts = []
            for k in range(7):
                a = math.radians(-90 + 44 * (k - 3))
                q = (0.9, 1.4, 1.75, 1.9, 1.75, 1.4, 0.9)[k]
                pts += [
                    (0.62 * math.cos(a - 0.38), 0.62 * math.sin(a - 0.38)),
                    (q * math.cos(a), q * math.sin(a)),
                ]
            remplir(trace(*pts, (0.2, 0.5)), couleur)
            ligne(0, 0.3, 0, 1.9, mix(couleur, "#5E1E1E", 0.3), 0.2)

    # 1.4 -- Le couple en hanbok -----------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def coeur(x, y, e, couleur):
        with repere(x, y, e):
            remplir(
                trace(
                    (0, 1.5),
                    (-2.9, -0.5, -1.5, -1.5),
                    (-0.6, -2.0, 0, -0.8),
                    (0.6, -2.0, 1.5, -1.5),
                    (2.9, -0.5, 0, 1.5),
                ),
                couleur,
            )
            ovale(-0.8, -0.8, 0.34, 0.28, "#FFFFFF")

    def doigts_en_coeur(x, y, sens):
        """Pouce et index croisés, le petit cœur coréen."""
        peau, ombre, clair = "#F6C6A0", "#D2906E", "#FFE0C4"
        with repere(x, y, 1, 0, sens):
            ligne(0.7, -0.6, -0.5, -3.2, peau, 1.15)
            ligne(-0.8, -0.8, 0.5, -3.5, clair, 1.15)
            ovale(0, 0, 1.9, 1.75, radial(-0.4, -0.6, 2.6, clair, peau))
            for k in range(3):
                courbe(
                    -1.3 + 0.1 * k,
                    -0.1 + 0.62 * k,
                    0,
                    0.3 + 0.62 * k,
                    1.3 - 0.1 * k,
                    -0.1 + 0.62 * k,
                    ombre,
                    0.22,
                )
            coeur(0.0, -6.4, 1.15, "#FF3E6E")

    def visage(cheveux):
        """Grand sourire « kiiim-tchi » ; origine au menton."""
        peau, ombre, clair = "#F6C6A0", "#DA9A78", "#FFE4CA"
        for s in (-1, 1):
            ovale(5.0 * s, -5.4, 0.9, 1.4, peau)
        ovale(0, -6.0, 5.1, 6.0, radial(1.2, -7.4, 9.0, clair, peau, ombre))
        for s in (-1, 1):
            ovale(2.1 * s, -6.6, 1.15, 1.35, "#FFFFFF")
            ovale(2.1 * s + 0.3, -6.4, 0.8, 1.0, "#2A1A1E")
            ovale(2.1 * s + 0.05, -6.8, 0.3, 0.32, "#FFFFFF")
            courbe(
                2.1 * s - 1.2, -7.4, 2.1 * s, -8.3, 2.1 * s + 1.2, -7.4, "#2A1A1E", 0.42
            )
            courbe(
                2.1 * s - 1.3, -9.2, 2.1 * s, -9.9, 2.1 * s + 1.3, -9.2, cheveux, 0.46
            )
            ovale(3.5 * s, -4.3, 1.2, 0.75, rgba("#FF6E7E", 130))
        courbe(-0.5, -4.9, 0, -4.5, 0.5, -4.9, ombre, 0.44)
        remplir(
            trace(
                (-2.5, -3.6),
                (0, -2.9, 2.5, -3.6),
                (2.2, -1.2, 0, -1.1),
                (-2.2, -1.2, -2.5, -3.6),
            ),
            "#8E1E2E",
        )
        remplir(
            trace(
                (-2.3, -3.5),
                (0, -2.9, 2.3, -3.5),
                (2.0, -2.2, 0, -2.1),
                (-2.0, -2.2, -2.3, -3.5),
            ),
            "#FFFFFF",
        )

    def fille():
        """Hanbok : veste courte et jupe en cloche ; origine aux pieds."""
        ovale(0, 0.8, 14, 1.8, rgba("#5E3E3E", 110))
        for s in (-1, 1):
            remplir(
                trace(
                    (1.0 * s, 1.0),
                    (1.4 * s, -1.0, 3.6 * s, -0.6),
                    (4.8 * s, 0.4, 4.4 * s, 1.4),
                ),
                "#FFFFFF",
            )
        jupe = trace(
            (-5.2, -28.0),
            (-8.6, -18.0, -13.0, -1.4),
            (-6.6, 1.0, 0, 0.9),
            (6.6, 1.0, 13.0, -1.4),
            (8.6, -18.0, 5.2, -28.0),
        )
        remplir(
            jupe, degrade(-13, 0, 13, 0, "#A81E66", "#E8407E", "#FF7EA2", "#E8407E")
        )
        with decoupe(jupe):
            for k in range(-5, 6):
                courbe(
                    0.86 * k,
                    -28,
                    1.1 * k,
                    -15,
                    2.5 * k,
                    1.4,
                    rgba("#8E0E56", 110),
                    0.42,
                )
                courbe(
                    0.86 * k + 0.4,
                    -28,
                    1.1 * k + 0.6,
                    -15,
                    2.5 * k + 0.9,
                    1.4,
                    rgba("#FFC2D6", 90),
                    0.3,
                )
            for k in range(9):  # fleurs brodées d'or
                x = -11.6 + 2.9 * k
                corolle(
                    x,
                    -3.4 + 0.02 * x * x * -0.6 + 0.4,
                    1.05,
                    5,
                    30 * k,
                    "#FFE27E",
                    "#FFB23E",
                    0.6,
                )
            trait(trace((-14, -1.0), (0, 1.8, 14, -1.0), ferme=False), "#FFD24E", 0.5)
        # Manche basse, main sur la jupe
        remplir(
            trace(
                (4.2, -36.6),
                (10.6, -35.4, 12.6, -26.0),
                (13.2, -22.0),
                (9.0, -20.2),
                (6.4, -24.2, 4.0, -28.4),
            ),
            degrade(4, 0, 13, 0, "#FFF6DE", "#EADCBE"),
        )
        remplir(
            trace((12.4, -26.4), (13.3, -21.9), (9.0, -20.1), (7.8, -22.4)), "#3E8ED2"
        )
        ovale(10.6, -20.2, 1.5, 1.3, "#F6C6A0")
        # Veste
        remplir(
            trace(
                (-4.4, -37.4),
                (0, -38.2, 4.4, -37.4),
                (6.4, -33.0, 5.8, -26.6),
                (0, -25.4, -5.8, -26.6),
                (-6.4, -33.0, -4.4, -37.4),
            ),
            degrade(-6, 0, 6, 0, "#F2E2C2", "#FFFBEE", "#FFF2D6"),
        )
        remplir(ruban([(0, -36.0), (0, -39.6)], (1.9, 1.8)), "#DA9A78")
        trait(
            trace((-2.2, -38.0), (-0.8, -34.4, 1.6, -31.0), ferme=False), "#3E8ED2", 1.5
        )
        trait(
            trace((-2.0, -38.2), (-0.7, -35.0, 0.9, -32.8), ferme=False), "#FFFFFF", 0.7
        )
        trait(
            trace((2.2, -38.0), (1.6, -34.8, 0.9, -32.8), ferme=False), "#FFFFFF", 0.7
        )
        for a, b, c in (
            ((1.6, -31.0), (3.6, -22, 1.8, -11.4), 1.5),
            ((1.2, -31.0), (0.4, -22, -1.2, -14.6), 1.4),
        ):
            trait(trace(a, b, ferme=False), "#D21E4E", c)
        ovale(1.6, -31.0, 1.4, 1.0, "#E23E62")
        # Manche levée, doigts en cœur
        remplir(
            trace(
                (-4.0, -37.0),
                (-7.6, -37.4, -9.4, -41.4),
                (-13.8, -39.6),
                (-14.8, -31.0, -10.0, -27.6),
                (-6.6, -26.6, -4.2, -29.2),
            ),
            degrade(-14, 0, -4, 0, "#FFF6DE", "#FFFFFF", "#F2E2C2"),
        )
        remplir(
            trace((-9.2, -41.0), (-13.7, -39.2), (-14.2, -36.8), (-8.6, -38.8)),
            "#3E8ED2",
        )
        doigts_en_coeur(-11.8, -41.6, -1)
        # Tresse, tête et bijou
        remplir(
            ruban(
                lisser([(4.2, -43.0), (6.6, -36.0), (6.0, -28.6)], 8), (1.9, 1.6, 1.0)
            ),
            "#2A1A24",
        )
        remplir(
            trace((5.0, -29.4), (7.0, -29.4), (7.6, -23.2), (6.0, -24.2), (4.4, -23.2)),
            "#E22E4E",
        )
        ovale(0, -46.2, 6.1, 6.6, "#2A1A24")
        with repere(0, -39.0, 1):
            visage("#2A1A24")
        remplir(
            trace(
                (-5.1, -41.4),
                (-7.4, -52.8, 0, -52.8),
                (7.4, -52.8, 5.1, -41.4),
                (5.0, -48.4, 0, -50.4),
                (-5.0, -48.4, -5.1, -41.4),
            ),
            "#2A1A24",
        )
        courbe(-4.4, -50.0, 0, -52.2, 4.4, -50.0, "#6E4E62", 0.5)
        corolle(0, -50.6, 1.4, 6, 0, "#FFD24E", "#FF6E8E", 0.7)
        for s in (-1, 1):
            ovale(5.6 * s, -43.0, 0.55, 0.7, "#FFD24E")

    def garcon():
        """Grand manteau, chapeau de crin et jugulaire d'ambre ; origine aux pieds."""
        ovale(0, 0.8, 12, 1.7, rgba("#5E3E3E", 110))
        for s in (-1, 1):
            remplir(
                trace((0.8 * s, -9), (6.0 * s, -9), (5.6 * s, -1.6), (1.6 * s, -1.6)),
                degrade(0, -9, 0, -1, "#DCE2EE", "#FFFFFF"),
            )
            remplir(
                trace(
                    (1.0 * s, 0.9),
                    (1.0 * s, -2.0, 3.4 * s, -2.0),
                    (6.8 * s, -1.4, 6.8 * s, 0.9),
                ),
                "#26243A",
            )
        # Manche basse
        remplir(
            trace(
                (-4.6, -39.0),
                (-11.0, -36.6, -12.4, -26.0),
                (-13.4, -20.0),
                (-7.4, -19.0),
                (-6.6, -25.0, -4.4, -29.0),
            ),
            degrade(-13, 0, -4, 0, "#5E9ED2", "#8EC6EA"),
        )
        # Manteau
        manteau = trace(
            (-4.8, -39.6),
            (0, -40.6, 4.8, -39.6),
            (7.2, -35.0, 6.6, -27.0),
            (8.0, -16.0, 10.4, -6.0),
            (0, -3.2, -10.4, -6.0),
            (-8.0, -16.0, -6.6, -27.0),
            (-7.2, -35.0, -4.8, -39.6),
        )
        remplir(
            manteau, degrade(-10, 0, 10, 0, "#6EACDA", "#AEDCF4", "#D6F0FC", "#8EC6EA")
        )
        with decoupe(manteau):
            for x1, x2 in ((-4.0, -7.4), (-1.6, -3.0), (3.6, 6.6), (5.4, 9.0)):
                courbe(x1, -26, x1, -16, x2, -4, rgba("#3E7EB2", 120), 0.45)
            ligne(1.6, -31, 2.2, -4, "#4E8EC2", 0.5)
        remplir(ruban([(0, -38.6), (0, -42.4)], (2.0, 1.9)), "#DA9A78")
        trait(
            trace((-2.4, -40.4), (-0.6, -36.0, 1.8, -31.4), ferme=False), "#FFFFFF", 1.2
        )
        trait(
            trace((2.4, -40.4), (1.6, -37.0, 0.6, -34.0), ferme=False), "#FFFFFF", 1.2
        )
        remplir(rect(-6.7, -29.4, 13.4, 1.7), "#7E2E8E")
        for px, y2 in ((1.0, -15.0), (2.6, -13.0)):
            courbe(1.6, -28.4, px + 1.4, -22, px, y2, "#7E2E8E", 0.7)
            remplir(
                trace(
                    (px - 0.6, y2),
                    (px + 0.6, y2),
                    (px + 0.9, y2 + 3.0),
                    (px - 0.9, y2 + 3.0),
                ),
                "#A24EB2",
            )
        ovale(1.6, -28.6, 1.3, 1.0, "#A24EB2")
        # Manche levée
        remplir(
            trace(
                (4.4, -39.0),
                (8.0, -39.4, 9.4, -43.4),
                (13.8, -41.8),
                (15.2, -32.4, 10.6, -28.6),
                (7.0, -27.4, 4.6, -30.8),
            ),
            degrade(4, 0, 14, 0, "#AEDCF4", "#D6F0FC", "#8EC6EA"),
        )
        remplir(
            trace((9.2, -43.0), (13.7, -41.4), (14.2, -39.4), (8.5, -41.2)), "#FFFFFF"
        )
        doigts_en_coeur(11.6, -43.8, 1)
        # Tête et gat
        ovale(0, -48.6, 5.5, 6.2, "#2A1A24")
        with repere(0, -42.0, 1):
            visage("#2A1A24")
        for s in (-1, 1):
            for k in range(8):  # jugulaire de perles
                t = k / 7
                ovale(
                    s * (5.0 - 4.6 * t * t),
                    -51.0 + 13.0 * t,
                    0.42,
                    0.42,
                    "#FFB23E" if k % 2 else "#D2621E",
                )
        remplir(
            trace(
                (-5.2, -50.0),
                (-5.6, -54.2, 0, -54.2),
                (5.6, -54.2, 5.2, -50.0),
                (0, -52.0, -5.2, -50.0),
            ),
            "#1E1A26",
        )
        ovale(0, -53.0, 11.6, 2.4, rgba("#1A1620", 225))
        ovale(0, -53.3, 11.0, 1.9, rgba("#4E4A5E", 160))
        remplir(
            trace(
                (-4.7, -53.2),
                (-4.0, -61.0),
                (0, -62.0, 4.0, -61.0),
                (4.7, -53.2),
                (0, -52.0, -4.7, -53.2),
            ),
            degrade(-5, 0, 5, 0, "#14121C", "#4A465A", "#1E1A26"),
        )
        ovale(0, -61.0, 4.0, 0.9, "#5A566E")
        trait(trace((-4.7, -54.2), (0, -52.8, 4.7, -54.2), ferme=False), "#7E2E8E", 0.9)

    # 1.5 -- Le tigre au kimchi ------------------------------------------------

    def rayure(x, y, angle, l, w):
        """Zébrure effilée."""
        with repere(x, y, 1, angle):
            remplir(
                trace((0, 0), (0.35 * l, -w, l, 0), (0.4 * l, 0.5 * w, 0, 0)), "#2E1A1E"
            )

    def feuille_de_kimchi(x, y, e):
        """Chou pimenté, côte pâle et bord vert frisé, encore dégoulinant."""
        bord = [
            (0, -4.4),
            (1.8, -4.2),
            (3.0, -2.6),
            (2.5, -0.6),
            (3.7, 1.2),
            (2.9, 3.0),
            (3.9, 4.8),
            (2.5, 6.4),
            (1.6, 7.9),
            (0, 7.0),
            (-1.7, 7.8),
            (-2.6, 6.2),
            (-3.9, 5.0),
            (-2.9, 3.0),
            (-3.7, 1.0),
            (-2.5, -0.6),
            (-3.0, -2.6),
            (-1.8, -4.2),
            (0, -4.4),
        ]
        with repere(x, y, e):
            remplir(
                trace(*lisser(bord, 5)),
                degrade(0, -4, 0, 8, "#E2D28E", "#B2C24E", "#7EA83E"),
            )
            remplir(
                trace(*lisser([(0.78 * a, 0.88 * b - 0.3) for a, b in bord], 5)),
                degrade(-3, 0, 3, 0, "#C2281E", "#F2562E", "#FF8E4E"),
            )
            remplir(
                trace(
                    (-1.5, -4.2),
                    (1.5, -4.2),
                    (0.7, 1.0, 0.1, 6.2),
                    (-0.7, 1.0, -1.5, -4.2),
                ),
                "#FFF6DA",
            )
            for a, b in ((-1.6, 1.9), (0.8, 2.2), (3.0, 2.0)):
                for s in (-1, 1):
                    ligne(0, a, b * s, a + 1.6, "#FFE2B2", 0.34)
            for px, py in (
                (1.7, -2.0),
                (-1.7, 1.2),
                (1.9, 3.2),
                (-1.4, 4.6),
                (1.6, 0.4),
                (-1.8, -1.6),
            ):
                ovale(px, py, 0.34, 0.34, "#8E1216")

    def tigre():
        """Il a entendu « kimchi » et il est venu ; origine aux pieds."""
        roux, clair, ombre, creme = "#F28A2E", "#FFB95E", "#C2561E", "#FFF2DC"
        ovale(0, 0.6, 15, 1.9, rgba("#5E3E3E", 110))
        # Queue
        queue = ruban(
            lisser([(8, -5), (15.4, -3.4), (17.4, -9.0), (14.4, -13.0)], 10),
            (2.0, 2.0, 1.8, 1.5),
        )
        remplir(queue, degrade(8, 0, 18, 0, ombre, roux))
        # Corps
        corps = trace(
            (0, -34),
            (8.6, -34.0, 10.6, -26.0),
            (13.6, -14.0, 11.4, -3.0),
            (6, 0.4, 0, 0.2),
            (-6, 0.4, -11.4, -3.0),
            (-13.6, -14.0, -10.6, -26.0),
            (-8.6, -34.0, 0, -34),
        )
        remplir(corps, degrade(-13, 0, 13, 0, ombre, roux, clair, roux))
        with decoupe(corps):
            ovale(0, -13.0, 7.6, 14.0, degrade(0, -28, 0, 0, "#FFFFFF", creme))
            for s in (-1, 1):
                for y, l in ((-25, 5.4), (-19.6, 5.0), (-14.0, 5.0), (-8.6, 5.4)):
                    rayure(13.4 * s, y, 180 if s > 0 else 0, l, 1.1)
        for s in (-1, 1):
            ovale(6.2 * s, -1.0, 4.8, 2.7, degrade(0, -4, 0, 2, clair, roux))
            for k in range(3):
                courbe(
                    6.2 * s - 1.8 + 1.8 * k,
                    1.2,
                    6.2 * s - 1.7 + 1.7 * k,
                    0.2,
                    6.2 * s - 1.8 + 1.8 * k,
                    -0.6,
                    "#8E3A1E",
                    0.4,
                )
        # Patte au bol
        membre(
            [(8.6, -28.2), (11.8, -19.8), (4.8, -16.6)],
            (3.7, 3.1, 2.7),
            rgba("#A8461A", 120),
        )
        membre(
            [(9.0, -29.0), (12.4, -20.6), (5.0, -17.4)],
            (3.7, 3.1, 2.7),
            degrade(-13, 0, 15, 0, ombre, roux, clair, roux),
        )
        for x, y, a in ((12.4, -27.0, 170), (13.6, -22.6, 176), (11.6, -17.6, -140)):
            rayure(x, y, a, 4.0, 0.9)
        bol(1.4, -17.0)
        ovale(4.6, -14.6, 3.1, 2.4, degrade(0, -17, 0, -12, clair, roux))
        for k in range(3):
            ligne(3.0 + 1.3 * k, -13.6, 2.7 + 1.3 * k, -15.0, "#8E3A1E", 0.36)
        # Patte aux baguettes
        membre(
            [(-8.2, -28.8), (-13.8, -26.0), (-14.0, -35.0)],
            (3.7, 3.1, 2.7),
            rgba("#8E3A16", 110),
        )
        membre(
            [(-8.6, -29.6), (-14.4, -27.0), (-14.6, -35.0)],
            (3.7, 3.1, 2.7),
            degrade(-18, 0, -4, 0, clair, roux, "#DE742A"),
        )
        for x, y, a in ((-17.0, -29.6, 8), (-14.2, -23.9, -72), (-17.0, -33.2, 10)):
            rayure(x, y, a, 3.8, 0.9)
        for k in (0, 1):  # la feuille est pincée entre les deux baguettes
            if k:
                feuille_de_kimchi(-15.0, -49.0, 0.95)
            for c, ep in (("#5E3626", 1.15), ("#F2D6A2", 0.65)):
                ligne(-15.9 + 2.4 * k, -34.0, -15.3 + 0.7 * k, -54.6, c, ep)
        ovale(-14.6, -37.0, 3.1, 2.6, degrade(0, -40, 0, -34, clair, roux))
        for k in range(3):
            ligne(-16.4 + 1.4 * k, -36.0, -16.2 + 1.3 * k, -37.6, "#8E3A1E", 0.36)
        tete_de_tigre()

    def bol(x, y):
        """Bol blanc débordant de kimchi."""
        for dx, dy, e, a in (
            (-2.8, -3.4, 0.62, -34),
            (2.6, -3.6, 0.62, 30),
            (0, -4.2, 0.7, 4),
        ):
            with repere(x + dx, y + dy, e, a):
                feuille_de_kimchi(0, 0, 1)
        coupe = trace(
            (x - 5.8, y - 1.6),
            (x - 5.4, y + 4.2, x - 2.0, y + 4.8),
            (x + 2.0, y + 4.8),
            (x + 5.4, y + 4.2, x + 5.8, y - 1.6),
            (x, y + 0.6, x - 5.8, y - 1.6),
        )
        remplir(coupe, degrade(x - 6, 0, x + 6, 0, "#C2D2E6", "#FFFFFF", "#DCE6F2"))
        trait(
            trace((x - 5.4, y + 0.2), (x, y + 2.4, x + 5.4, y + 0.2), ferme=False),
            "#2E62A8",
            0.6,
        )

    def tete_de_tigre():
        roux, clair, ombre, creme = "#F28A2E", "#FFB95E", "#C2561E", "#FFF2DC"
        with repere(0, -41.0, 1):
            for s in (-1, 1):
                ovale(8.0 * s, -8.8, 3.7, 3.7, "#2E1A1E")
                ovale(8.0 * s, -8.2, 2.5, 2.6, "#FFD6B2")
            tete = trace(
                (0, -11.4),
                (7.0, -11.4, 9.6, -6.0),
                (12.8, -1.4),
                (10.6, 0.2),
                (12.0, 4.0),
                (9.0, 4.2),
                (6.4, 9.4, 0, 9.4),
                (-6.4, 9.4, -9.0, 4.2),
                (-12.0, 4.0),
                (-10.6, 0.2),
                (-12.8, -1.4),
                (-9.6, -6.0),
                (-7.0, -11.4, 0, -11.4),
            )
            remplir(tete, radial(1.6, -4.4, 15.0, clair, roux, ombre))
            with decoupe(tete):
                for s in (-1, 1):
                    ovale(4.1 * s, -4.6, 4.1, 3.6, creme)
                    ovale(9.2 * s, 5.0, 4.0, 4.4, creme)
                    for x, y, a, l in (
                        (12.6, -3.6, 196, 4.0),
                        (12.4, 0.2, 180, 4.2),
                        (11.4, 3.6, 168, 3.8),
                    ):
                        rayure(x * s, y, a if s > 0 else 180 - a, l, 1.0)
            for y, l in ((-10.0, 2.2), (-8.4, 1.7), (-6.9, 1.2)):  # la marque au front
                trait(
                    trace((-l, y + 0.3), (0, y - 0.7, l, y + 0.3), ferme=False),
                    "#2E1A1E",
                    0.9,
                )
            ligne(0, -10.6, 0, -6.4, "#2E1A1E", 0.8)
            # Gros yeux ronds des peintures populaires
            for s in (-1, 1):
                ovale(4.0 * s, -3.2, 3.0, 3.1, "#2E1A1E")
                ovale(
                    4.0 * s,
                    -3.2,
                    2.6,
                    2.7,
                    radial(4.0 * s, -3.2, 2.8, "#FFF27E", "#FFD23E", "#E2A21E"),
                )
                ovale(4.0 * s + 0.5, -2.8, 1.25, 1.5, "#1E1216")
                ovale(4.0 * s + 0.1, -3.5, 0.5, 0.55, "#FFFFFF")
                trait(
                    trace((1.6 * s, -6.8), (4.4 * s, -8.8, 7.2 * s, -6.2), ferme=False),
                    "#2E1A1E",
                    1.0,
                )
            # Museau et sourire
            gueule = trace(
                (-5.4, 3.6),
                (0, 5.4, 5.4, 3.6),
                (4.8, 8.6, 0, 8.7),
                (-4.8, 8.6, -5.4, 3.6),
            )
            remplir(gueule, "#7E1626")
            with decoupe(gueule):
                ovale(0, 8.6, 3.0, 2.0, "#FF7E8E")
                for s in (-1, 1):
                    remplir(
                        trace((3.6 * s, 3.4), (2.2 * s, 3.8), (2.8 * s, 6.6)), "#FFFFFF"
                    )
            for s in (-1, 1):
                ovale(2.6 * s, 2.4, 3.2, 2.3, degrade(0, 0, 0, 5, "#FFFFFF", creme))
                for k in range(3):
                    ovale(
                        2.4 * s + 0.8 * s * k,
                        2.4 + 0.5 * (k % 2),
                        0.22,
                        0.22,
                        "#8E5A3E",
                    )
                for k in range(3):
                    courbe(
                        4.6 * s,
                        2.0 + 0.7 * k,
                        9.0 * s,
                        0.8 + 1.2 * k,
                        14.0 * s,
                        0.2 + 2.0 * k,
                        rgba("#FFFFFF", 230),
                        0.3,
                    )
            remplir(
                trace(
                    (-1.8, -0.2),
                    (0, -0.9, 1.8, -0.2),
                    (1.2, 1.6, 0, 2.0),
                    (-1.2, 1.6, -1.8, -0.2),
                ),
                "#FF7E8E",
            )
            ligne(0, 1.8, 0, 3.4, "#8E3A2E", 0.4)

    # 1.6 -- La photo ----------------------------------------------------------

    def groupe():
        """Les trois modèles, à leur place dans la cour."""
        with repere(39.8, 90.4, 0.95):
            tigre()
        with repere(14.4, 91.2, 0.88):
            fille()
        with repere(63.0, 91.0, 0.88):
            garcon()

    def jarre(x, y, e):
        """Onggi, la jarre où le chou fermente tout l'hiver."""
        with repere(x, y, e):
            ovale(0, 0.4, 11.4, 1.9, rgba("#5E3E3E", 130))
            panse = trace(
                (-6.2, -20.0),
                (-12.8, -16.0, -10.6, -7.0),
                (-9.4, -1.0, -6.6, 0.4),
                (0, 1.8, 6.6, 0.4),
                (9.4, -1.0, 10.6, -7.0),
                (12.8, -16.0, 6.2, -20.0),
            )
            remplir(
                panse,
                degrade(-11, 0, 11, 0, "#3E1E1A", "#8E4A2E", "#C27A4A", "#5E2E22"),
            )
            with decoupe(panse):
                for k in range(4):
                    courbe(
                        -9.0 + 5.4 * k,
                        -8.6,
                        -6.6 + 5.4 * k,
                        -13.4,
                        -4.0 + 5.4 * k,
                        -8.6,
                        rgba("#FFC28E", 110),
                        0.6,
                    )
                trait(
                    trace((-12, -15.0), (0, -12.6, 12, -15.0), ferme=False),
                    rgba("#2E1412", 150),
                    0.5,
                )
                ovale(5.0, -12.0, 1.0, 4.4, rgba("#FFFFFF", 90))
            remplir(
                trace(
                    (-7.6, -20.4),
                    (-7.4, -23.4, 0, -23.6),
                    (7.4, -23.4, 7.6, -20.4),
                    (0, -18.4, -7.6, -20.4),
                ),
                degrade(-8, 0, 8, 0, "#4E2620", "#B26A42", "#6E3626"),
            )
            ovale(0, -23.4, 6.6, 1.5, "#8E4E32")

    def telephone(x, y):
        """Posé sur la jarre ; l'écran montre le cliché."""
        with repere(x, y, 1, -4):
            remplir(
                rect(-4.0, -1.2, 8.0, 2.6),
                degrade(-4, 0, 4, 0, "#8E5636", "#D29A62", "#8E5636"),
            )
            cadre = QPainterPath()
            cadre.addRoundedRect(QRectF(-11.0, -14.4, 22.0, 13.6), 1.6, 1.6)
            remplir(cadre, "#16141E")
            ecran = QPainterPath()
            ecran.addRoundedRect(QRectF(-10.2, -13.6, 20.4, 12.0), 1.0, 1.0)
            with decoupe(ecran):
                painter.fillRect(
                    QRectF(-10.2, -13.6, 20.4, 12.0),
                    degrade(0, -13.6, 0, -2, "#6EB8EA", "#E2F2EA", "#EAD6B2"),
                )
                with repere(-10.3, -21.3, 0.212):
                    palais()
                    groupe()
                painter.fillRect(QRectF(7.0, -13.6, 3.4, 12.0), rgba("#0E0E16", 150))
                ovale(8.7, -7.6, 1.15, 1.15, "#FFFFFF")
                ovale(8.7, -7.6, 0.8, 0.8, "#FF3E4E")
            remplir(rect(-4.8, -14.9, 3.0, 0.7), "#8E8AA2")

    def pie(x, y):
        """Pie bavarde, une patte de chaque côté, le bec sur le déclencheur."""
        noir, bleu, vert = "#16161E", "#1E4E9E", "#2E8E8E"
        with repere(x, y, 1):
            # Longue queue
            for k, c in enumerate((bleu, vert, noir)):
                plume(3.6, -7.4, -66 - 8 * k, 14.6 - 1.4 * k, 1.25, c)
            for px in (-1.6, 1.0):
                ligne(px + 0.4, -4.4, px, -0.4, "#26222E", 0.6)
                for a in (150, 90, 30):
                    t = math.radians(a)
                    ligne(
                        px,
                        -0.4,
                        px + 1.3 * math.cos(t),
                        -0.4 + 0.5 * math.sin(t),
                        "#26222E",
                        0.44,
                    )
            corps = trace(
                *lisser(
                    [
                        (4.6, -7.6),
                        (2.0, -4.4),
                        (-2.6, -4.2),
                        (-5.6, -6.4),
                        (-7.0, -8.4),
                        (-5.0, -11.4),
                        (-1.0, -11.0),
                        (2.4, -9.8),
                        (4.6, -7.6),
                    ],
                    8,
                )
            )
            remplir(corps, "#FFFFFF")
            remplir(
                trace(
                    (-3.0, -10.8),
                    (-8.0, -12.4, -9.4, -7.4),
                    (-7.6, -4.4),
                    (-5.0, -4.6, -3.2, -6.6),
                ),
                noir,
            )
            remplir(
                trace((-2.8, -11.0), (3.0, -11.0, 6.4, -6.6), (2.0, -5.8, -1.6, -7.4)),
                degrade(-3, 0, 7, 0, "#2E6EC2", bleu, noir),
            )
            remplir(
                trace((-3.4, -10.8), (0.4, -11.2, 1.6, -9.6), (-0.6, -8.4, -2.6, -8.8)),
                "#FFFFFF",
            )
            for k in range(3):
                courbe(
                    -0.6 + 0.8 * k,
                    -7.8 - 0.4 * k,
                    2.4 + 0.6 * k,
                    -7.4 - 0.3 * k,
                    5.4,
                    -6.7,
                    "#8EC2F2",
                    0.26,
                )
            ovale(-8.6, -6.6, 3.0, 2.8, radial(-9.2, -7.6, 4.0, "#4E5676", noir))
            remplir(
                trace((-9.4, -5.2), (-11.0, -5.0), (-11.6, -0.4), (-9.0, -3.6)),
                "#3A3644",
            )
            ovale(-9.6, -7.2, 0.9, 0.9, "#FFFFFF")
            ovale(-9.8, -7.0, 0.5, 0.55, "#1E1216")
        for dx, dy in ((-3.4, -1.6), (-4.0, 0.6), (-2.0, -3.2)):
            ligne(
                x - 11.8 + 0.4 * dx,
                y - 0.6 + 0.4 * dy,
                x - 11.8 + dx,
                y - 0.6 + dy,
                "#FFFFFF",
                0.6,
            )

    def chou(x, y, e):
        """Chou chinois et piments, la recette de base."""
        with repere(x, y, e):
            ovale(1, 0.4, 8.6, 1.3, rgba("#5E3E3E", 120))
            for a, l, c in (
                (-28, 8.6, "#4E9E3E"),
                (24, 8.6, "#4E9E3E"),
                (-12, 9.6, "#7EC24E"),
                (10, 9.6, "#7EC24E"),
                (0, 9.0, "#C2E67E"),
            ):
                with repere(-1.0, 0, 1, a):
                    remplir(
                        trace(
                            (-1.6, 0),
                            (-4.4, -0.6 * l, -2.4, -l),
                            (0, -l - 1.8, 2.4, -l),
                            (4.4, -0.6 * l, 1.6, 0),
                        ),
                        c,
                    )
                    remplir(
                        trace(
                            (-1.3, 0),
                            (-1.6, -0.5 * l, -0.2, -0.86 * l),
                            (1.6, -0.5 * l, 1.3, 0),
                        ),
                        "#FAFCEA",
                    )
            for px, py, a in ((5.0, -0.8, -16), (7.0, 0.0, 8)):
                with repere(px, py, 1, a):
                    remplir(
                        trace(
                            (-2.6, -0.8), (1.0, -1.6, 4.4, 0.4), (0.6, 1.4, -2.6, 0.8)
                        ),
                        "#E22A26",
                    )
                    ligne(-2.4, 0, -4.0, -0.7, "#3E8E3E", 0.7)
                    courbe(-1.6, -0.4, 0.6, -0.9, 2.4, -0.1, "#FF9E8E", 0.3)

    def bulle():
        """« Kimtchi ! », en hangeul."""
        forme = QPainterPath()
        forme.addRoundedRect(QRectF(2.4, 20.2, 21.6, 12.4), 5.0, 5.0)
        forme.addPath(trace((9.4, 31.0), (15.6, 31.0), (14.2, 37.0)))
        forme.setFillRule(Qt.FillRule.WindingFill)
        trait(forme, "#2A1A2E", 1.3)
        remplir(forme, "#FFFFFF")
        rouge = "#E22E3E"
        traits = (
            ((4.8, 22.4), (9.0, 22.4), (8.6, 24.8), (6.2, 26.6)),
            ((11.4, 22.0), (11.4, 26.6)),
            ((5.6, 27.8), (11.4, 27.8), (11.4, 30.6), (5.6, 30.6), (5.6, 27.8)),
            ((14.6, 22.2), (16.6, 22.2)),
            ((13.4, 24.4), (17.8, 24.4)),
            ((15.7, 24.4), (15.2, 27.2), (13.2, 29.8)),
            ((15.5, 26.6), (18.0, 29.6)),
            ((19.6, 22.0), (19.6, 30.6)),
        )
        mots = QPainterPath()
        for pts in traits:
            mots.moveTo(*pts[0])
            for q in pts[1:]:
                mots.lineTo(*q)
        trait(mots, rouge, 1.05)
        ligne(22.0, 22.4, 22.0, 27.6, rouge, 1.05)
        ovale(22.0, 30.2, 0.66, 0.66, rouge)

    def erable():
        """Branche d'érable dans le coin."""
        branche(
            [(101, 0.6), (92, 3.0), (84, 2.2), (76, 4.4)],
            (0.9, 0.7, 0.5, 0.2),
            "#4E2E2A",
            "#7E4E3E",
            "#B27E62",
            5,
        )
        alea = random.Random(8)
        for x, y, r in (
            (99, 5.2, 1.9),
            (95.6, 1.4, 1.8),
            (93.6, 6.4, 1.7),
            (89.4, 2.0, 1.8),
            (88.2, 6.4, 1.6),
            (84.6, 4.8, 1.7),
            (81.0, 1.8, 1.6),
            (79.4, 5.6, 1.5),
            (75.2, 4.0, 1.4),
            (98.6, 10.0, 1.6),
        ):
            feuille_erable(
                x,
                y,
                r,
                alea.uniform(-50, 50) + 180,
                alea.choice(("#D22E32", "#F2503A", "#FF7E3E")),
            )
        for x, y, r, a in (
            (66.4, 13.0, 1.1, 40),
            (54.6, 16.0, 0.9, 200),
            (71.0, 28.0, 1.0, 120),
            (28.0, 28.6, 0.9, 300),
            (84.0, 31.6, 1.1, 80),
            (25.4, 20.4, 0.9, 20),
        ):
            feuille_ginkgo(x, y, r, a)

    # 1.7 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Dancheong : lotus et chevrons des poutres royales."""
        remplir(rect(-1, 92.9, 102, 8), "#0E6E62")
        c = 100 / 7
        for k in range(8):
            x = c * k
            for r, coul in ((3.4, "#0A3E4A"), (3.0, "#FFFFFF"), (2.6, "#E2463E")):
                remplir(etoile(x, 96.5, 1.08 * r, 0.8, 8, 22.5), coul)
            for q in range(8):
                plume(x, 96.5, 45 * q, 2.3, 0.62, "#FFB2A2" if q % 2 else "#FFD6C6")
            ovale(x, 96.5, 0.9, 0.9, "#FFD23E")
            m = x + c / 2
            for s in (-1, 1):
                for j, coul in enumerate(
                    ("#FFFFFF", "#2E7ED2", "#FFFFFF", "#F2A23E", "#FFFFFF", "#1EB28E")
                ):
                    a = 3.5 - 0.5 * j
                    remplir(
                        trace(
                            (m, 96.5 - 0.95 * a),
                            (m + s * a, 96.5),
                            (m, 96.5 + 0.95 * a),
                        ),
                        coul,
                    )
            remplir(
                trace((m, 96.0), (m + 0.5, 96.5), (m, 97.0), (m - 0.5, 96.5)), "#E2463E"
            )
        ligne(-1, 92.9, 101, 92.9, "#E2463E", 0.6)

    def drapeau():
        """Taegeukgi : cercle rouge et bleu, quatre trigrammes."""
        l, h = 18.9, 12.6
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#FFFFFF"))
            u = h / 24
            pente = math.degrees(math.atan2(2, 3))
            with repere(l / 2, h / 2, u, pente):
                ovale(0, 0, 6, 6, "#CD2E3A")
                with decoupe(rect(-7, 0, 14, 7)):
                    ovale(0, 0, 6, 6, "#0047A0")
                ovale(-3, 0, 3, 3, "#CD2E3A")
                ovale(3, 0, 3, 3, "#0047A0")
            for sx, sy, barres in (
                (-1, -1, "111"),
                (1, -1, "010"),
                (-1, 1, "101"),
                (1, 1, "000"),
            ):
                angle = math.degrees(math.atan2(2 * sy, 3 * sx))
                with repere(l / 2, h / 2, u, angle):
                    for k in range(3):  # du bord intérieur vers le coin
                        x = 9 + 1.5 * k
                        if barres[k] == "1":
                            remplir(rect(x, -3, 1, 6), "#000000")
                        else:
                            remplir(rect(x, -3, 1, 2.75), "#000000")
                            remplir(rect(x, 0.25, 1, 2.75), "#000000")

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        montagnes()
        ville()
        arbres()
        palais()
        cour()
        groupe()
        chou(76.2, 91.4, 0.8)
        jarre(88.8, 91.2, 0.86)
        telephone(87.4, 70.8)
        pie(92.4, 56.0)
        bulle()
        erable()
        assombrir_bords("#1E2E5E", 50)
        frise()
        drapeau()
    finally:
        painter.restore()
