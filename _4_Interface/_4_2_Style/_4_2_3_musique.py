################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_2_Style                                                      #
# 4.2.3 – Script permettant de mettre de la musique                            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os
import threading
import time

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import pygame


class MusicPlayer:
    """Joue un fichier audio pendant une durée limitée, avec un fondu final."""

    FADE_INTERVAL_MS = 50
    JOIN_TIMEOUT_S = 0.1

    def __init__(
        self,
        path: str,
        volume: float = 0.5,
        start_ms: int = 0,
        max_duration_ms: int = 10000,
        fade_out_ms: int = 2000,
    ):
        """Initialise le mixeur et les paramètres de lecture.

        Le volume est borné entre 0 et 1 et le point de départ ne peut pas être
        négatif. Une durée maximale nulle désactive la limite automatique.
        """

        pygame.mixer.init()
        self.path = path
        self.volume = max(0.0, min(volume, 1.0))
        self.start_ms = max(0, start_ms)
        self.max_duration_ms = max_duration_ms
        self.fade_out_ms = fade_out_ms
        self.fade_interval_ms = self.FADE_INTERVAL_MS
        self.is_playing = False
        self._stop_requested = False
        self.thread = None

    def play(self) -> None:
        """Démarre la lecture si elle n'est pas déjà active."""

        if self.is_playing:
            return
        self.is_playing = True
        self._stop_requested = False
        pygame.mixer.music.load(self.path)
        pygame.mixer.music.set_volume(self.volume)
        pygame.mixer.music.play(start=self.start_ms / 1000.0)
        self.thread = threading.Thread(target=self._manage_playback)
        self.thread.start()

    def _manage_playback(self) -> None:
        """Déclenche le fondu une fois la durée maximale écoulée."""

        if self.max_duration_ms > 0:
            time.sleep(self.max_duration_ms / 1000.0)
            if self.is_playing and not self._stop_requested:
                self.start_fade_out()

    def start_fade_out(self) -> None:
        """Réduit progressivement le volume, puis arrête la lecture."""

        if not self.is_playing or self._stop_requested:
            return

        current_volume = pygame.mixer.music.get_volume()
        steps = max(1, self.fade_out_ms // self.fade_interval_ms)
        delai_intervalle = self.fade_interval_ms / 1000.0

        for i in range(steps):
            if self._stop_requested:
                break
            time.sleep(delai_intervalle)
            ratio = 1 - (i / steps)
            new_volume = current_volume * ratio
            pygame.mixer.music.set_volume(new_volume)

        self.stop()

    def stop(self) -> None:
        """Arrête la lecture et attend brièvement le thread si nécessaire."""

        self._stop_requested = True
        pygame.mixer.music.stop()
        self.is_playing = False

        thread = self.thread
        if thread and thread.is_alive() and thread is not threading.current_thread():
            # Le fondu est parfois exécuté dans ce thread : on ne peut pas le
            # joindre à lui-même.
            thread.join(timeout=self.JOIN_TIMEOUT_S)

    def __del__(self):
        self.stop()
        pygame.mixer.quit()
