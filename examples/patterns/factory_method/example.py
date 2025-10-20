from abc import ABC, abstractmethod


class Instrument(ABC):
    @abstractmethod
    def play_chord(self):
        pass


class Guitar(Instrument):
    def play_chord(self):
        print("Pluck")


class Piano(Instrument):
    def play_chord(self):
        print("Ding")


class PlayMusicService(ABC):
    def play(self) -> None:
        instrument = self.create_instrument()
        instrument.play_chord()

    @abstractmethod
    def create_instrument(self) -> Instrument: ...  # <-- «точка расширения»


class GuitarPlayService(PlayMusicService):
    def create_instrument(self):
        return Guitar()


class PianoPlayService(PlayMusicService):
    def create_instrument(self):
        return Piano()


guitar_service = GuitarPlayService()
piano_service = PianoPlayService()

guitar_service.play()
piano_service.play()
