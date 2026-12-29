################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.025 – Belgique                                                           #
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


def draw_belgium_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    La race blanc-bleu belge porte une mutation naturelle qui lève le frein de la croissance des
    muscles : ces bovins ont l'air de culturistes. En voici un qui soulève l'Atomium comme un
    haltère, encouragé par son entraîneur, un griffon bruxellois qui lui promet une gaufre ; il
    tenait bon, jusqu'à ce que des pigeons voyageurs à chapeau melon viennent se poser dessus. Le
    ciel de plein jour au-dessus d'une place déjà éclairée et les chapeaux melon saluent le peintre
    René Magritte. Autour : la Grand-Place de Bruxelles, son hôtel de ville, son tapis de fleurs et
    un cornet de frites. Frise de pralines.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (22.0, 2.0)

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

    def pelage(points, ecart, l, dx, dy, couleurs, epaisseur, graine, n):
        """Poils courts plantés autour d'une ligne, couchés dans une direction."""
        if not detail:
            return
        alea = random.Random(graine)
        axe = lisser(points, 10)
        lots = [QPainterPath() for _ in couleurs]
        for _ in range(nombre(n)):
            x, y = alea.choice(axe)
            x += alea.uniform(-ecart, ecart)
            y += alea.uniform(-ecart, ecart) * 0.7
            k = alea.uniform(0.6, 1.2) * l
            lot = alea.choice(lots)
            lot.moveTo(x, y)
            lot.quadTo(x + dx * k * 0.6 + 0.1, y + dy * k * 0.4, x + dx * k, y + dy * k)
        for lot, c in zip(lots, couleurs):
            trait(lot, c, epaisseur)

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

    # 1.2 -- Le ciel et la Grand-Place -----------------------------------------

    def membre(points, largeurs, couleur):
        """Bras, patte ou tuyau, articulations arrondies."""
        p = ruban(lisser(points, 8), largeurs)
        for k, q in enumerate(points):
            r = largeurs[round(k * (len(largeurs) - 1) / (len(points) - 1))]
            p.addEllipse(QPointF(*q), r, r)
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 70),
            degrade(0, 0, 0, 60, "#2E8EE2", "#6EBEF2", "#B2E2FA", "#E2F4FF"),
        )
        alea = random.Random(6)
        for x, y, l, h in (
            (36, 12, 9, 3.6),
            (70, 7.6, 8, 3.0),
            (93, 17, 9, 3.8),
            (10, 27.6, 11, 4.2),
            (66, 27, 9, 3.6),
            (38, 35, 10, 3.6),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#F6FAFF", "#B2CEF2", alea, 18)

    def croisees(l, h, colonnes, rangs, couleur):
        """Fenêtres hautes, éclairées de l'intérieur."""
        vitres, meneaux = QPainterPath(), QPainterPath()
        for i in range(colonnes):
            x = -l / 2 + l * (i + 0.5) / colonnes
            w = 0.3 * l / colonnes
            for y1, y2 in rangs:
                vitres.addRect(QRectF(x - w, y1 * h, 2 * w, (y2 - y1) * h))
                meneaux.moveTo(x, y1 * h)
                meneaux.lineTo(x, y2 * h)
                meneaux.moveTo(x - w, (0.6 * y1 + 0.4 * y2) * h)
                meneaux.lineTo(x + w, (0.6 * y1 + 0.4 * y2) * h)
        remplir(vitres, couleur)
        trait(meneaux, "#6E3A5E", 0.18)

    def maison(x, l, h, pignon, mur):
        """Maison de corporation : pilastres dorés, pignon à redents, à volutes ou cintré."""
        dore = "#FFCA5E"
        with repere(x, 67.0):
            d = 0.5 * l
            if pignon == "redents":
                contour = trace(
                    (-d, 0),
                    (-d, -h),
                    (-0.7 * d, -h),
                    (-0.7 * d, -h - 1.8),
                    (-0.42 * d, -h - 1.8),
                    (-0.42 * d, -h - 3.6),
                    (-0.16 * d, -h - 3.6),
                    (-0.16 * d, -h - 5.2),
                    (0.16 * d, -h - 5.2),
                    (0.16 * d, -h - 3.6),
                    (0.42 * d, -h - 3.6),
                    (0.42 * d, -h - 1.8),
                    (0.7 * d, -h - 1.8),
                    (0.7 * d, -h),
                    (d, -h),
                    (d, 0),
                )
                haut = 5.2
            elif pignon == "volutes":
                contour = trace(
                    (-d, 0),
                    (-d, -h),
                    (-0.96 * d, -h - 2.4, -0.5 * d, -h - 2.2),
                    (-0.5 * d, -h - 4.6, -0.2 * d, -h - 4.8),
                    (0, -h - 7.0, 0.2 * d, -h - 4.8),
                    (0.5 * d, -h - 4.6, 0.5 * d, -h - 2.2),
                    (0.96 * d, -h - 2.4, d, -h),
                    (d, 0),
                )
                haut = 5.8
            else:
                contour = trace(
                    (-d, 0),
                    (-d, -h),
                    (-0.6 * d, -h),
                    (-0.6 * d, -h - 2.6),
                    (0, -h - 6.4, 0.6 * d, -h - 2.6),
                    (0.6 * d, -h),
                    (d, -h),
                    (d, 0),
                )
                haut = 4.6
            remplir(
                contour,
                degrade(
                    0,
                    -h - haut,
                    0,
                    0,
                    mix(mur, "#1E2262", 0.6),
                    mur,
                    mix(mur, "#FFB25E", 0.5),
                ),
            )
            trait(contour, dore, 0.34)
            n = 3 if l > 7.4 else 2
            croisees(
                0.9 * l, h, n, ((-0.95, -0.76), (-0.68, -0.48), (-0.4, -0.2)), "#FFEE9E"
            )
            remplir(rect(-0.4, -h - 2.6, 0.8, 1.7), "#FFEE9E")
            for y in (-0.72, -0.44, -0.16, -1.0):
                ligne(-d, y * h, d, y * h, dore, 0.3)
            for k in range(n + 1):
                u = -0.94 * d + 1.88 * d * k / n
                ligne(u, -0.98 * h, u, -0.18 * h, rgba(dore, 190), 0.26)
            for k in range(n):  # rez-de-chaussée en arcades
                u = -d + l * (k + 0.5) / n
                w = 0.34 * l / n
                remplir(
                    trace(
                        (u - w, 0),
                        (u - w, -0.08 * h),
                        (u, -0.18 * h, u + w, -0.08 * h),
                        (u + w, 0),
                    ),
                    "#FFD27E",
                )
            ovale(0, -h - haut - 0.7, 0.62, 0.8, dore)

    def fleche(x, y, l, h, sombre, clair):
        """Clocheton gothique à crochets."""
        remplir(trace((x - l, y), (x, y - h), (x + l, y)), sombre)
        remplir(trace((x, y), (x, y - h), (x + l, y)), clair)
        for k in range(1, 6):
            w = l * (1 - k / 6.4)
            ovale(x - w, y - h * k / 6.4, 0.18, 0.18, sombre)
            ovale(x + w, y - h * k / 6.4, 0.18, 0.18, clair)

    def hotel_de_ville():
        """Façade gothique et beffroi ajouré, saint Michel doré au sommet. Origine au pied de la tour."""
        ombre, pierre, lueur, dore = "#4E3E82", "#A27EA6", "#FFD28E", "#FFCA5E"
        for x1, x2 in ((-17.0, -3.0), (3.0, 20.0)):
            l = x2 - x1
            m = (x1 + x2) / 2
            remplir(
                trace((x1, -17.0), (x1 + 1.4, -24.0), (x2 - 1.4, -24.0), (x2, -17.0)),
                degrade(0, -24, 0, -17, "#262A6E", "#4E4A92"),
            )
            for k in range(4):  # lucarnes
                for y in (-18.4, -20.8):
                    x = x1 + l * (k + 0.5) / 4
                    remplir(trace((x - 0.6, y), (x, y - 1.5), (x + 0.6, y)), dore)
            remplir(
                rect(x1, -17.0, l, 17.0), degrade(0, -17, 0, 0, ombre, pierre, lueur)
            )
            with repere(m, 0):
                croisees(0.96 * l, 17.0, 6, ((-0.94, -0.7), (-0.62, -0.36)), "#FFEE9E")
            for k in range(6):
                x = x1 + l * (k + 0.5) / 6
                remplir(
                    trace(
                        (x - 0.8, 0),
                        (x - 0.8, -2.8),
                        (x, -5.4),
                        (x + 0.8, -2.8),
                        (x + 0.8, 0),
                    ),
                    "#FFE28E",
                )
            for k in range(7):
                ligne(
                    x1 + l * k / 6,
                    -17.4,
                    x1 + l * k / 6,
                    -0.4,
                    rgba("#FFE6BE", 150),
                    0.24,
                )
            for y in (-17.0, -11.4, -5.6):
                ligne(x1, y, x2, y, "#FFE6BE", 0.34)
        for x in (-17.0, 20.0):
            remplir(
                rect(x - 0.9, -20.0, 1.8, 20.0), degrade(0, -20, 0, 0, pierre, lueur)
            )
            fleche(x, -20.0, 1.3, 6.4, ombre, "#D2A2B2")
        # Tour carrée, puis lanterne octogonale, puis flèche de pierre
        remplir(
            rect(-3.4, -28.0, 6.8, 28.0), degrade(-3.4, 0, 3.4, 0, ombre, pierre, lueur)
        )
        with repere(0, 0):
            for y in (-26.4, -20.4, -14.4):
                for x in (-1.5, 1.5):
                    remplir(
                        trace(
                            (x - 0.8, y + 4.6),
                            (x - 0.8, y + 1.2),
                            (x, y - 0.6),
                            (x + 0.8, y + 1.2),
                            (x + 0.8, y + 4.6),
                        ),
                        "#FFEE9E",
                    )
        remplir(
            trace((-1.7, 0), (-1.7, -4.2), (0, -7.0), (1.7, -4.2), (1.7, 0)), "#6E2E4E"
        )
        for x in (-3.4, 3.4):
            fleche(x, -28.0, 0.9, 6.6, ombre, "#D2A2B2")
        remplir(
            rect(-2.3, -40.0, 4.6, 12.2), degrade(-2.3, 0, 2.3, 0, ombre, pierre, lueur)
        )
        for y in (-38.8, -33.4):
            remplir(
                trace(
                    (-1.0, y + 4.4),
                    (-1.0, y + 1.4),
                    (0, y - 0.2),
                    (1.0, y + 1.4),
                    (1.0, y + 4.4),
                ),
                "#FFF2BE",
            )
        for x in (-2.3, 2.3):
            fleche(x, -39.6, 0.6, 4.0, ombre, "#D2A2B2")
        fleche(0, -40.0, 1.9, 15.4, "#6E5A9A", "#F2C2A2")
        for y in (-28.0, -34.0, -40.0):
            ligne(
                -3.0 if y < -30 else -4.0,
                y,
                3.0 if y < -30 else 4.0,
                y,
                "#FFE6BE",
                0.44,
            )
        # Saint Michel, ailes ouvertes, épée levée
        remplir(trace((-0.7, -55.0), (0, -58.2), (0.7, -55.0)), "#FFE28E")
        for s in (-1, 1):
            remplir(
                trace(
                    (0, -57.4),
                    (1.6 * s, -59.4, 2.2 * s, -58.6),
                    (1.8 * s, -56.6, 0, -56.4),
                ),
                "#FFCA5E",
            )
        ovale(0, -58.7, 0.6, 0.62, "#FFE28E")
        ligne(0.5, -57.4, 1.3, -60.6, "#FFF2C2", 0.3)

    def place():
        """Pavés bleus du soir et tapis de bégonias."""
        painter.fillRect(
            QRectF(-1, 66.6, 102, 28),
            degrade(0, 66, 0, 93, "#FFC27E", "#8E6EA2", "#4E4A92", "#34387E"),
        )
        alea = random.Random(3)
        paves = QPainterPath()
        for _ in range(nombre(260)):
            p = alea.random()
            y = 67.4 + 25 * p**1.3
            paves.addRect(
                QRectF(alea.uniform(-2, 100), y, 0.8 + 1.8 * p, 0.22 + 0.5 * p)
            )
        remplir(paves, rgba("#FFDCB2", 56))
        tapis = trace((21, 70.0), (79, 70.0), (101, 94), (-1, 94))
        remplir(tapis, "#1E6E4E")
        with decoupe(tapis):
            for y, h, c in (
                (70.0, 0.9, "#FFD24E"),
                (71.3, 0.9, "#E2344E"),
                (91.0, 2.6, "#FFD24E"),
            ):
                remplir(rect(-2, y, 104, h), c)
            for a, b in (((21, 70), (-1, 94)), ((79, 70), (101, 94))):
                ligne(*a, *b, "#FFD24E", 3.0)
                ligne(*a, *b, "#E2344E", 1.2)
            for y, e, pas, teintes in (
                (75.4, 0.62, 15.4, ("#FF5E8E", "#FFFFFF", "#FFB23E")),
                (84.2, 1.0, 22.6, ("#FFB23E", "#FF4E5E", "#FFFFFF")),
            ):
                for k in (-2, -1, 1, 2):
                    painter.save()
                    painter.translate(50 + k * pas, y)
                    painter.scale(e, 0.4 * e)
                    ovale(0, 0, 10.2, 10.2, teintes[0])
                    ovale(0, 0, 8.6, 8.6, "#1E5E4E")
                    corolle(0, 0, 8.2, 8, 22.5, teintes[1], teintes[2], 0.44, 0.7)
                    ovale(0, 0, 2.6, 2.6, teintes[0])
                    painter.restore()
            for _ in range(nombre(420)):  # touffes de fleurs
                p = alea.random()
                ovale(
                    alea.uniform(0, 100),
                    70 + 24 * p,
                    0.2 + 0.34 * p,
                    0.14 + 0.2 * p,
                    rgba(
                        alea.choice(("#FFFFFF", "#FFE28E", "#FF8EAE", "#0E4E3E")), 130
                    ),
                )

    def lanterne(x, y, h, e):
        halo(x, y - h, 9 * e, 9 * e, "#FFE2A2", 190)
        ligne(x, y, x, y - h, "#1E1A3E", 0.5 * e)
        remplir(
            trace(
                (x - 0.7 * e, y - h),
                (x + 0.7 * e, y - h),
                (x + 1.1 * e, y - h - 2.3 * e),
                (x - 1.1 * e, y - h - 2.3 * e),
            ),
            "#FFF6C2",
        )
        remplir(
            trace(
                (x - 1.4 * e, y - h - 2.2 * e),
                (x, y - h - 3.8 * e),
                (x + 1.4 * e, y - h - 2.2 * e),
            ),
            "#1E1A3E",
        )

    # 1.3 -- L'Atomium ---------------------------------------------------------

    def boule(x, y, r):
        """Sphère d'acier poli : ciel en haut, place illuminée en bas."""
        ovale(
            x,
            y,
            r,
            r,
            radial(
                x - 0.34 * r,
                y - 0.42 * r,
                1.42 * r,
                "#FFFFFF",
                "#DCEEFF",
                "#8EB6E6",
                "#3E5EA6",
                "#1E2E6E",
            ),
        )
        forme = QPainterPath()
        forme.addEllipse(QPointF(x, y), r, r)
        with decoupe(forme):
            remplir(
                trace(
                    (x - 1.1 * r, y + 0.34 * r),
                    (x, y + 0.72 * r, x + 1.1 * r, y + 0.24 * r),
                    (x + r, y + r),
                    (x - r, y + r),
                ),
                rgba("#22307E", 150),
            )
            halo(x + 0.2 * r, y + 0.78 * r, 0.8 * r, 0.3 * r, "#FFC26E", 240)
            if detail:
                joints = QPainterPath()
                for u in (-0.62, 0.0, 0.62):
                    joints.moveTo(x, y - r)
                    joints.quadTo(x + 1.5 * u * r, y, x, y + r)
                    joints.moveTo(x - r, y + u * r)
                    joints.quadTo(x, y + 1.36 * u * r, x + r, y + u * r)
                trait(joints, rgba("#22307E", 74), 0.14)
        ovale(x - 0.36 * r, y - 0.46 * r, 0.26 * r, 0.18 * r, "#FFFFFF")

    def atomium(R, r):
        """Maille cubique du fer posée sur une pointe : neuf boules, vingt tubes. Origine sous la boule basse."""
        noeuds = {"b": (0.0, 0.0, 0.0), "c": (0.0, R, 0.0), "h": (0.0, 2 * R, 0.0)}
        for k in range(3):
            for nom, haut, angle in (
                ("u", 4 / 3 * R, 71 + 120 * k),
                ("v", 2 / 3 * R, 11 + 120 * k),
            ):
                a = math.radians(angle)
                noeuds[f"{nom}{k}"] = (
                    0.943 * R * math.sin(a),
                    haut,
                    0.943 * R * math.cos(a),
                )
        tubes = (
            [("h", f"u{k}") for k in range(3)]
            + [("b", f"v{k}") for k in range(3)]
            + [("c", n) for n in noeuds if n != "c"]
        )
        tubes += [(f"u{k}", f"v{m}") for k in range(3) for m in (k, (k + 1) % 3)]
        dessins = [
            ((noeuds[a][2] + noeuds[b][2]) / 2 - 0.1, "tube", a, b) for a, b in tubes
        ] + [(p[2], "boule", n, n) for n, p in noeuds.items()]
        for z, genre, a, b in sorted(dessins):
            (xa, ya, _), (xb, yb, _) = noeuds[a], noeuds[b]
            q = 1 + 0.1 * z / R
            if genre == "boule":
                boule(xa, -ya, r * q)
            else:
                t = 0.86 * r / math.dist(noeuds[a], noeuds[b])
                xa, ya, xb, yb = (
                    xa + t * (xb - xa),
                    ya + t * (yb - ya),
                    xb + t * (xa - xb),
                    yb + t * (ya - yb),
                )
                ligne(
                    xa,
                    -ya,
                    xb,
                    -yb,
                    mix("#4E669E", "#34488A", 0.5 - 0.5 * z / R),
                    1.5 * q,
                )
                ligne(
                    xa - 0.24,
                    -ya - 0.24,
                    xb - 0.24,
                    -yb - 0.24,
                    mix("#A2BEE6", "#F2FAFF", 0.5 + 0.5 * z / R),
                    0.62 * q,
                )
        return noeuds

    def melon(x, y, e, angle=0.0):
        """Chapeau melon."""
        with repere(x, y, e, angle):
            remplir(
                trace((-1.5, 0.1), (-1.6, -2.3, 0, -2.3), (1.6, -2.3, 1.5, 0.1)),
                degrade(-1.5, 0, 1.5, 0, "#1E1A2E", "#4E4666", "#1E1A2E"),
            )
            remplir(
                ruban(
                    [(-2.4, -0.3), (-1.2, 0.2), (0, 0.32), (1.2, 0.2), (2.4, -0.3)],
                    (0.16, 0.34, 0.34, 0.16),
                ),
                "#1E1A2E",
            )
            ligne(-1.4, -0.4, 1.4, -0.4, "#8E86AE", 0.3)

    def pigeon(x, y, e, sens, vol=False):
        """Pigeon voyageur, bague à la patte, chapeau melon. Origine sous les pattes."""
        gris, fonce = "#8EA2C6", "#4E5E92"
        with repere(x, y, e, 0, sens):
            for d in (-0.4, 0.7):
                ligne(d, -1.4, d + 0.1, 0, "#F2726E", 0.4)
            ligne(0.4, -0.5, 1.1, -0.5, "#FFD24E", 0.44)
            remplir(
                trace((-2.4, -2.4), (-6.2, -1.2), (-6.0, -2.6), (-2.2, -4.2)), fonce
            )
            if vol:  # aile du fond
                plumes(
                    [(0.2, -4.6), (1.8, -4.8)],
                    [(2.6, -7.0), (4.4, -6.8)],
                    2,
                    6,
                    lambda s, t: -74 + 50 * s,
                    5.4,
                    0.8,
                    (fonce, "#6E82B2", "#B2C2E2"),
                )
            remplir(
                trace(
                    (-3.4, -3.2),
                    (-2.4, -5.8, 0.6, -5.4),
                    (1.6, -5.6, 2.0, -7.4),
                    (3.6, -7.2),
                    (4.2, -4.4, 2.8, -2.8),
                    (1.0, -0.6, -1.4, -1.4),
                    (-3.0, -1.8, -3.4, -3.2),
                ),
                degrade(-3, -5, 3, -1, gris, "#C2D2EA"),
            )
            remplir(
                trace(
                    (1.0, -5.6),
                    (1.7, -6.0, 2.0, -7.4),
                    (3.7, -7.2),
                    (4.2, -5.4, 3.5, -4.0),
                    (2.2, -4.2, 1.0, -5.6),
                ),
                degrade(1, -7, 4, -4, "#4EBE9E", "#A25EC2"),
            )
            if vol:
                plumes(
                    [(-2.6, -3.4), (0.8, -4.6)],
                    [(-4.6, -5.4), (-1.6, -7.4)],
                    2,
                    7,
                    lambda s, t: -172 + 70 * s,
                    5.8,
                    0.9,
                    ("#6E82B2", gris, "#E2EAF6"),
                )
            else:
                remplir(
                    trace(
                        (-4.6, -2.0), (-2.4, -5.2, 0.8, -4.4), (0.6, -2.0, -4.6, -2.0)
                    ),
                    "#6E82B2",
                )
                for u in (0.0, 0.9):
                    ligne(-2.8 + u, -2.4, -1.8 + u, -3.9, fonce, 0.4)
            ovale(2.8, -7.8, 1.5, 1.4, gris)
            remplir(trace((4.1, -8.1), (5.9, -7.3), (4.1, -7.1)), "#FFE2B2")
            ovale(3.3, -8.0, 0.52, 0.52, "#FF8E2E")
            ovale(3.4, -8.0, 0.26, 0.28, "#1E1A2E")
            ligne(2.8, -8.5, 3.8, -8.5, fonce, 0.3)
            melon(2.6, -8.8, 0.92, -8)

    # 1.4 -- Le culturiste -----------------------------------------------------

    def frites(x, y, e):
        """Grand cornet de frites, mayonnaise et fourchette de bois."""
        with repere(x, y, e, -4):
            halo(0, 0.6, 9, 1.6, "#1E1A4E", 170)
            alea = random.Random(12)
            for rang in range(3):
                for k in range(9 - rang):
                    u = (k - (8 - rang) / 2) * (1.9 + 0.1 * rang)
                    h = 10.6 - 2.4 * rang - 0.09 * u * u + alea.uniform(-1.6, 1.6)
                    with repere(
                        u * 0.8, -15.6 + rang, 1, 3.6 * u + alea.uniform(-9, 9)
                    ):
                        remplir(
                            rect(-0.95, -h, 1.9, h + 3),
                            degrade(-0.9, 0, 0.9, 0, "#FFE68E", "#FFC23E", "#E2922E"),
                        )
                        remplir(
                            trace(
                                (-0.95, -h),
                                (-0.4, -h - 0.7),
                                (1.4, -h - 0.7),
                                (0.95, -h),
                            ),
                            "#FFF2B2",
                        )
            cornet = trace((-8.6, -16.4), (8.6, -16.4), (2.2, 0), (-2.2, 0))
            remplir(cornet, "#FFFFFF")
            with decoupe(cornet):
                for k, c in ((-1, "#1E1A2E"), (0, "#FFD62E"), (1, "#EF3340")):
                    remplir(
                        trace(
                            (k * 5.8 - 2.9, -17),
                            (k * 5.8 + 2.9, -17),
                            (k * 1.5 + 0.75, 1),
                            (k * 1.5 - 0.75, 1),
                        ),
                        c,
                    )
                remplir(
                    trace((2.6, -17), (10, -17), (4, 1), (1.0, 1)), rgba("#3E1E5E", 60)
                )
            remplir(
                trace(
                    (-8.8, -16.2),
                    (-4.4, -13.6, 0, -13.6),
                    (4.4, -13.6, 8.8, -16.2),
                    (7.6, -13.4),
                    (3.6, -11.8, 0, -11.8),
                    (-3.6, -11.8, -7.6, -13.4),
                ),
                "#FFFFFF",
            )
            remplir(
                trace(
                    (-5.4, -18.0),
                    (-6.0, -22.0, -2.4, -22.4),
                    (-1.6, -25.4, 1.4, -23.4),
                    (4.6, -23.4, 4.4, -20.4),
                    (6.2, -17.4, 2.8, -17.0),
                    (2.0, -14.8, 0.4, -16.6),
                    (-3.4, -15.4, -5.4, -18.0),
                ),
                degrade(-5, -24, 5, -15, "#FFFFFF", "#FFF6D2", "#F2DE9E"),
            )
            ovale(-1.8, -21.0, 1.3, 0.7, "#FFFFFF")
            ligne(3.2, -20.0, 7.8, -28.6, "#D29A5E", 0.9)

    def griffon():
        """Griffon bruxellois : sifflet au cou, serviette, gaufre en récompense."""
        roux, clair, fonce = "#C2683A", "#EE9E5E", "#7E3A2E"
        halo(0, 0.4, 9, 1.6, "#1E1A4E", 170)
        membre([(-4.6, -1.8), (-7.4, -4.0), (-7.0, -7.0)], (1.1, 1.0, 0.7), roux)
        corps = trace(
            (-4.4, 0), (-6.0, -6.4, -3.8, -11.4), (3.8, -11.4), (6.0, -6.4, 4.4, 0)
        )
        remplir(corps, degrade(-5, 0, 5, 0, "#4E8EF2", "#2E62D2", "#1E3E9E"))
        for s in (-1, 1):
            ligne(4.0 * s, -10.6, 4.8 * s, -3.0, "#FFFFFF", 0.6)
            ovale(2.5 * s, -0.2, 2.3, 1.1, roux)
        ligne(0, -10.6, 0, -1.2, "#FFFFFF", 0.36)
        # Oreilles et tête ronde
        for s in (-1, 1):
            remplir(
                trace(
                    (2.6 * s, -20.0),
                    (5.4 * s, -24.2, 7.0 * s, -21.6),
                    (6.8 * s, -18.8, 4.6 * s, -17.4),
                ),
                fonce,
            )
        ovale(0, -16.6, 5.8, 5.4, degrade(-5, -20, 5, -12, clair, roux))
        if detail:
            pelage(
                [(-3.6, -20.6), (0, -21.4), (3.6, -20.6)],
                0.7,
                2.0,
                0.1,
                -0.7,
                (clair, roux, fonce),
                0.34,
                5,
                46,
            )
        # Moustache et barbe en broussaille
        alea = random.Random(7)
        barbe = trace(
            (-4.6, -15.6),
            (-6.4, -10.4, -2.6, -9.2),
            (0, -7.4, 2.6, -9.2),
            (6.4, -10.4, 4.6, -15.6),
            (0, -17.6, -4.6, -15.6),
        )
        remplir(barbe, fonce)
        for k in range(nombre(54)):
            s = 1 if k % 2 else -1
            x, y = s * alea.uniform(0.3, 3.8), alea.uniform(-15.4, -11.8)
            courbe(
                x,
                y,
                x + 1.0 * s,
                y + 0.9,
                x + 1.4 * s,
                y + 2.8,
                alea.choice((clair, roux, "#FFC28E")),
                0.38,
            )
        remplir(
            trace(
                (-1.8, -12.6),
                (0, -11.9, 1.8, -12.6),
                (1.4, -10.4, 0, -10.4),
                (-1.4, -10.4, -1.8, -12.6),
            ),
            "#5E1230",
        )
        ovale(0, -15.0, 1.4, 0.9, "#1E1626")
        ovale(-0.4, -15.3, 0.4, 0.22, "#FFFFFF")
        for x in (-2.7, 2.7):
            ovale(x, -17.4, 1.5, 1.6, "#1E1626")
            ovale(x - 0.5, -18.0, 0.55, 0.6, "#FFFFFF")
            courbe(x - 1.6, -19.6, x, -20.4 + 0.2 * abs(x), x + 1.6, -19.6, clair, 0.6)
        # Sifflet, bras tendu avec la gaufre
        courbe(-3.2, -10.4, 0, -6.4, 3.2, -10.4, "#FFD24E", 0.3)
        ovale(0, -7.6, 1.0, 0.8, "#E2EAF6")
        membre([(3.8, -9.4), (6.6, -7.0), (8.4, -9.2)], (1.6, 1.3, 1.2), "#2E62D2")
        ovale(8.8, -10.0, 1.3, 1.2, clair)
        membre(
            [(-3.8, -9.4), (-8.0, -10.6), (-10.0, -15.4)], (1.6, 1.4, 1.2), "#4E8EF2"
        )
        ovale(-10.4, -16.6, 1.4, 1.3, clair)
        with repere(-11.0, -21.4, 1, -10):
            gaufre = QPainterPath()
            gaufre.addRoundedRect(QRectF(-4.2, -5.2, 8.4, 10.0), 1.1, 1.1)
            remplir(gaufre, degrade(-4, -5, 4, 5, "#FFD27E", "#E29A3E", "#B2662E"))
            for i in range(3):
                for j in range(4):
                    remplir(rect(-3.5 + 2.5 * i, -4.5 + 2.3 * j, 1.9, 1.7), "#A2562A")
                    remplir(rect(-3.2 + 2.5 * i, -4.0 + 2.3 * j, 1.6, 1.2), "#D28636")
            for x, y, q in ((-1.6, -3.4, 2.0), (1.2, -3.6, 2.2), (-0.2, -5.4, 1.9)):
                ovale(x, y, q, 0.86 * q, "#FFFFFF")
            remplir(
                trace(
                    (-1.4, -7.4),
                    (-1.6, -9.6, 0.2, -9.6),
                    (2.0, -9.6, 1.8, -7.4),
                    (1.0, -5.4, 0.2, -5.0),
                    (-0.8, -5.4, -1.4, -7.4),
                ),
                "#F22E4E",
            )
            remplir(
                trace((-1.4, -9.2), (0.2, -10.6), (1.8, -9.2), (0.2, -8.6)), "#4EB25E"
            )

    def taureau():
        """Blanc-bleu belge debout, bras levés sous la boule du bas. Origine entre les sabots."""
        blanc, bleu, ombre, sabot = "#FFFFFF", "#7E92BE", "#B6C2E2", "#2E2442"
        halo(0, 0.4, 15, 2.2, "#1E1A4E", 190)
        # Jambes massives, en flexion
        for s in (-1, 1):
            membre(
                [(5.2 * s, -12.6), (9.8 * s, -7.6), (8.6 * s, -2.4)],
                (6.0, 4.0, 2.5),
                degrade(4 * s, 0, 13 * s, 0, blanc, ombre),
            )
            courbe(7.4 * s, -11.0, 10.6 * s, -9.4, 10.2 * s, -6.0, rgba(bleu, 150), 0.4)
            remplir(
                trace(
                    (5.8 * s, -2.8),
                    (11.4 * s, -2.8),
                    (12.2 * s, 0.3),
                    (8.8 * s, 0.3),
                    (8.6 * s, -1.2),
                    (8.3 * s, 0.3),
                    (5.0 * s, 0.3),
                ),
                sabot,
            )
        # Torse en V
        torse = trace(
            (-5.0, -34.0),
            (-12.6, -34.0, -14.6, -27.6),
            (-14.0, -20.4, -7.2, -15.6),
            (-7.4, -13.0, -8.4, -10.6),
            (0, -7.6, 8.4, -10.6),
            (7.4, -13.0, 7.2, -15.6),
            (14.0, -20.4, 14.6, -27.6),
            (12.6, -34.0, 5.0, -34.0),
        )
        remplir(torse, degrade(-14, 0, 14, 0, ombre, blanc, blanc, ombre))
        with decoupe(torse):
            ovale(12.0, -22.0, 5.0, 4.4, rgba(bleu, 190))
            ovale(-13.0, -29.0, 3.4, 3.4, rgba(bleu, 170))
            for s in (-1, 1):  # dorsaux
                courbe(
                    9.4 * s,
                    -21.0,
                    11.6 * s,
                    -22.6,
                    12.6 * s,
                    -25.6,
                    rgba(bleu, 170),
                    0.5,
                )
        for s in (-1, 1):  # pectoraux
            ovale(
                5.0 * s,
                -25.4,
                5.9,
                4.9,
                degrade(0, -30, 0, -20.6, blanc, "#F2F6FF", ombre),
            )
            courbe(
                0.7 * s, -21.6, 5.4 * s, -18.8, 10.4 * s, -23.2, rgba(bleu, 200), 0.5
            )
        remplir(
            trace((-3.2, -27.0), (3.2, -27.0), (1.6, -19.4), (-1.6, -19.4)),
            degrade(0, -27, 0, -19.4, blanc, ombre),
        )
        courbe(0, -27.6, 0.3, -23.0, 0, -19.0, rgba(bleu, 200), 0.5)
        # Maillot d'haltérophile noir, jaune, rouge
        maillot = trace(
            (-5.0, -31.0),
            (-3.4, -31.0),
            (-2.8, -22.6, 0, -20.0),
            (2.8, -22.6, 3.4, -31.0),
            (5.0, -31.0),
            (5.6, -23.0, 9.0, -18.0),
            (7.2, -15.8),
            (11.4, -14.0, 13.6, -9.4),
            (9.4, -8.0, 5.8, -4.8),
            (3.0, -6.4, 0, -8.6),
            (-3.0, -6.4, -5.8, -4.8),
            (-9.4, -8.0, -13.6, -9.4),
            (-11.4, -14.0, -7.2, -15.8),
            (-9.0, -18.0),
            (-5.6, -23.0, -5.0, -31.0),
        )
        remplir(maillot, "#FFD62E")
        with decoupe(maillot):
            remplir(trace((-14, -33), (-2.6, -33), (-2.6, -5), (-14, -5)), "#221E32")
            remplir(trace((14, -33), (2.6, -33), (2.6, -5), (14, -5)), "#EF3340")
            halo(9, -12, 5, 8, "#5E0E2E", 120)
        ceinture = trace(
            (-8.0, -17.2), (0, -15.4, 8.0, -17.2), (7.8, -13.0), (0, -11.0, -7.8, -13.0)
        )
        remplir(ceinture, degrade(-8, 0, 8, 0, "#7E3E2E", "#C2763E", "#7E3E2E"))
        remplir(rect(-1.9, -16.0, 3.8, 3.8), "#FFE28E")
        remplir(rect(-1.1, -15.2, 2.2, 2.2), "#A25A32")
        # Bras gonflés, sabots sous la boule
        for s in (-1, 1):
            membre(
                [
                    (10.8 * s, -29.6),
                    (17.2 * s, -36.4),
                    (12.6 * s, -42.4),
                    (6.0 * s, -47.0),
                ],
                (5.0, 3.9, 3.2, 2.0),
                degrade(6 * s, 0, 20 * s, 0, blanc, blanc, ombre),
            )
            ovale(15.0 * s, -32.4, 3.6, 3.4, blanc)  # biceps
            courbe(
                12.0 * s, -31.6, 13.8 * s, -28.6, 17.2 * s, -29.8, rgba(bleu, 210), 0.5
            )
            courbe(
                15.4 * s, -36.0, 14.8 * s, -38.6, 12.8 * s, -40.4, rgba(bleu, 170), 0.4
            )
            courbe(
                7.2 * s, -30.4, 9.0 * s, -33.0, 12.0 * s, -33.4, rgba(bleu, 170), 0.44
            )
            with repere(5.4 * s, -47.6, 1, 34 * s, s):
                remplir(
                    trace(
                        (-2.4, 0.9),
                        (-2.9, -2.6),
                        (-0.3, -3.4),
                        (0, -1.6),
                        (0.3, -3.4),
                        (2.9, -2.6),
                        (2.4, 0.9),
                    ),
                    sabot,
                )
        ovale(16.6, -37.0, 2.4, 2.2, rgba(bleu, 170))
        with repere(0, -4.6, 0.9):
            # Encolure et oreilles étiquetées
            ovale(0, -32.4, 7.4, 4.2, ombre)
            for s in (-1, 1):
                remplir(
                    trace(
                        (5.0 * s, -39.0),
                        (9.4 * s, -41.8, 11.8 * s, -38.6),
                        (9.2 * s, -35.4, 5.4 * s, -36.4),
                    ),
                    bleu if s > 0 else ombre,
                )
                remplir(
                    trace(
                        (6.4 * s, -38.6),
                        (9.2 * s, -40.2, 10.6 * s, -38.4),
                        (8.8 * s, -36.8, 6.6 * s, -37.2),
                    ),
                    "#FFB6B6",
                )
                remplir(
                    trace(
                        (3.4 * s, -41.6),
                        (6.6 * s, -43.4, 6.4 * s, -46.4),
                        (2.8 * s, -45.6, 1.8 * s, -42.4),
                    ),
                    degrade(0, -46, 0, -41, "#6E5E5E", "#F2E2C2"),
                )
            remplir(rect(-11.0, -38.0, 2.6, 2.9), "#FFD62E")
            # Tête
            tete = trace(
                (-5.8, -39.6),
                (-5.4, -43.0, 0, -43.0),
                (5.4, -43.0, 5.8, -39.6),
                (6.4, -34.0, 5.0, -30.6),
                (0, -26.4, -5.0, -30.6),
                (-6.4, -34.0, -5.8, -39.6),
            )
            remplir(tete, degrade(-6, 0, 6, 0, "#E6ECFA", blanc, blanc, "#CED8F0"))
            with decoupe(tete):
                remplir(
                    trace(
                        (1.0, -44),
                        (0.6, -38.0, 2.6, -34.6),
                        (5.0, -33.0, 8, -34),
                        (8, -44),
                    ),
                    bleu,
                )
            for x, y, q in (
                (-1.6, -42.8, 1.5),
                (0.4, -43.4, 1.7),
                (2.0, -42.6, 1.4),
                (0.2, -41.8, 1.4),
            ):
                ovale(x, y, q, 0.9 * q, "#F2E6CE")
            # Regard inquiet vers les pigeons, sourcils en accent circonflexe
            for s in (-1, 1):
                ovale(2.7 * s, -37.4, 1.75, 1.85, sabot)
                ovale(2.7 * s, -37.4, 1.45, 1.55, "#FFFFFF")
                ovale(2.7 * s + 0.1, -38.1, 0.8, 0.85, "#2E1E3E")
                ovale(2.7 * s + 0.4, -38.5, 0.28, 0.28, "#FFFFFF")
                courbe(1.2 * s, -40.9, 2.8 * s, -41.0, 4.6 * s, -39.6, sabot, 0.6)
                halo(4.4 * s, -34.2, 1.9, 1.5, "#FF5E5E", 190)
            # Mufle rose, naseaux, dents serrées, anneau
            ovale(0, -31.4, 5.4, 3.7, degrade(0, -35, 0, -28, "#FFC6C2", "#F28E96"))
            for s in (-1, 1):
                ovale(2.3 * s, -32.8, 0.95, 0.7, "#8E2E4E")
            dents = QPainterPath()
            dents.addRoundedRect(QRectF(-3.4, -31.0, 6.8, 2.1), 0.9, 0.9)
            remplir(dents, "#FFFFFF")
            for k in range(6):
                ligne(-2.3 + 0.92 * k, -30.9, -2.3 + 0.92 * k, -29.0, "#C2A2B2", 0.2)
            trait(dents, "#7E1E3E", 0.4)
            anneau = QPainterPath()
            anneau.addEllipse(QPointF(0, -31.6), 1.1, 1.2)
            trait(anneau, "#FFC22E", 0.5)

    def goutte(x, y, e, angle):
        with repere(x, y, e, angle):
            remplir(
                trace((0, -2.0), (1.4, 0.2, 0, 1.0), (-1.4, 0.2, 0, -2.0)), "#7ED2FF"
            )
            ovale(-0.2, 0.1, 0.22, 0.3, "#FFFFFF")

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Ballotin de pralines dans leurs caissettes dorées."""
        painter.fillRect(
            QRectF(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#A21E46", "#6E1234")
        )
        noir, lait, ivoire = "#4E2418", "#A25E34", "#FFEED2"
        pas = 100 / 14
        for k in range(14):
            x = pas * (k + 0.5)
            with repere(x, 96.7):
                remplir(etoile(0, 0.2, 3.2, 0.88, 18, 0), "#FFC84E")
                ovale(0, 0.2, 2.7, 2.7, "#D28E2E")
                genre = k % 5
                if genre == 0:  # carré à filets blancs
                    carre = QPainterPath()
                    carre.addRoundedRect(QRectF(-2.0, -2.0, 4.0, 4.0), 0.6, 0.6)
                    remplir(carre, degrade(-2, -2, 2, 2, "#7E3E26", noir))
                    for d in (-1.0, 0.1, 1.2):
                        courbe(-1.8, d + 0.4, 0, d - 0.9, 1.8, d - 0.3, ivoire, 0.32)
                elif genre == 1:  # cœur au lait
                    remplir(
                        trace(
                            (0, 2.2),
                            (-3.4, -0.4, -2.0, -1.8),
                            (-0.8, -2.6, 0, -1.0),
                            (0.8, -2.6, 2.0, -1.8),
                            (3.4, -0.4, 0, 2.2),
                        ),
                        degrade(-2, -2, 2, 2, "#D28A52", lait),
                    )
                    courbe(-1.7, -0.9, -1.4, -1.7, -0.8, -1.5, ivoire, 0.4)
                elif genre == 2:  # coquillage marbré
                    remplir(
                        trace(
                            (0, 2.1),
                            (-3.2, 0.6, -2.2, -1.2),
                            (0, -3.2, 2.2, -1.2),
                            (3.2, 0.6, 0, 2.1),
                        ),
                        degrade(-2, 0, 2, 0, ivoire, "#E2B27E", lait),
                    )
                    for a in (-1.6, -0.8, 0, 0.8, 1.6):
                        ligne(0, 1.9, a, -1.6 + 0.3 * abs(a), noir, 0.26)
                elif genre == 3:  # dôme blanc à la framboise
                    ovale(
                        0,
                        0,
                        2.1,
                        2.0,
                        degrade(-2, -2, 2, 2, "#FFFFFF", ivoire, "#E2C28E"),
                    )
                    for i in range(6):
                        a = math.radians(60 * i)
                        ovale(
                            0.62 * math.cos(a),
                            -0.2 + 0.62 * math.sin(a),
                            0.42,
                            0.42,
                            "#F23E5E",
                        )
                else:  # bouchée à la feuille d'or
                    remplir(
                        etoile(0, 0, 2.3, 0.86, 8, 22.5),
                        degrade(-2, -2, 2, 2, "#8E4A2A", noir),
                    )
                    remplir(
                        trace((-0.9, -0.5), (0.3, -1.1), (1.0, 0.2), (-0.2, 0.8)),
                        "#FFE28E",
                    )
        ligne(-1, 92.9, 101, 92.9, "#FFC84E", 0.7)

    def drapeau():
        """Tricolore noir, jaune, rouge, aux proportions officielles 13:15."""
        h = 12.6
        l = h * 15 / 13
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#000000", "#FDDA24", "#EF3340")):
                remplir(rect(k * l / 3 - 0.02, -1, l / 3 + 0.04, h + 2), c)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        halo(50, 66, 70, 16, "#FFD2A2", 190)
        for x, l, h, pignon, mur in (
            (36.6, 6.6, 12.4, "redents", "#6E5296"),
            (43.4, 6.8, 13.6, "volutes", "#5E4A92"),
            (50.4, 7.0, 12.6, "cintre", "#7E5A92"),
            (57.2, 6.6, 13.4, "redents", "#5E4A92"),
        ):
            maison(x, l, h, pignon, mur)
        with repere(80.0, 67.0, 0.95):
            hotel_de_ville()
        for x, l, h, pignon, mur in (
            (-0.6, 9.0, 27.0, "volutes", "#5E4A92"),
            (8.6, 9.2, 24.4, "redents", "#8E5A8E"),
            (18.0, 9.4, 25.6, "cintre", "#5E5296"),
            (27.6, 9.4, 22.6, "volutes", "#7E5292"),
        ):
            maison(x, l, h, pignon, mur)
        place()
        lanterne(29.4, 73.6, 13.0, 0.9)
        lanterne(70.6, 73.6, 13.0, 0.9)
        remplir(
            trace((32.6, 90.0), (67.4, 90.0), (66.0, 94), (34.0, 94)),
            degrade(32, 0, 68, 0, "#5E3A72", "#C2829A", "#5E3A72"),
        )
        ovale(
            50, 90.0, 17.6, 2.5, degrade(34, 0, 66, 0, "#C28EA6", "#FFE2C2", "#C28EA6")
        )
        frites(14.6, 92.0, 1.0)
        with repere(50, 90.4, 0.92):
            taureau()
        with repere(50, 45.2, 0.92, 5):
            noeuds = atomium(15.6, 3.4)
            for nom, e, sens in (("u0", 0.84, -1), ("u2", 0.84, 1)):
                x, y, z = noeuds[nom]
                pigeon(x, -y - 3.3, e, sens)
            pigeon(-0.6, -34.9, 0.88, 1, True)
        for x, y, e, a in (
            (38.4, 53.0, 0.9, -40),
            (61.4, 52.4, 0.8, 40),
            (36.0, 58.6, 0.66, -60),
            (64.4, 57.6, 0.7, 60),
        ):
            goutte(x, y, e, a)
        with repere(85.6, 91.6, 1.0):
            griffon()
        assombrir_bords("#1E1A5E", 46)
        frise()
        drapeau()
    finally:
        painter.restore()
