################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_9_Traits                                      #
# 4.3.9.4 – Icônes de la langue et de la richesse, dans un carré de 24 × 24    #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QPainter, QPen

from _4_Interface._4_3_Dessins._4_3_0_outils import bloc, disque, facette

# Lettre propre à chaque langue. Les autres s'écrivent « Aa ».
LETTRES = {
    "albanais": "ë",
    "allemand": "ß",
    "amharique": "አ",
    "arabe": "ع",
    "arménien": "Ա",
    "azéri": "ə",
    "bengali": "অ",
    "biélorusse": "Ў",
    "birman": "က",
    "bulgare": "Ъ",
    "chinois": "文",
    "coréen": "한",
    "danois": "æ",
    "divehi": "ދ",
    "dzongkha": "ཀ",
    "espagnol": "ñ",
    "estonien": "õ",
    "finnois": "ä",
    "français": "ç",
    "féroïen": "ð",
    "grec": "Ω",
    "géorgien": "ქ",
    "hindi": "अ",
    "hongrois": "ő",
    "hébreu": "א",
    "islandais": "þ",
    "japonais": "あ",
    "kazakh": "Қ",
    "khmer": "ខ",
    "kirghiz": "Ң",
    "lao": "ລ",
    "letton": "ķ",
    "lituanien": "ė",
    "macédonien": "Ќ",
    "maltais": "ħ",
    "mongol": "Ө",
    "norvégien": "ø",
    "népalais": "न",
    "ourdou": "ے",
    "persan": "پ",
    "polonais": "ł",
    "portugais": "ã",
    "roumain": "ț",
    "russe": "Я",
    "serbo-croate": "đ",
    "singhalais": "අ",
    "slovaque": "ľ",
    "slovène": "č",
    "suédois": "å",
    "tadjik": "Ҷ",
    "tchèque": "ř",
    "thaï": "ท",
    "tigrigna": "ት",
    "turc": "ğ",
    "turkmène": "ý",
    "ukrainien": "Ї",
    "vietnamien": "ơ",
}

# Polices de Windows, la seconde pour les écritures éthiopiennes
POLICES = ["Segoe UI", "Ebrima"]


# 1 -- Dessins -----------------------------------------------------------------


def dessiner_langue(painter: QPainter, langue: str) -> None:
    """Bulle où s'inscrit une lettre de la langue."""

    bloc(painter, 1.5, 2.5, 22.5, 18, "#8E7CC3", 5)
    facette(painter, "#8E7CC3", (6, 16.5), (13, 16.5), (6.5, 22.5))

    police = QFont()
    police.setFamilies(POLICES)
    police.setPixelSize(13)
    police.setBold(True)
    painter.setFont(police)
    painter.setPen(QColor("#FFFFFF"))
    painter.drawText(
        QRectF(1.5, 2, 21, 15.5),
        Qt.AlignmentFlag.AlignCenter,
        LETTRES.get(langue, "Aa"),
    )


def dessiner_pieces(painter: QPainter, nombre: int) -> None:
    """Pile d'une à quatre pièces d'or."""

    for i in range(nombre):
        y = 20.3 - i * 4.6
        painter.setPen(QPen(QColor("#A8741B"), 0.8))
        painter.setBrush(QColor("#D99C2B"))
        painter.drawRoundedRect(QRectF(4, y - 3, 16, 4.9), 2.4, 2.4)
        disque(painter, "#FFD568", 12, y - 2.4, 7.6, 1.9)
