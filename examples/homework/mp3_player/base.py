class PlayerMode:
    def __init__(self, mode: "Player"):
        self.mode = mode

    def previous(self):
        pass

    def play(self):
        pass

    def next(self):
        pass

    def pause(self):
        pass

    def stop(self):
        pass


class PlayerPrevious(PlayerMode):
    def previous(self):
        print("Previous track")
        self.mode.set_mode(PlayerPrevious(self.mode))

    def play(self):
        print("Playing")
        self.mode.set_mode(PlayerPlay(self.mode))

    def next(self):
        print("Next track")
        self.mode.set_mode(PlayerNext(self.mode))

    def pause(self):
        print("Paused")
        self.mode.set_mode(PlayerPause(self.mode))

    def stop(self):
        print("Stopped")
        self.mode.set_mode(PlayerStop(self.mode))

class PlayerPlay(PlayerMode):
    def previous(self):
        print("Previous track")
        self.mode.set_mode(PlayerPrevious(self.mode))
        self.play()

    def play(self):
        print("Playing")
        self.mode.set_mode(PlayerPlay(self.mode))

    def next(self):
        print("Next track")
        self.mode.set_mode(PlayerNext(self.mode))
        self.play()

    def pause(self):
        print("Paused")
        self.mode.set_mode(PlayerPause(self.mode))

    def stop(self):
        print("Stopped")
        self.mode.set_mode(PlayerStop(self.mode))


class PlayerNext(PlayerMode):
    def previous(self):
        print("Previous track")
        self.mode.set_mode(PlayerPrevious(self.mode))

    def play(self):
        print("Playing")
        self.mode.set_mode(PlayerPlay(self.mode))

    def next(self):
        print("Next track")
        self.mode.set_mode(PlayerNext(self.mode))

    def pause(self):
        print("Paused")
        self.mode.set_mode(PlayerPause(self.mode))

    def stop(self):
        print("Stopped")
        self.mode.set_mode(PlayerStop(self.mode))


class PlayerPause(PlayerMode):
    def previous(self):
        print("Previous track")
        self.mode.set_mode(PlayerPrevious(self.mode))

    def play(self):
        print("Playing")
        self.mode.set_mode(PlayerPlay(self.mode))

    def next(self):
        print("Next track")
        self.mode.set_mode(PlayerNext(self.mode))

    def pause(self):
        self.play()

    def stop(self):
        print("Stopped")
        self.mode.set_mode(PlayerStop(self.mode))


class PlayerStop(PlayerMode):
    def previous(self):
        print("Previous track")
        self.mode.set_mode(PlayerPrevious(self.mode))

    def play(self):
        print("Playing")
        self.mode.set_mode(PlayerPlay(self.mode))

    def next(self):
        print("Next track")
        self.mode.set_mode(PlayerNext(self.mode))

    def pause(self):
        pass

    def stop(self):
        pass


class Player:
    def __init__(self):
        self._mode = PlayerStop(self)

    def get_mode(self) -> PlayerMode:
        return self._mode

    def set_mode(self, mode: PlayerMode):
        self._mode = mode

    def previous(self):
        self._mode.previous()

    def play(self):
        self._mode.play()

    def next(self):
        self._mode.next()

    def pause(self):
        self._mode.pause()

    def stop(self):
        self._mode.stop()


def main():
    player = Player()
    player.stop()
    player.play()
    player.previous()
    player.pause()
    player.next()
    player.pause()
    player.pause()

if __name__ == "__main__":
    main()
