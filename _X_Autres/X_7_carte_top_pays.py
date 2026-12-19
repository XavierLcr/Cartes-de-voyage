################################################################################
# Projet de cartes de voyage                                                   #
# _X_Autres/                                                                   #
# X.7 – Test autonome des cartes de classement                                 #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------

import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

from PyQt6.QtCore import Qt, QPointF, QRectF
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import (
    QApplication,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

# 1 -- Paramètres ---------------------------------------------------------------

RACINE_PROJET = Path(__file__).resolve().parents[1]

# Laisser à None pour détecter automatiquement la classe dans _4_Interface.
# En cas de doublon, indiquer ici le chemin relatif du fichier à tester.
CHEMIN_FICHIER_CARTE = None

LARGEUR_CARTE = 178
HAUTEUR_CARTE = 226
NOMBRE_COLONNES_MAX = 3

# La classe n'utilise ici que la couleur de l'ombre du thème.
THEME_TEST = SimpleNamespace(ombre=QColor(48, 42, 33, 55))


# 2 -- Chargement de la classe du projet ---------------------------------------


def charger_classe_carte():
    """Charge uniquement le module qui définit CarteClassementPays."""

    sys.path.insert(0, str(RACINE_PROJET))

    if CHEMIN_FICHIER_CARTE is not None:
        chemin = (RACINE_PROJET / CHEMIN_FICHIER_CARTE).resolve()
    else:
        dossier = RACINE_PROJET / "_4_Interface"
        candidats = []
        for fichier in dossier.rglob("*.py"):
            if "__pycache__" in fichier.parts:
                continue
            try:
                if "class CarteClassementPays" in fichier.read_text(encoding="utf-8"):
                    candidats.append(fichier)
            except (OSError, UnicodeDecodeError):
                pass

        if not candidats:
            raise FileNotFoundError(
                "Classe CarteClassementPays introuvable dans _4_Interface."
            )

        candidats.sort(
            key=lambda p: (
                "4_2_3" not in p.stem and "classement" not in p.stem.lower(),
                len(p.parts),
            )
        )
        chemin = candidats[0]

        if len(candidats) > 1:
            print("Plusieurs versions trouvées ; fichier retenu :", chemin)

    if not chemin.is_file():
        raise FileNotFoundError(f"Fichier introuvable : {chemin}")

    print(f"Module testé : {chemin}")

    nom_module = "_module_carte_classement_test"
    spec = importlib.util.spec_from_file_location(nom_module, chemin)
    if spec is None or spec.loader is None:
        raise ImportError(f"Chargement impossible : {chemin}")

    module = importlib.util.module_from_spec(spec)
    sys.modules[nom_module] = module
    spec.loader.exec_module(module)

    print(f"CarteClassementPays chargée depuis : {chemin}")
    return module.CarteClassementPays


# 3 -- Illustrations vectorielles de démonstration -----------------------------


def creer_illustration(motif: str, couleur: str):
    """Crée une illustration simple pour tester la taille et l'intégration."""

    def dessiner(painter: QPainter, centre: QPointF, taille: float):
        painter.save()
        try:
            painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
            painter.scale(taille, taille)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)

            # Fond illustré, soleil et paysage.
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(couleur))
            painter.drawEllipse(QRectF(0.13, 0.12, 0.74, 0.74))
            painter.setBrush(QColor("#E9D7AE"))
            painter.drawEllipse(QRectF(0.62, 0.22, 0.16, 0.16))

            paysage = QPainterPath()
            paysage.moveTo(0.12, 0.76)
            paysage.lineTo(0.35, 0.48)
            paysage.lineTo(0.47, 0.61)
            paysage.lineTo(0.65, 0.39)
            paysage.lineTo(0.88, 0.76)
            paysage.closeSubpath()
            painter.setBrush(QColor("#66847C"))
            painter.drawPath(paysage)

            # Motif principal propre à chaque vignette.
            pen = QPen(QColor("#F6F0E4"), 0.022)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
            painter.setPen(pen)
            painter.setBrush(QColor("#B96F59"))

            if motif == "tour":
                painter.drawLine(QPointF(0.50, 0.27), QPointF(0.50, 0.75))
                painter.drawLine(QPointF(0.50, 0.27), QPointF(0.39, 0.75))
                painter.drawLine(QPointF(0.50, 0.27), QPointF(0.61, 0.75))
                painter.drawLine(QPointF(0.42, 0.59), QPointF(0.58, 0.59))
                painter.drawLine(QPointF(0.38, 0.77), QPointF(0.62, 0.77))
            elif motif == "maison":
                painter.setPen(Qt.PenStyle.NoPen)
                painter.drawRect(QRectF(0.34, 0.53, 0.32, 0.23))
                toit = QPainterPath()
                toit.moveTo(0.28, 0.55)
                toit.lineTo(0.50, 0.35)
                toit.lineTo(0.72, 0.55)
                toit.closeSubpath()
                painter.drawPath(toit)
                painter.setPen(pen)
                painter.drawLine(QPointF(0.50, 0.63), QPointF(0.50, 0.76))
            elif motif == "pagode":
                painter.setPen(Qt.PenStyle.NoPen)
                painter.drawRect(QRectF(0.43, 0.48, 0.14, 0.29))
                for y, demi_largeur in ((0.43, 0.24), (0.57, 0.19), (0.69, 0.15)):
                    toit = QPainterPath()
                    toit.moveTo(0.50 - demi_largeur, y + 0.05)
                    toit.quadTo(0.50, y - 0.03, 0.50 + demi_largeur, y + 0.05)
                    toit.closeSubpath()
                    painter.drawPath(toit)
            elif motif == "arche":
                painter.setPen(Qt.PenStyle.NoPen)
                painter.drawRoundedRect(QRectF(0.34, 0.43, 0.32, 0.36), 0.04, 0.04)
                painter.setBrush(QColor("#E8D9C1"))
                arche = QPainterPath()
                arche.moveTo(0.42, 0.79)
                arche.lineTo(0.42, 0.59)
                arche.arcTo(QRectF(0.42, 0.43, 0.16, 0.30), 180, -180)
                arche.lineTo(0.58, 0.79)
                arche.closeSubpath()
                painter.drawPath(arche)
            elif motif == "volcan":
                painter.setPen(pen)
                painter.drawLine(QPointF(0.30, 0.73), QPointF(0.48, 0.46))
                painter.drawLine(QPointF(0.48, 0.46), QPointF(0.56, 0.56))
                painter.drawLine(QPointF(0.56, 0.56), QPointF(0.69, 0.73))
                painter.setPen(QPen(QColor("#D28B68"), 0.025))
                painter.drawLine(QPointF(0.47, 0.42), QPointF(0.44, 0.34))
                painter.drawLine(QPointF(0.52, 0.42), QPointF(0.57, 0.34))
            else:  # palmier
                painter.setPen(pen)
                painter.drawLine(QPointF(0.52, 0.75), QPointF(0.55, 0.43))
                for fin in (
                    (0.55, 0.45, 0.38, 0.32),
                    (0.55, 0.45, 0.74, 0.30),
                    (0.55, 0.45, 0.55, 0.25),
                    (0.55, 0.45, 0.32, 0.48),
                    (0.55, 0.45, 0.78, 0.48),
                ):
                    painter.drawLine(QPointF(fin[0], fin[1]), QPointF(fin[2], fin[3]))
        finally:
            painter.restore()

    return dessiner


