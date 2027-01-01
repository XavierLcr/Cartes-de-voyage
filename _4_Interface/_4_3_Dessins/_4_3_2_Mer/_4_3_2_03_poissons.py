################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_2_Mer                                         #
# 4.3.2.3 – Poissons tropicaux                                                 #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath

from _0_Utilitaires._0_02_couleurs import avec_alpha, degrade_haut_bas, melanger
from _4_Interface._4_3_Dessins._4_3_0_outils import (
    courbe,
    crayon,
    dessiner_oeil,
    nageoire,
    preparer,
)

# Demi-hauteur du corps, forme de la queue et couleurs de chaque espèce
ESPECES = {
    "clown": {
        "hauteur": 0.165,
        "queue": "ronde",
        "corps": "#F2802B",
        "nageoires": "#EE7524",
    },
    "chirurgien": {
        "hauteur": 0.205,
        "queue": "fourche",
        "corps": "#2E78DC",
        "nageoires": "#2A63C4",
        "couleur_queue": "#F7CF3C",
    },
    "papillon": {
        "hauteur": 0.250,
        "queue": "ronde",
        "corps": "#F8CB37",
        "nageoires": "#F3B826",
    },
    "gramma": {
        "hauteur": 0.140,
        "queue": "fourche",
        "corps": "#8C4BC4",
        "nageoires": "#A864D6",
        "couleur_queue": "#F6C63F",
    },
    "sardine": {
        "hauteur": 0.098,
        "queue": "fourche",
        "corps": "#7FA6C4",
        "nageoires": "#8FB0C8",
    },
}


# 1 -- Formes ------------------------------------------------------------------


def _chemin_corps(h: float) -> QPainterPath:
    """Corps du poisson, du museau à la base de la queue."""

    return courbe(
        [
            (0.46, 0.015),
            (0.34, -0.60 * h),
            (0.17, -h),
            (-0.03, -0.96 * h),
            (-0.20, -0.52 * h),
            (-0.31, -0.040),
            (-0.31, 0.040),
            (-0.20, 0.52 * h),
            (-0.02, 0.97 * h),
            (0.18, 0.98 * h),
            (0.35, 0.62 * h),
        ],
        fermee=True,
    )


def _chemin_queue(forme: str) -> QPainterPath:
    """Nageoire de la queue, fourchue ou arrondie."""

    if forme == "ronde":
        return courbe(
            [
                (-0.27, -0.035),
                (-0.39, -0.125),
                (-0.48, -0.105),
                (-0.505, 0.0),
                (-0.48, 0.105),
                (-0.39, 0.125),
                (-0.27, 0.035),
            ],
            fermee=True,
        )

    return nageoire(
        (-0.26, -0.035),
        ((-0.38, -0.07), (-0.52, -0.19)),
        ((-0.46, -0.05), (-0.42, 0.0)),
        ((-0.46, 0.05), (-0.52, 0.19)),
        ((-0.38, 0.07), (-0.26, 0.035)),
    )


# 2 -- Livrées -----------------------------------------------------------------


def _dessiner_livree(painter: QPainter, espece: str, h: float) -> None:
    """Peint les motifs de l'espèce. Le dessin est limité au corps."""

    if espece == "clown":
        # Trois bandes blanches bordées de noir
        for x, largeur in ((0.225, 0.075), (-0.035, 0.080), (-0.265, 0.040)):
            bande = QPainterPath(QPointF(x + 0.02, -0.26))
            bande.quadTo(x - 0.045, 0.0, x + 0.02, 0.26)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(crayon("#2B1D1A", largeur + 0.034))
            painter.drawPath(bande)
            painter.setPen(crayon("#FFFDF8", largeur))
            painter.drawPath(bande)

    elif espece == "chirurgien":
        # Grande tache sombre du dos, ouverte sur le flanc
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#14224F"))
        painter.drawPath(
            courbe(
                [
                    (0.27, -0.055),
                    (0.14, -0.19),
                    (-0.08, -0.20),
                    (-0.33, -0.06),
                    (-0.33, 0.05),
                    (-0.16, 0.045),
                    (0.02, 0.085),
                    (0.12, 0.030),
                ],
                fermee=True,
            )
        )
        painter.setBrush(QColor("#3E8CEB"))
        painter.save()
        painter.translate(-0.045, -0.030)
        painter.rotate(6)
        painter.drawEllipse(QPointF(0, 0), 0.105, 0.052)
        painter.restore()

    elif espece == "papillon":
        # Museau blanc, bandeau noir sur l'œil et rayures fines
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#FFF9E8"))
        painter.drawPath(
            nageoire(
                (0.50, -0.30), ((0.12, 0.0), (0.50, 0.30)), ((0.9, 0), (0.5, -0.3))
            )
        )
        painter.setPen(crayon("#2A2530", 0.055))
        bandeau = QPainterPath(QPointF(0.225, -0.25))
        bandeau.quadTo(0.33, -0.02, 0.255, 0.22)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(bandeau)
        painter.setPen(crayon(QColor(214, 128, 24, 150), 0.016))
        for i in range(5):
            x = 0.10 - i * 0.075
            rayure = QPainterPath(QPointF(x, -0.26))
            rayure.quadTo(x - 0.07, -0.05, x - 0.02, 0.22)
            painter.drawPath(rayure)
        painter.setPen(crayon("#2A2530", 0.030))
        painter.drawLine(QPointF(-0.275, -0.07), QPointF(-0.275, 0.07))

    elif espece == "gramma":
        # Violet à l'avant, jaune d'or à l'arrière
        fondu = QLinearGradient(0.10, 0, -0.10, 0)
        fondu.setColorAt(0.0, QColor(248, 200, 60, 0))
        fondu.setColorAt(1.0, QColor(248, 200, 60, 255))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(fondu)
        painter.drawRect(-1, -1, 2, 2)

    else:  # sardine
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(
            degrade_haut_bas(
                -h,
                h,
                (0.0, "#3E6E96"),
                (0.38, "#7FB0CE"),
                (0.50, "#F2F8FB"),
                (1.0, "#CBDCE6"),
            )
        )
        painter.drawRect(-1, -1, 2, 2)
        painter.setBrush(QColor(38, 66, 96, 170))
        for i in range(5):
            painter.drawEllipse(QPointF(0.17 - i * 0.085, -0.022), 0.012, 0.012)


