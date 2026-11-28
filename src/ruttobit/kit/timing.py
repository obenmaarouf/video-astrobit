"""Scena Manim con un orologio, per far coincidere le animazioni con il parlato."""
from manim import Scene


class TimedScene(Scene):
    """`at(t)` aspetta fino al secondo `t` della scena; `run(...)` esegue animazioni contando il tempo.

    Si scrive la scena con i secondi del parlato (relativi all'inizio dell'animazione): se un passo
    finisce prima del successivo, la scena aspetta; se è in ritardo, prosegue senza attese.
    """

    def setup(self):
        super().setup()
        self.t = 0.0

    def at(self, t: float) -> None:
        if t > self.t + 1e-3:
            self.wait(t - self.t)
            self.t = t

    def run(self, *animations, run_time: float = 1.0, **kwargs) -> None:
        self.play(*animations, run_time=run_time, **kwargs)
        self.t += run_time
