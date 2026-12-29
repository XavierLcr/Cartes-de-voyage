################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires                                                               #
# 0.10 – Classe d'outil de sélection d'une date                                #
################################################################################


# 0 -- Introduction ------------------------------------------------------------


from PyQt6.QtWidgets import QDateEdit
from PyQt6.QtCore import QDate

# 1 -- Classe de sélection du mois et de l'année -------------------------------


class SelecteurDate(QDateEdit):
    """Champ de saisie d'une date avec calendrier popup.

    La date est affichée au jour près et peut être fournie au format
    ``AAAA-MM-JJ`` lors de la construction.
    """

    def __init__(self, parent=None, date=None):
        """Initialise le champ avec la date fournie ou la date du jour."""
        super().__init__(parent)

        # ✔ affichage au jour près
        self.setDisplayFormat("dd/MM/yyyy")

        # Calendrier popup (recommandé pour sélection jour)
        self.setCalendarPopup(True)

        # Taille en points et non en pixels : pour dessiner la flèche du champ et
        # celle du mois, le style de Windows 11 relit la taille en points, qui vaut
        # -1 si la police est en pixels, d'où l'alerte « QFont::setPointSize ».
        # 9.75pt équivaut aux 13px du style principal.
        self.setStyleSheet("QWidget { font-size: 9.75pt; }")

        self.calendarWidget().setStyleSheet("""
            QCalendarWidget {
                color: black;
                background-color: white;
            }

            QCalendarWidget QToolButton {
                color: black;
                background-color: #f0f0f0;
            }

            QCalendarWidget QMenu {
                color: black;
                background-color: white;
            }
        """)

        # date par défaut
        if date is not None:
            year, month, day = map(int, date.split("-"))
            qdate = QDate(year, month, day)
        else:
            qdate = QDate.currentDate()

        self.setDate(qdate)

    def obtenir_date(self):
        """Retourne la date sélectionnée (QDate)."""
        return self.date()

    def obtenir_date_str(self, format_sortie="yyyy-MM-dd"):
        """Retourne la date sélectionnée en string."""
        return self.date().toString(format_sortie)