# 3 -- Fonction de création du poisson -----------------------------------------


def _dessiner_poisson(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    sens: float,
    couleur: QColor | None = None,
    phase: float = 0.0,
    espece: str = "clown",
    **kwargs,
) -> None:
    """
    Dessine un poisson tropical de longueur ``taille``.

    espece : 'clown', 'chirurgien', 'papillon', 'gramma' ou 'sardine'.
    couleur : remplace la couleur du corps de l'espèce.
    phase : avancée de la nage, en radians. Vue de profil, la queue bat vers
    nous : elle raccourcit et s'allonge.
    """

    fiche = ESPECES[espece]
    h = fiche["hauteur"]
    teinte = QColor(couleur) if couleur else QColor(fiche["corps"])
    teinte_nageoires = QColor(fiche["nageoires"])
    contour = melanger(teinte, "#1B1630", 0.58)
    trait = crayon(contour, 0.020)
    battement = math.sin(phase)

    preparer(painter, centre, taille, sens)

    # Queue
    painter.save()
    painter.translate(-0.27, 0)
    painter.scale(0.80 + 0.20 * battement, 1.0 + 0.05 * battement)
    painter.translate(0.27, 0)
    queue = QColor(fiche.get("couleur_queue", fiche["nageoires"]))
    degrade_queue = QLinearGradient(-0.27, 0, -0.51, 0)
    degrade_queue.setColorAt(0.0, queue)
    degrade_queue.setColorAt(1.0, melanger(queue, "#FFFFFF", 0.30))
    painter.setPen(trait)
    painter.setBrush(degrade_queue)
    painter.drawPath(_chemin_queue(fiche["queue"]))
    painter.setPen(crayon(avec_alpha(contour, 90), 0.010))
    for y in (-0.07, 0.0, 0.07):
        painter.drawLine(QPointF(-0.31, y * 0.35), QPointF(-0.42, y))
    painter.restore()

    # Nageoires du dos et du ventre
    painter.setPen(trait)
    painter.setBrush(
        degrade_haut_bas(
            -h - 0.10,
            -h * 0.6,
            (0.0, melanger(teinte_nageoires, "#FFFFFF", 0.28)),
            (1.0, teinte_nageoires),
        )
    )
    creux = 0.012 * battement
    painter.drawPath(
        nageoire(
            (0.19, -h * 0.90),
            ((0.10, -h - 0.105), (-0.06, -h - 0.080 + creux)),
            ((-0.17, -h - 0.045), (-0.235, -h * 0.62 - 0.050 + creux)),
            ((-0.21, -h * 0.55), (-0.225, -h * 0.30)),
        )
    )
    painter.drawPath(
        nageoire(
            (0.01, h * 0.90),
            ((-0.05, h + 0.080), (-0.17, h * 0.80 + 0.070 - creux)),
            ((-0.20, h * 0.55), (-0.22, h * 0.32)),
        )
    )
    painter.drawPath(
        nageoire(
            (0.17, h * 0.88),
            ((0.12, h + 0.075), (0.03, h + 0.085 + creux)),
            ((0.05, h * 0.95), (0.05, h * 0.85)),
        )
    )

    # Corps, livrée et volume
    corps = _chemin_corps(h)
    painter.save()
    painter.setClipPath(corps, Qt.ClipOperation.IntersectClip)
    painter.fillPath(corps, teinte)
    _dessiner_livree(painter, espece, h)
    painter.fillPath(
        corps,
        degrade_haut_bas(
            -h,
            h,
            (0.0, QColor(255, 255, 255, 95)),
            (0.32, QColor(255, 255, 255, 20)),
            (0.60, QColor(255, 255, 255, 0)),
            (1.0, QColor(20, 24, 60, 80)),
        ),
    )
    painter.restore()
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(trait)
    painter.drawPath(corps)

    # Ouïe et bouche
    if espece != "clown":
        painter.setPen(crayon(avec_alpha(contour, 130), 0.014))
        ouie = QPainterPath(QPointF(0.185, -h * 0.42))
        ouie.quadTo(0.135, 0.0, 0.185, h * 0.45)
        painter.drawPath(ouie)
    painter.setPen(crayon(avec_alpha(contour, 200), 0.014))
    bouche = QPainterPath(QPointF(0.445, 0.032))
    bouche.quadTo(0.415, 0.052, 0.385, 0.040)
    painter.drawPath(bouche)

    # Œil
    dessiner_oeil(painter, 0.305, -h * 0.24, 0.042 if h < 0.12 else 0.050)

    # Nageoire pectorale, au premier plan
    painter.save()
    painter.translate(0.085, h * 0.22)
    painter.rotate(24 + 20 * math.sin(phase + 0.9))
    painter.setPen(crayon(contour, 0.016))
    painter.setBrush(
        melanger(queue if espece == "chirurgien" else teinte_nageoires, "#FFFFFF", 0.22)
    )
    painter.drawPath(
        nageoire(
            (0.0, -0.030),
            ((-0.09, -0.062), (-0.145, -0.010)),
            ((-0.11, 0.050), (0.0, 0.030)),
        )
    )
    painter.restore()

    painter.restore()
