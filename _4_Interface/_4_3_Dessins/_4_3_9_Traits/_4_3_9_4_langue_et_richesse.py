################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_9_Traits                                      #
# 4.3.9.4 – Icônes de la langue et de la richesse, dans un carré de 24 × 24    #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF
from PyQt6.QtGui import QColor, QFont, QFontMetricsF, QPainter, QPen

from _4_Interface._4_3_Dessins._4_3_0_outils import bloc, disque, facette

# Lettre propre à chaque langue. Les autres s'écrivent « Aa ».
LETTRES = {
    "abkhaze": "Ҩ",
    "akan": "ɔ",
    "albanais": "ë",
    "allemand": "ß",
    "amharique": "አ",
    "arabe": "ع",
    "arménien": "Ա",
    "assamais": "ৰ",
    "azéri": "ə",
    "bachkir": "ҙ",
    "baloutchi": "ب",
    "bengali": "অ",
    "berbère": "ⵣ",
    "birman": "က",
    "biélorusse": "Ў",
    "bulgare": "Ъ",
    "cachemiri": "ؠ",
    "cantonais": "佢",
    "chinois": "文",
    "coréen": "한",
    "danois": "æ",
    "divehi": "ދ",
    "dzongkha": "ཀ",
    "espagnol": "ñ",
    "estonien": "õ",
    "finnois": "ä",
    "fon": "ɖ",
    "français": "ç",
    "féroïen": "ð",
    "gallois": "ŵ",
    "grec": "Ω",
    "guarani": "ĩ",
    "gujarati": "ગ",
    "géorgien": "ქ",
    "haoussa": "ɗ",
    "hindi": "अ",
    "hongrois": "ő",
    "hébreu": "א",
    "iakoute": "ҕ",
    "igbo": "ị",
    "inuktitut": "ᐃ",
    "islandais": "þ",
    "japonais": "あ",
    "kannada": "ಕ",
    "karen": "ၡ",
    "kazakh": "Қ",
    "khakasse": "ӌ",
    "khmer": "ខ",
    "kirghiz": "Ң",
    "konkani": "क",
    "kurde": "ê",
    "lao": "ລ",
    "letton": "ķ",
    "lituanien": "ė",
    "macédonien": "Ќ",
    "malayalam": "മ",
    "maltais": "ħ",
    "mandingue": "ɲ",
    "manipuri": "ꯃ",
    "marathi": "ळ",
    "maïthili": "म",
    "mizo": "ṭ",
    "mongol": "Ө",
    "mooré": "ʋ",
    "môn": "ၜ",
    "norvégien": "ø",
    "népalais": "न",
    "odia": "ଓ",
    "ossète": "ӕ",
    "oudmourte": "ӵ",
    "ourdou": "ے",
    "ouzbek": "oʻ",
    "ouïghour": "ۋ",
    "pachto": "ښ",
    "pendjabi": "ਪ",
    "persan": "پ",
    "peul": "ɓ",
    "polonais": "ł",
    "portugais": "ã",
    "roumain": "ț",
    "russe": "Я",
    "same": "ŧ",
    "serbo-croate": "đ",
    "shan": "ၵ",
    "sindhi": "ڄ",
    "singhalais": "අ",
    "slovaque": "ľ",
    "slovène": "č",
    "suédois": "å",
    "tadjik": "Ҷ",
    "tamoul": "த",
    "tatar": "җ",
    "tchouvache": "ҫ",
    "tchèque": "ř",
    "thaï": "ท",
    "tibétain": "བ",
    "tigrigna": "ት",
    "tigré": "ግ",
    "touareg": "ⵞ",
    "turc": "ğ",
    "turkmène": "ý",
    "télougou": "త",
    "ukrainien": "Ї",
    "vietnamien": "ơ",
    "yoruba": "ẹ",
    "éwé": "ɛ",
}

# Polices de Windows : latine, puis africaines, indiennes et inuktitut
POLICES = ["Segoe UI", "Ebrima", "Nirmala UI", "Gadugi"]


# 1 -- Dessins -----------------------------------------------------------------


def dessiner_langue(painter: QPainter, langue: str) -> None:
    """Bulle où s'inscrit une lettre de la langue."""

    bloc(painter, 1.5, 2.5, 22.5, 18, "#8E7CC3", 5)
    facette(painter, "#8E7CC3", (6, 16.5), (13, 16.5), (6.5, 22.5))

    police = QFont()
    police.setFamilies(POLICES)
    police.setPixelSize(13)
    police.setBold(True)

    # Le tracé de la lettre est centré dans la bulle, et réduit s'il en sort
    lettre = LETTRES.get(langue, "Aa")
    trace = QFontMetricsF(police).tightBoundingRect(lettre)
    echelle = min(1, 17 / trace.width(), 12 / trace.height())

    painter.save()
    painter.translate(12, 10.25)
    painter.scale(echelle, echelle)
    painter.setFont(police)
    painter.setPen(QColor("#FFFFFF"))
    painter.drawText(QPointF(0, 0) - trace.center(), lettre)
    painter.restore()


def dessiner_pieces(painter: QPainter, nombre: int) -> None:
    """Pile d'une à quatre pièces d'or."""

    for i in range(nombre):
        y = 20.3 - i * 4.6
        painter.setPen(QPen(QColor("#A8741B"), 0.8))
        painter.setBrush(QColor("#D99C2B"))
        painter.drawRoundedRect(QRectF(4, y - 3, 16, 4.9), 2.4, 2.4)
        disque(painter, "#FFD568", 12, y - 2.4, 7.6, 1.9)
