################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.204 – Arabie saoudite                                                    #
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
    QPolygonF,
    QRadialGradient,
)


# 1 -- Fonction de création du dessin ------------------------------------------


def draw_saudi_arabia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Au grand festival du roi Abdelaziz, les dromadaires passent un concours de beauté doté de
    millions, et des dizaines de candidats ont été disqualifiés pour avoir reçu du botox ! Ici, le
    juge examine à la loupe des lèvres vraiment très suspectes ; la seringue est mal cachée et le
    petit, au naturel, rafle la médaille d'or. Décor d'AlUla : le tombeau nabatéen de Qasr al-Farid
    taillé dans un seul rocher, les falaises de grès, la palmeraie et les montgolfières. Frise
    d'Al-Qatt al-Asiri, les peintures murales des femmes de l'Asir.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (30.0, 8.0)
    # Calligraphie et sabre du drapeau officiel, simplifiés (repère 900 x 600)
    BLASON = """
    675,238 668,170 668,169 673,173 673,171 664,152 660,161 662,165 669,238 668,265 654,277
    620,294 650,287 663,279 672,262 | 641,158 651,158 641,164 648,163 655,153 643,153 | 655,221
    657,213 655,203 652,197 644,191 644,197 652,206 655,213 654,223 | 601,252 601,237 597,231
    591,225 590,231 599,240 599,254 | 412,167 414,174 413,183 416,174 415,164 411,158 404,152
    404,158 | 284,169 286,176 283,185 287,177 288,166 285,160 278,153 276,159 | 320,262 324,250
    324,235 342,228 344,237 349,240 353,240 356,277 360,265 359,239 368,229 372,233 381,235
    386,234 389,228 390,216 387,211 385,221 387,225 380,226 374,224 372,221 374,215 365,226
    358,230 352,170 357,173 357,171 348,151 344,160 352,230 347,226 346,218 324,228 322,210
    333,206 337,194 338,186 331,166 335,167 335,164 326,153 323,162 334,196 320,200 317,171
    322,174 323,172 312,153 309,160 311,165 314,199 307,190 304,164 299,154 296,164 299,177
    299,187 296,195 291,200 277,202 271,199 268,195 267,186 271,165 270,160 265,164 260,172
    253,195 249,203 243,205 237,199 235,191 236,175 233,184 233,196 239,211 243,213 248,213
    253,205 262,180 267,172 263,193 265,204 273,211 282,213 289,210 294,205 301,190 306,203
    315,210 318,230 312,231 306,221 298,218 290,224 286,229 286,234 288,239 292,241 308,241
    309,246 289,259 274,266 260,266 252,263 248,254 250,242 254,234 263,224 268,228 269,225
    265,221 266,212 263,210 258,213 256,217 262,224 225,248 241,241 234,257 234,274 241,286
    255,292 266,292 283,287 307,273 / 260,217 260,215 264,215 264,220 / 302,233 294,232 292,230
    298,227 304,233 / 273,282 263,283 253,282 245,278 240,272 237,258 243,240 250,236 244,254
    247,267 255,274 265,276 282,271 299,262 309,253 314,239 318,238 319,255 317,258 295,273 |
    582,243 575,173 576,170 581,174 581,172 571,152 567,161 569,166 573,210 577,276 580,270
    582,253 | 532,208 529,207 527,204 530,189 524,208 526,212 529,214 533,210 534,204 | 506,223
    506,219 504,223 500,234 501,238 504,241 507,239 509,234 508,233 506,236 503,234 | 430,277
    432,273 429,275 422,287 421,293 424,296 428,294 431,289 431,288 427,291 425,288 | 563,201
    560,200 558,196 562,182 555,200 557,204 560,206 564,202 565,197 | 562,250 566,249 569,243
    569,241 565,245 562,241 566,225 560,241 560,247 | 594,187 595,182 592,187 587,202 588,208
    592,212 596,209 599,202 598,200 595,205 591,202 591,197 | 337,248 339,241 335,247 327,266
    327,274 332,279 337,276 341,267 341,265 336,270 332,266 332,260 | 615,291 633,279 634,276
    625,280 618,278 618,276 623,273 626,276 627,273 626,269 621,271 615,278 615,281 620,284
    616,286 | 570,299 588,288 589,285 580,289 573,286 573,284 578,282 581,284 582,282 581,278
    576,280 570,287 570,290 575,293 571,295 | 468,172 483,189 512,217 518,278 521,273 522,260
    519,223 539,245 545,262 546,251 542,240 517,212 512,171 516,174 517,172 508,153 504,161
    511,206 479,176 477,173 484,174 482,171 465,161 465,169 | 478,159 489,159 478,165 486,164
    491,161 496,153 481,152 477,158 | 518,158 527,158 518,163 524,162 532,153 520,153 516,158 |
    550,158 559,158 550,163 556,162 563,153 552,152 549,157 | 530,173 530,182 528,180 525,174
    525,181 522,183 520,175 521,185 524,185 526,182 529,184 532,184 532,180 | 436,165 438,168
    442,165 444,167 446,166 447,164 445,157 446,164 443,164 441,158 441,163 439,165 437,164
    437,159 | 504,281 504,275 499,273 491,285 465,300 487,291 493,286 496,280 / 500,276 503,278
    497,277 | 474,284 462,281 459,276 469,270 510,256 514,247 450,249 478,236 480,241 481,235
    493,232 496,221 484,213 475,212 470,222 473,230 450,241 438,250 436,259 482,258 460,268
    456,274 455,281 445,275 438,267 429,229 417,209 416,218 430,258 416,271 401,280 388,285
    379,285 375,280 405,264 414,254 415,242 407,225 411,225 400,215 398,224 411,248 410,252
    376,271 383,254 383,252 379,256 376,252 381,236 373,252 374,259 378,262 373,272 313,293
    313,289 310,293 307,288 311,273 305,286 303,293 305,298 308,299 313,294 352,288 372,281
    373,289 376,294 383,295 390,294 405,287 423,273 429,267 431,256 435,273 448,287 459,292
    475,294 / 473,222 479,221 487,225 478,228 | 357,177 371,169 380,162 384,163 385,158 381,153
    378,151 375,158 378,162 / 381,158 384,161 380,160 / 376,158 379,155 380,159 | 456,216 474,200
    480,205 482,201 476,197 478,191 477,188 472,189 469,193 472,200 453,217 452,214 451,219
    454,226 449,225 445,215 445,226 443,228 440,229 437,217 437,230 441,233 444,231 446,228
    451,231 454,230 456,225 453,218 / 471,193 475,191 475,196 | 372,201 368,199 365,194 364,175
    362,175 360,188 362,200 368,208 375,210 380,203 390,178 395,170 391,192 393,200 397,206
    406,209 416,206 424,199 428,186 431,195 437,203 447,207 455,206 460,201 464,190 464,184
    458,163 462,165 462,163 452,151 449,160 460,193 451,197 443,196 438,193 435,187 431,160
    426,150 423,160 426,175 425,187 418,196 408,198 400,196 396,191 395,183 399,163 399,159
    397,159 388,171 379,197 | 241,176 248,173 254,168 244,173 238,173 239,171 249,164 255,165
    256,163 255,158 248,153 246,154 244,160 247,163 239,169 236,174 237,176 / 251,159 251,157
    256,163 250,161 / 246,160 248,157 250,159 249,161 | 258,238 256,245 262,247 262,246 268,258
    273,241 275,240 278,243 279,238 276,235 273,236 269,252 264,242 | 236,233 246,230 254,220
    239,219 235,226 247,226 | 667,259 661,243 640,216 636,171 636,170 641,173 641,172 632,153
    628,160 630,165 634,209 614,188 613,170 618,173 618,172 609,153 605,161 608,180 597,167
    604,167 603,165 585,154 584,162 588,164 609,191 616,262 606,268 595,269 590,265 584,256
    576,255 568,262 552,287 547,289 541,287 536,280 543,273 549,265 552,253 553,238 544,171
    544,170 549,173 549,172 539,152 536,160 538,164 547,235 547,260 534,273 533,256 532,275
    497,294 518,288 533,282 540,294 544,297 550,297 556,292 568,270 577,263 583,265 589,275
    595,278 604,278 613,273 618,266 620,251 616,199 635,220 638,281 640,276 642,262 641,227
    658,249 665,267 | 585,439 581,437 578,439 563,439 563,434 594,434 598,439 / 605,424 568,424
    572,417 571,414 567,413 562,415 561,424 281,424 290,432 301,434 556,434 553,438 552,442
    557,446 562,444 563,440 578,440 581,443 585,440 600,440 608,444 615,443 619,439 617,431
    612,426
    """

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

    def palmier(
        x,
        pied,
        hx,
        hy,
        e,
        graine,
        tons,
        tronc=("#5A3F3E", "#C98F6E"),
        jour="#E8C878",
        noix="#8A5A36",
    ):
        """Cocotier : stipe courbe annelé, palmes retombantes, noix."""
        axe = lisser([(x, pied), (x + (hx - x) * 0.25, (pied + hy) / 2), (hx, hy)], 9)
        remplir(ruban(axe, (0.75 * e, 0.42 * e)), tronc[0])
        remplir(ruban(axe, (0.75 * e, 0.42 * e), -1, -0.2), tronc[1])
        anneaux = QPainterPath()
        for px, py in axe[1::2]:
            anneaux.moveTo(px - 0.5 * e, py)
            anneaux.lineTo(px + 0.5 * e, py + 0.12)
        trait(anneaux, rgba(tronc[0], 170), 0.14)
        alea = random.Random(graine)
        for dx, dy in (
            (-7, 3.4),
            (-7.4, -1),
            (-4.4, -4.4),
            (0.4, -5.4),
            (4.8, -4.2),
            (7.6, -0.6),
            (6.6, 3.8),
            (-3, 5.2),
            (3.4, 5.6),
        ):
            nervure = trace(
                (hx, hy),
                (
                    hx + dx * e * 0.5,
                    hy + min(0, dy) * e - 2.8 * e,
                    hx + dx * e,
                    hy + dy * e,
                ),
                ferme=False,
            )
            couleur = alea.choice(tons)
            n = 15 if detail else 8
            folioles = (QPainterPath(), QPainterPath())
            for i in range(1, n):
                p = nervure.pointAtPercent(i / n)
                for s in (0, 1):
                    folioles[s].moveTo(p)
                    folioles[s].lineTo(
                        p.x() + (2 * s - 1) * 0.8 * e + dx * 0.08 * e,
                        p.y() + 2.1 * e * (1 - i / n * 0.45),
                    )
            trait(folioles[0], couleur, 0.36 * e)
            trait(folioles[1], mix(couleur, jour, 0.4), 0.36 * e)
            trait(nervure, mix(couleur, jour, 0.5), 0.26 * e)
        if noix:
            for ox, oy in ((-0.7, 0.6), (0.6, 0.8), (0, 1.3)):
                ovale(hx + ox * e, hy + oy * e, 0.62 * e, 0.68 * e, noix)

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

    # 1.2 -- Le désert d'AlUla -------------------------------------------------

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
            QRectF(0, 0, 100, 66),
            degrade(0, 0, 0, 62, "#1E86B2", "#4EC2C6", "#C2EACE", "#FFE2A2"),
        )
        halo(62, 60, 70, 26, "#FFF2C2", 200)

    def montgolfiere(x, y, e, c1, c2):
        with repere(x, y, e):
            for d in (-1.6, 1.6):
                ligne(d * 1.3, 6.0, 0.7 * d, 10.6, "#6E4A42", 0.26)
            remplir(
                rect(-1.3, 10.4, 2.6, 2.0),
                degrade(-1.3, 0, 1.3, 0, "#D29A5E", "#8E5A42"),
            )
            voile = trace(
                (-2.2, 7.0),
                (-9.0, 1.0, -8.0, -8.6, 0, -8.8),
                (8.0, -8.6, 9.0, 1.0, 2.2, 7.0),
            )
            remplir(voile, c1)
            with decoupe(voile):
                for d in (-5.2, 0, 5.2):
                    remplir(
                        trace(
                            (0, -9.4),
                            (d - 1.7, -4.0, d - 1.5, 0),
                            (0.4 * d - 0.7, 7.4),
                            (0.4 * d + 0.7, 7.4),
                            (d + 1.5, 0),
                            (d + 1.7, -4.0, 0, -9.4),
                        ),
                        c2,
                    )
                painter.fillRect(
                    QRectF(-9, -10, 18, 18),
                    degrade(
                        -7,
                        0,
                        7,
                        0,
                        rgba("#FFFFFF", 110),
                        rgba("#FFFFFF", 0),
                        rgba("#5E2E5E", 100),
                    ),
                )

    def strates(forme, x1, x2, y1, y2, graine, n):
        """Couches de grès et coulures."""
        alea = random.Random(graine)
        with decoupe(forme):
            for k in range(n):
                y = y1 + (y2 - y1) * (k + alea.random()) / n
                trait(
                    trace(
                        (x1, y),
                        (
                            (2 * x1 + x2) / 3,
                            y + alea.uniform(-1.4, 1.4),
                            (x1 + 2 * x2) / 3,
                            y + alea.uniform(-1.4, 1.4),
                            x2,
                            y + alea.uniform(-0.6, 0.6),
                        ),
                        ferme=False,
                    ),
                    rgba("#8E3E32" if k % 2 else "#FFE2A8", alea.randint(60, 130)),
                    alea.uniform(0.3, 0.8),
                )
            for _ in range(nombre(n)):
                x, y = alea.uniform(x1, x2), alea.uniform(y1, y2)
                ligne(
                    x,
                    y,
                    x + alea.uniform(-0.4, 0.4),
                    y + alea.uniform(3, 8),
                    rgba("#8E3E32", 60),
                    alea.uniform(0.4, 1.2),
                )

    def falaise():
        """Rochers de grès sculptés par le vent."""
        for pts, tons, g in (
            (
                [
                    (56.0, 64.0),
                    (57.0, 50.0, 62.0, 46.0),
                    (64.0, 38.0, 69.0, 37.0),
                    (75.0, 37.0, 77.0, 46.0),
                    (80.0, 56.0, 80.0, 64.0),
                ],
                ("#FFC88A", "#E88A52", "#BE5E3E"),
                9,
            ),
            (
                [
                    (69.0, 64.0),
                    (69.0, 48.0, 73.0, 40.0),
                    (74.0, 28.0, 81.0, 25.6),
                    (86.0, 23.6, 89.0, 28.6),
                    (92.0, 33.0, 96.0, 33.4),
                    (102.0, 36.0, 103.0, 64.0),
                ],
                ("#FFC27E", "#EE9254", "#C2623E", "#8E3E42"),
                4,
            ),
        ):
            forme = trace(*pts)
            boite = forme.boundingRect()
            remplir(forme, degrade(boite.left(), 0, boite.right(), 0, *tons))
            strates(forme, boite.left(), boite.right(), boite.top(), 63, g, 15)

    def tombeau():
        """Qasr al-Farid, « le château solitaire », taillé dans un seul rocher."""
        roc = trace(
            (2.0, 64.0),
            (0.6, 50.0, 3.0, 38.0),
            (3.6, 26.0, 11.0, 22.6),
            (18.0, 19.0, 26.0, 22.0),
            (34.0, 24.6, 35.4, 36.0),
            (38.6, 50.0, 36.6, 64.0),
        )
        remplir(roc, degrade(1, 0, 38, 0, "#FFCE8E", "#F2A262", "#D2744A", "#9E4A42"))
        strates(roc, 0, 39, 22, 64, 8, 16)
        remplir(
            rect(7.0, 27.0, 24.6, 34.0),
            degrade(7, 0, 32, 0, "#FFDCA2", "#F2AE72", "#DE8A56"),
        )
        # Deux grands escaliers au sommet
        for k in range(5):
            remplir(
                rect(
                    19.3 - 1.0 - 2.1 * (4 - k), 27.0 + 1.5 * k, 2.0 + 4.2 * (4 - k), 1.6
                ),
                rgba("#A24E3E", 190),
            )
        # Corniches
        for y, d in ((34.4, 0.9), (40.0, 0.7)):
            remplir(
                rect(7.0 - d, y, 24.6 + 2 * d, 1.6),
                degrade(6, 0, 33, 0, "#FFE8BE", "#EE9E62"),
            )
            remplir(rect(7.0, y + 1.6, 24.6, 0.8), rgba("#8E3E32", 140))
        # Quatre pilastres
        for x in (7.0, 14.4, 21.4, 28.8):
            remplir(
                rect(x, 42.4, 2.8, 20.0),
                degrade(x, 0, x + 2.8, 0, "#FFE8BE", "#E2925A"),
            )
            remplir(rect(x - 0.6, 42.0, 4.0, 1.4), "#FFE2B2")
            remplir(rect(x + 2.8, 43.4, 0.7, 19.0), rgba("#8E3E32", 110))
        # Porte à fronton
        remplir(rect(16.9, 52.0, 4.8, 10.0), "#5E2A32")
        remplir(trace((15.6, 52.0), (19.3, 48.0), (23.0, 52.0)), "#FFE2B2")

    def dattier(x, pied, hx, hy, e, graine):
        palmier(
            x,
            pied,
            hx,
            hy,
            e,
            graine,
            ("#1E6A4E", "#2E8E52", "#7EBE56"),
            ("#6E4A42", "#C2926A"),
            "#D2E27E",
            "#C25E2E",
        )
        alea = random.Random(graine)
        for s in (-1, 1):
            for _ in range(9):
                ovale(
                    hx + s * e * alea.uniform(0.6, 1.7),
                    hy + e * alea.uniform(0.8, 3.0),
                    0.42 * e,
                    0.5 * e,
                    alea.choice(("#E2862E", "#C2562E", "#F2B24E")),
                )

    def oasis():
        alea = random.Random(21)
        for x in range(34, 66, 3):
            feuillu(
                x + alea.uniform(-1, 1),
                62.4 + alea.uniform(-0.8, 0.6),
                2.8,
                1.8,
                "#1E6A4E",
                "#3E9E56",
                "#A2CE62",
                alea,
                0.7,
            )
        for k, (x, hx, hy, e) in enumerate(
            (
                (38.4, 37.8, 48.4, 1.0),
                (45.0, 46.0, 45.6, 1.12),
                (52.0, 51.2, 49.6, 0.96),
                (58.0, 58.6, 46.8, 1.06),
            )
        ):
            dattier(x, 63.6, hx, hy, e, 5 + k)

    def sable():
        painter.fillRect(
            QRectF(0, 62.6, 100, 32),
            degrade(0, 62, 0, 93, "#FFDC9E", "#F6BC72", "#E2945A"),
        )
        for y, h, c in ((67.0, 5.0, "#FFE8B6"), (76.0, 7.0, "#FFD28E")):
            remplir(
                trace(
                    (-2, y),
                    (20, y - 3.4, 44, y),
                    (70, y + 3.6, 102, y - 2.0),
                    (102, y + h),
                    (60, y + h + 2, -2, y + h - 1),
                ),
                degrade(0, y - 3, 0, y + h, c, rgba(c, 0)),
            )
        alea = random.Random(6)
        for _ in range(nombre(60)):
            x, y = alea.uniform(0, 100), alea.uniform(70, 92)
            courbe(
                x,
                y,
                x + 1.6,
                y - 0.5,
                x + alea.uniform(2.6, 5),
                y,
                rgba("#B2623E", 80),
                0.3,
            )
        # Tapis du concours
        tapis = trace((22, 84.0), (100, 84.0), (106, 93.4), (15, 93.4))
        remplir(tapis, degrade(0, 84, 0, 93, "#B21E3E", "#E23E4E"))
        with decoupe(tapis):
            for k in range(26):
                x = 14 + 3.6 * k
                remplir(
                    trace((x, 85.6), (x + 1.8, 87.0), (x + 3.6, 85.6), (x + 1.8, 84.4)),
                    "#FFD27E",
                )

    # 1.3 -- Le jury -----------------------------------------------------------

    def damier(forme, pas, angle):
        """Shemagh : quadrillage rouge sur blanc."""
        remplir(forme, "#FFFFFF")
        with decoupe(forme), repere(20, 54, 1, angle):
            for k in range(-16, 17):
                ligne(-24, k * pas, 24, k * pas, rgba("#D21E32", 190), 0.42 * pas)
                ligne(k * pas, -24, k * pas, 24, rgba("#D21E32", 190), 0.42 * pas)

    def juge():
        """Robe blanche, loupe à la main, sourcil soupçonneux."""
        ovale(20.5, 91.8, 11, 1.7, rgba("#5E2A3E", 130))
        for x in (16.6, 25.0):
            remplir(
                trace(
                    (x - 2.4, 91.8),
                    (x - 2.0, 88.0),
                    (x + 1.6, 88.0),
                    (x + 4.0, 90.6, 3.8 + x, 91.8),
                ),
                "#7E3E32",
            )
        # Bras droit et feuille de notes, derrière
        robe = trace(
            (14.0, 62.0),
            (20.0, 58.4, 26.4, 61.6),
            (30.0, 68.0, 30.0, 78.0),
            (31.0, 86.0, 31.0, 89.4),
            (20.6, 91.4, 10.6, 89.4),
            (10.4, 80.0, 11.0, 74.0),
            (11.0, 66.0, 14.0, 62.0),
        )
        remplir(robe, degrade(10, 0, 31, 0, "#D2D2E6", "#FFFFFF", "#FFFFFF", "#D2CEE2"))
        with decoupe(robe):
            for x1, x2 in ((15, 13.4), (19.4, 19.0), (26.4, 27.6)):
                courbe(
                    x1, 72, (x1 + x2) / 2 + 0.6, 82, x2, 92, rgba("#7E7EAE", 90), 0.6
                )
            ligne(23.4, 60, 24.0, 72, rgba("#7E7EAE", 120), 0.4)
            for k in range(4):
                ovale(24.4 + 0.1 * k, 63.6 + 2.0 * k, 0.4, 0.4, "#C2A25E")
        # Pan arrière du foulard
        damier(
            trace(
                (14.0, 47.0),
                (9.4, 54.0, 9.0, 66.0),
                (15.0, 69.0, 19.0, 64.0),
                (20.0, 56.0, 19.0, 48.0),
            ),
            1.15,
            8,
        )
        # Visage
        peau = "#D2966E"
        remplir(
            trace(
                (16.4, 50.0),
                (16.6, 45.0, 21.6, 45.0),
                (27.0, 45.0, 27.2, 50.0),
                (28.0, 52.0, 29.6, 53.6),
                (29.6, 55.0, 27.4, 55.2),
                (27.2, 60.8, 22.4, 61.2),
                (16.6, 60.6, 16.4, 50.0),
            ),
            degrade(16, 0, 29, 0, "#B27856", peau, "#E6B086"),
        )
        # Barbe et moustache
        remplir(
            trace(
                (17.2, 53.4),
                (19.0, 56.6, 21.6, 56.8),
                (24.0, 55.6, 28.0, 56.2),
                (28.4, 60.0, 25.4, 62.6),
                (20.0, 64.0, 17.4, 58.0),
            ),
            "#2E2230",
        )
        remplir(
            trace((22.4, 57.4), (24.4, 55.0, 28.6, 56.4), (26.6, 58.0, 22.4, 57.4)),
            "#4A3642",
        )
        courbe(24.4, 58.9, 25.8, 58.3, 27.0, 58.9, "#C26A5E", 0.6)
        # Œil plissé, sourcils
        ovale(24.0, 51.4, 1.75, 1.6, "#FFFFFF")
        ovale(25.0, 51.5, 0.95, 1.05, "#3E2222")
        ovale(25.2, 51.1, 0.3, 0.3, "#FFFFFF")
        ovale(27.3, 51.2, 0.7, 1.3, "#FFFFFF")
        ovale(27.6, 51.3, 0.4, 0.8, "#3E2222")
        trait(
            trace((21.4, 49.2), (23.8, 46.4, 26.2, 48.0), ferme=False), "#2E2230", 0.95
        )
        trait(
            trace((26.6, 49.4), (27.4, 48.9, 28.2, 49.2), ferme=False), "#2E2230", 0.85
        )
        # Foulard et cordon noir
        damier(
            trace(
                (13.6, 53.0),
                (12.6, 41.0, 21.4, 40.8),
                (28.6, 41.0, 28.4, 47.2),
                (24.0, 45.2, 19.4, 47.4),
                (17.6, 53.0, 19.6, 60.0),
                (20.6, 66.0, 23.6, 69.6),
                (16.0, 70.0, 13.4, 64.0),
                (13.0, 58.0, 13.6, 53.0),
            ),
            1.15,
            8,
        )
        for d in (0, 1.2):
            trait(
                trace((13.6, 45.8 - d), (20.6, 42.6 - d, 28.3, 44.8 - d), ferme=False),
                "#1E1A26",
                1.0,
            )

    def loupe():
        """Loupe devant l'œil, qui y paraît énorme."""
        x, y, r_ = 28.6, 51.6, 5.7
        membre(
            [(x + 0.8, y + r_ + 0.6), (31.6, 65.6)],
            (0.9, 1.2),
            degrade(28, 0, 33, 0, "#5E2E32", "#A25E42"),
        )
        verre = QPainterPath()
        verre.addEllipse(QPointF(x, y), r_, r_)
        remplir(verre, radial(x - 1, y - 1, 8, "#F2C29A", "#D2966E"))
        with decoupe(verre):
            ovale(x, y + 0.5, 4.5, 3.7, "#FFFFFF")
            ovale(x + 1.3, y + 0.5, 2.5, 2.6, "#7E4222")
            ovale(x + 1.4, y + 0.5, 1.4, 1.5, "#1E1218")
            ovale(x + 0.5, y - 0.5, 0.8, 0.8, "#FFFFFF")
            trait(
                trace((x - 5.4, y - 1.6), (x, y - 6.4, x + 5.6, y - 2.0), ferme=False),
                "#2E2230",
                1.5,
            )
            painter.fillRect(
                QRectF(x - 6, y - 6, 12, 12),
                degrade(
                    x - 5,
                    y - 5,
                    x + 5,
                    y + 5,
                    rgba("#FFFFFF", 80),
                    rgba("#FFFFFF", 0),
                    rgba("#5EC2E2", 70),
                ),
            )
            courbe(
                x - 4.4,
                y + 0.4,
                x - 4.2,
                y - 3.4,
                x - 1.0,
                y - 4.4,
                rgba("#FFFFFF", 210),
                0.7,
            )
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for c, e in (("#8E5A2E", 1.6), ("#FFD25E", 0.9)):
            painter.setPen(QPen(QColor(c), e))
            painter.drawEllipse(QPointF(x, y), r_, r_)
        painter.setPen(Qt.PenStyle.NoPen)
        # Bras plié
        membre(
            [(24.4, 65.4), (29.0, 73.4), (31.4, 66.0)],
            (3.3, 2.9, 2.0),
            degrade(22, 0, 34, 0, "#FFFFFF", "#F2F2FA", "#C2C2DA"),
        )
        ovale(31.5, 64.6, 1.8, 1.6, "#D2966E")
        for d in range(3):
            membre(
                [(30.4, 63.4 + 0.95 * d), (32.8, 63.2 + 0.95 * d)],
                (0.6, 0.5),
                "#E2AA82",
            )

    def ardoise():
        """Note du jury : une croix rouge."""
        membre(
            [(13.4, 65.6), (7.4, 72.0), (12.4, 79.6)],
            (3.2, 2.8, 2.1),
            degrade(4, 0, 18, 0, "#C2C2DA", "#FFFFFF"),
        )
        with repere(10.4, 81.0, 0.96, -8):
            remplir(rect(-5.4, -6.4, 10.8, 12.4), "#8E5A3E")
            remplir(rect(-4.6, -5.4, 9.2, 10.8), "#FFFFFF")
            remplir(rect(-1.8, -7.2, 3.6, 1.8), "#C2C6D2")
            for s in (-1, 1):
                ligne(-2.7, -2.9 * s + 0.2, 2.7, 2.9 * s + 0.2, "#E22E3E", 1.6)
            for d in range(3):
                membre(
                    [(6.6, -1.4 + 1.1 * d), (4.4, -1.4 + 1.1 * d)],
                    (0.7, 0.6),
                    "#D2966E",
                )

    # 1.4 -- Les candidats -----------------------------------------------------

    def tete_chameau():
        """Tête de profil vers la gauche ; lèvres repulpées."""
        fonce, brun, sable_, creme = "#A2643E", "#D29A62", "#F2C68E", "#FFE8C2"
        # Oreille arrière
        remplir(
            trace((62.0, 45.6), (62.4, 41.0, 65.0, 40.0), (66.0, 43.6, 64.2, 47.0)),
            fonce,
        )
        crane = trace(
            (66.0, 50.0),
            (66.4, 44.0, 60.4, 43.6),
            (56.0, 43.4, 53.0, 46.4),
            (48.0, 48.2, 44.6, 49.4),
            (42.4, 50.4, 42.8, 53.0),
            (43.4, 57.4, 48.0, 58.0),
            (54.0, 58.6, 58.0, 60.0),
            (65.4, 60.0, 66.0, 50.0),
        )
        remplir(crane, degrade(0, 43, 0, 60, creme, sable_, brun))
        halo(59.4, 55.4, 5.0, 3.0, "#FF9E7E", 150)
        # Lèvres énormes
        remplir(
            trace(
                (47.8, 55.2),
                (45.0, 54.4, 42.0, 55.0),
                (37.4, 55.4, 37.6, 58.0),
                (38.4, 61.4, 43.0, 61.0),
                (47.4, 60.4, 49.0, 56.8),
                (48.8, 55.4, 47.8, 55.2),
            ),
            degrade(0, 54, 0, 61, "#F2467E", "#C21E5E"),
        )
        remplir(
            trace(
                (48.8, 55.6),
                (47.0, 50.0, 43.4, 49.2),
                (39.4, 47.4, 37.2, 50.0),
                (34.8, 53.0, 37.8, 55.4),
                (42.0, 57.0, 48.8, 55.6),
            ),
            degrade(0, 48, 0, 56, "#FF8EB2", "#F2467E", "#D22E6A"),
        )
        courbe(38.0, 55.3, 43.0, 56.9, 49.4, 55.0, "#8E1240", 0.6)
        courbe(38.6, 50.6, 40.0, 49.2, 42.0, 49.8, "#FFFFFF", 0.8)
        courbe(40.4, 59.0, 42.4, 59.8, 44.6, 59.0, "#FFB2CE", 0.6)
        # Narine, œil à longs cils, sourcil inquiet
        courbe(45.4, 50.2, 46.4, 49.6, 47.6, 50.4, "#7E3E32", 0.7)
        ovale(56.6, 49.4, 2.5, 2.4, "#FFFFFF")
        ovale(57.6, 49.0, 1.4, 1.5, "#4E2A22")
        ovale(57.2, 48.4, 0.45, 0.45, "#FFFFFF")
        remplir(
            trace((53.6, 48.8), (55.4, 45.6, 59.6, 47.6), (57.0, 47.6, 53.6, 48.8)),
            "#C27EB2",
        )
        for k in range(5):
            x, y = 53.4 + 1.3 * k, 48.4 - 1.5 * math.sin(math.pi * (k + 0.6) / 5)
            courbe(
                x,
                y,
                x - 1.2 + 0.2 * k,
                y - 1.0,
                x - 1.7 + 0.5 * k,
                y - 2.7,
                "#2E1A26",
                0.55,
            )
        # Oreille avant, houppette
        remplir(
            trace((60.4, 45.4), (61.0, 39.6, 64.4, 38.4), (65.6, 42.6, 63.4, 46.8)),
            sable_,
        )
        remplir(
            trace((61.6, 45.0), (62.2, 41.4, 64.0, 40.4), (64.4, 43.0, 63.0, 45.6)),
            "#E29A7E",
        )

    def chameau():
        """Grand dromadaire crème, écharpe de concours et air innocent."""
        fonce, brun, sable_, creme = "#A2643E", "#D29A62", "#F2C68E", "#FFE8C2"
        ovale(80, 91.4, 21, 2.0, rgba("#5E1A2E", 140))
        # Pattes du fond
        for pts in (
            [(76.4, 72.0), (76.6, 81.0), (76.0, 89.6)],
            [(90.4, 72.0), (91.8, 80.6), (89.6, 89.6)],
        ):
            membre(pts, (3.0, 1.6, 1.3), fonce)
            ovale(pts[-1][0] - 0.6, 90.4, 2.5, 1.3, fonce)
        # Corps, bosse et cou d'un seul tenant
        corps = trace(
            (66.0, 47.0),
            (70.0, 52.0, 69.6, 60.0),
            (70.0, 63.6, 73.4, 62.0),
            (77.0, 59.6, 78.6, 54.0),
            (81.0, 45.6, 85.0, 45.4),
            (90.0, 46.0, 91.6, 56.0),
            (97.6, 58.6, 98.6, 66.0),
            (99.6, 75.0, 94.0, 76.4),
            (84.0, 80.6, 74.4, 77.6),
            (66.0, 78.0, 62.6, 70.0),
            (59.4, 64.0, 57.4, 56.0),
        )
        remplir(corps, degrade(0, 45, 0, 79, creme, sable_, brun))
        pelage(
            [(79.6, 53.0), (82.6, 47.0), (86.4, 46.6), (90.0, 52.0)],
            1.8,
            2.8,
            0.0,
            0.9,
            ("#FFF6E2", sable_, brun),
            0.34,
            4,
            70,
        )
        pelage(
            [(61.0, 63.0), (63.6, 70.0), (67.6, 76.0)],
            1.5,
            3.0,
            -0.1,
            0.95,
            ("#FFF6E2", sable_, brun),
            0.34,
            6,
            60,
        )
        # Queue
        membre([(97.6, 63.0), (100.4, 68.0), (99.4, 75.0)], (0.9, 0.7, 0.5), fonce)
        # Pattes de devant
        for pts in (
            [(70.4, 72.0), (69.4, 81.4), (70.4, 89.6)],
            [(94.0, 70.6), (95.8, 80.6), (94.2, 89.6)],
        ):
            membre(
                pts, (3.8, 1.9, 1.5), degrade(0, 71, 0, 90, rgba(brun, 0), brun, sable_)
            )
            membre(pts[1:], (1.9, 1.5), degrade(0, 79, 0, 90, brun, sable_))
            ovale(pts[1][0] - 0.2, 81.2, 1.9, 1.5, sable_)
            ovale(pts[-1][0] - 0.6, 90.6, 2.8, 1.4, "#8E5A42")
        # Tapis de selle tissé et pompons
        selle = trace(
            (77.0, 58.4),
            (85.0, 54.0, 92.6, 57.6),
            (94.0, 66.0, 93.4, 71.0),
            (85.0, 74.6, 77.0, 71.4),
            (76.0, 64.0, 77.0, 58.4),
        )
        remplir(selle, "#1E7E8E")
        with decoupe(selle):
            for y, c in ((59.0, "#F2467E"), (63.6, "#FFC23E"), (68.2, "#F2467E")):
                trait(
                    trace(
                        *[
                            (74 + 1.7 * k, y + (1.5 if k % 2 else -0.4))
                            for k in range(14)
                        ],
                        ferme=False
                    ),
                    c,
                    1.1,
                )
            trait(trace((76, 71), (85, 74.0, 94, 70.4), ferme=False), "#FFF2DE", 1.0)
        for k in range(7):
            x = 78.0 + 2.5 * k
            y = 72.6 + 1.2 * math.sin(math.pi * k / 6)
            ovale(x, y, 0.8, 0.8, "#FFC23E")
            ligne(x, y + 0.5, x, y + 2.6, "#F2467E", 0.7)
        # Collier de perles
        for k in range(9):
            t = k / 8
            ovale(
                59.4 + 10.6 * t,
                62.4 + 2.6 * math.sin(math.pi * t) - 2.0 * t,
                0.95,
                0.95,
                ("#FFC23E", "#2EAEC2", "#F2467E")[k % 3],
            )
        # Goutte de sueur
        remplir(
            trace((68.4, 41.6), (66.4, 45.4, 68.4, 46.0), (70.4, 45.4, 68.4, 41.6)),
            "#A2EAFF",
        )

    def seringue():
        """Pièce à conviction, mal cachée derrière la patte."""
        with repere(66.0, 88.4, 1.0, 26):
            remplir(
                rect(-5.0, -1.3, 7.0, 2.6),
                degrade(0, -1.3, 0, 1.3, "#FFFFFF", "#D2F2FA", "#8EC2DA"),
            )
            remplir(rect(-5.0, -0.9, 4.2, 1.8), "#F2467E")
            for k in range(4):
                ligne(-3.8 + 1.4 * k, -1.2, -3.8 + 1.4 * k, -0.2, "#3E5E7E", 0.3)
            remplir(rect(2.0, -0.6, 1.4, 1.2), "#7E9EB2")
            remplir(rect(3.4, -2.0, 0.8, 4.0), "#7E9EB2")
            ligne(-5.0, 0, -8.4, 0, "#5E7A92", 0.4)

    def chamelon():
        """Le petit, au naturel, a gagné la médaille d'or."""
        fonce, brun, sable_, creme = "#A2643E", "#DEA86E", "#F6D09E", "#FFEED2"
        with repere(48.0, 91.4):
            ovale(0, 0, 9, 1.3, rgba("#5E1A2E", 140))
            for x, c in ((-1.4, fonce), (5.4, fonce), (-3.4, brun), (4.0, brun)):
                membre([(x, -9.0), (x + 0.4, -4.6), (x, -1.0)], (1.4, 0.85, 0.7), c)
                ovale(x - 0.3, -0.5, 1.2, 0.7, fonce)
            corps = trace(
                (-5.0, -20.4),
                (-2.0, -16.0, -1.4, -13.4),
                (0.4, -13.4, 1.4, -15.4),
                (3.4, -18.4, 5.0, -14.6),
                (8.0, -13.0, 7.4, -9.0),
                (4.0, -6.0, -2.4, -7.0),
                (-6.4, -8.4, -7.2, -13.4),
                (-8.0, -17.0, -8.8, -19.0),
            )
            remplir(corps, degrade(0, -20, 0, -6, creme, sable_, brun))
            pelage(
                [(0.6, -13.6), (3.2, -16.6), (5.4, -13.6)],
                0.9,
                1.7,
                0,
                0.9,
                ("#FFFFFF", brun),
                0.3,
                3,
                40,
            )
            remplir(
                trace(
                    (-5.2, -24.4),
                    (-4.6, -28.4, -2.6, -28.4),
                    (-2.2, -25.4, -3.8, -23.4),
                ),
                brun,
            )
            remplir(
                trace(
                    (-3.6, -20.6),
                    (-3.4, -25.6, -7.4, -25.8),
                    (-11.0, -25.8, -12.4, -23.0),
                    (-15.4, -22.2, -15.2, -20.0),
                    (-14.6, -17.6, -11.0, -17.8),
                    (-4.4, -16.4, -3.6, -20.6),
                ),
                degrade(0, -26, 0, -17, creme, sable_, brun),
            )
            courbe(-9.6, -22.0, -8.4, -23.6, -7.0, -22.0, "#3E2226", 0.6)
            ovale(-7.2, -19.8, 1.2, 0.8, rgba("#FF7E7E", 160))
            courbe(-14.0, -19.2, -12.0, -17.9, -10.0, -19.6, "#5E2E2E", 0.5)
            ovale(-14.2, -21.2, 0.34, 0.26, "#5E2E2E")
            # Ruban et médaille d'or
            trait(
                trace((-7.8, -15.6), (-4.6, -11.0), (-1.4, -14.4), ferme=False),
                "#2E8EC2",
                1.0,
            )
            remplir(etoile(-4.6, -9.4, 3.2, 0.84, 12), "#F2A22E")
            ovale(-4.6, -9.4, 2.2, 2.2, "#FFE27E")
            trait(
                trace((-5.3, -10.2), (-4.4, -10.8), (-4.4, -8.2), ferme=False),
                "#A2521E",
                0.6,
            )

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Al-Qatt al-Asiri, peintures murales des femmes de l'Asir."""
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#FFF8EE"))
        pas = 12.5
        tons = ("#E22E3E", "#F2A21E", "#1E9E72", "#1E6EC2")
        for k in range(8):
            x = pas * k
            # Bloc de triangles emboîtés
            for l, c in (
                (1.0, "#1E1A26"),
                (0.78, tons[k % 4]),
                (0.42, "#FFF8EE"),
                (0.2, tons[(k + 2) % 4]),
            ):
                remplir(
                    trace(
                        (x + 3.2 - 3.1 * l, 99.8),
                        (x + 3.2, 99.8 - 6.0 * l),
                        (x + 3.2 + 3.1 * l, 99.8),
                    ),
                    c,
                )
            # Bandes verticales
            for d, c in ((6.5, "#1E1A26"), (7.3, tons[(k + 1) % 4]), (8.1, "#1E1A26")):
                remplir(rect(x + d, 93, 0.8, 7.5), c)
            # Losanges superposés
            for j in range(3):
                y = 94.5 + 2.3 * j
                remplir(
                    trace(
                        (x + 9.1, y),
                        (x + 10.7, y - 1.15),
                        (x + 12.3, y),
                        (x + 10.7, y + 1.15),
                    ),
                    tons[(k + j + 3) % 4],
                )
        ligne(-1, 99.9, 101, 99.9, "#1E1A26", 0.6)
        ligne(-1, 92.9, 101, 92.9, "#1E1A26", 0.9)

    def drapeau():
        """Vert, profession de foi et sabre blancs."""
        l, h = 18.9, 12.6
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#005430"))
            with repere(0, 0, h / 600):
                for forme in BLASON.split("|"):
                    p = QPainterPath()
                    for contour in forme.split("/"):
                        p.addPolygon(
                            QPolygonF(
                                [
                                    QPointF(*map(float, c.split(",")))
                                    for c in contour.split()
                                ]
                            )
                        )
                        p.closeSubpath()
                    remplir(p, "#FFFFFF")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        montgolfiere(47.0, 14.0, 1.0, "#F2467E", "#FFD25E")
        montgolfiere(60.6, 27.0, 0.56, "#FFFFFF", "#E2622E")
        montgolfiere(91.6, 11.0, 0.66, "#7E4EB2", "#FFB23E")
        falaise()
        tombeau()
        sable()
        oasis()
        chameau()
        tete_chameau()
        seringue()
        chamelon()
        juge()
        ardoise()
        loupe()
        assombrir_bords("#5E2A4E", 50)
        frise()
        drapeau()
    finally:
        painter.restore()