# 4 -- Fenêtre de test ----------------------------------------------------------


class FenetreTest(QMainWindow):
    def __init__(self, classe_carte):
        super().__init__()
        self.setWindowTitle("MesVoyages — Test des cartes de classement")
        self.resize(760, 730)
        self.setMinimumSize(570, 520)

        central = QWidget()
        central.setObjectName("fond")
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(22, 18, 22, 20)
        layout.setSpacing(10)

        titre = QLabel("Cartes de classement")
        titre.setObjectName("titre")
        layout.addWidget(titre)

        aide = QLabel("Survol : retournement · Clic : verrouillage / déverrouillage")
        aide.setObjectName("aide")
        layout.addWidget(aide)

        actions = QHBoxLayout()
        bouton_tout_voir = QPushButton("Afficher les illustrations")
        bouton_tout_voir.clicked.connect(self.afficher_illustrations)
        actions.addWidget(bouton_tout_voir)
        bouton_reset = QPushButton("Réinitialiser")
        bouton_reset.clicked.connect(self.reinitialiser)
        actions.addWidget(bouton_reset)
        actions.addStretch(1)
        layout.addLayout(actions)

        self.zone = QScrollArea()
        self.zone.setWidgetResizable(True)
        self.zone.setFrameShape(QScrollArea.Shape.NoFrame)
        self.zone.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        layout.addWidget(self.zone, 1)

        contenu = QWidget()
        self.grille = QGridLayout(contenu)
        self.grille.setContentsMargins(8, 8, 8, 14)
        self.grille.setHorizontalSpacing(20)
        self.grille.setVerticalSpacing(22)
        self.grille.setAlignment(
            Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop
        )
        self.zone.setWidget(contenu)

        exemples = [
            ("01", "France", "68 %", "tour", "#DCE5E0"),
            ("02", "Suriname", "42 %", "maison", "#DCE8DF"),
            ("03", "Japon", "31 %", "pagode", "#E8DCD2"),
            ("04", "Maroc", "25 %", "arche", "#E9DFC9"),
            ("05", "Islande", "19 %", "volcan", "#DCE5E9"),
            ("06", "Nouvelle-Zélande", "14 %", "palmier", "#E2E5D7"),
        ]

        self.cartes = []
        for rang, pays, pct, motif, couleur in exemples:
            carte = classe_carte(
                classement=rang,
                nom_pays=pays,
                pct_label=pct,
                style=THEME_TEST,
                fonction_icone=creer_illustration(motif, couleur),
                autoriser_rotation=True,
                duree_affichage_icone=None,
            )
            carte.setFixedSize(LARGEUR_CARTE, HAUTEUR_CARTE)
            carte.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
            self.cartes.append(carte)

        self._organiser_grille()
        self.setStyleSheet("""
            QWidget#fond { background: #E9E8E2; }
            QLabel#titre {
                color: #3D4543; font-family: 'Segoe UI';
                font-size: 22px; font-weight: 600;
            }
            QLabel#aide { color: #777A72; font-family: 'Segoe UI'; font-size: 10pt; }
            QPushButton {
                color: #4B514D; background: #F7F5EF;
                border: 1px solid #D4D0C5; border-radius: 8px;
                padding: 7px 11px; font-family: 'Segoe UI';
            }
            QPushButton:hover { background: #E3DED1; border-color: #BBAE95; }
            QScrollBar:vertical { width: 8px; background: transparent; }
            QScrollBar::handle:vertical { background: #C7C4BA; border-radius: 4px; }
        """)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._organiser_grille()

    def _organiser_grille(self):
        """Passe automatiquement de trois à deux ou une colonne si nécessaire."""

        if not hasattr(self, "cartes"):
            return
        while self.grille.count():
            self.grille.takeAt(0)

        largeur = max(1, self.zone.viewport().width() - 20)
        pas = LARGEUR_CARTE + self.grille.horizontalSpacing()
        colonnes = max(1, min(NOMBRE_COLONNES_MAX, largeur // pas))
        for i, carte in enumerate(self.cartes):
            self.grille.addWidget(
                carte,
                i // colonnes,
                i % colonnes,
                alignment=Qt.AlignmentFlag.AlignCenter,
            )

    def afficher_illustrations(self):
        for carte in self.cartes:
            carte._minuteur_retour.stop()
            carte._retour_verrouille = True
            carte._animer_rotation(180)

    def reinitialiser(self):
        for carte in self.cartes:
            carte._minuteur_retour.stop()
            carte._retour_verrouille = False
            carte._animer_rotation(0)


# 5 -- Lancement ----------------------------------------------------------------


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    try:
        classe_carte = charger_classe_carte()
        fenetre = FenetreTest(classe_carte)
    except Exception as erreur:
        QMessageBox.critical(None, "Test impossible", str(erreur))
        return 1
    fenetre.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
