"""TamaClaude pet state: hunger, happiness, energy with decay + persistence."""
from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, asdict
from pathlib import Path

STATE_FILE = Path.home() / ".tamaclaude" / "state.json"
try:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not os.access(STATE_FILE.parent, os.W_OK):
        import warnings
        warnings.warn(f"TamaClaude: {STATE_FILE.parent} not writable; state will not persist")
except OSError as e:
    import warnings
    warnings.warn(f"TamaClaude: cannot create state dir: {e}")

# decay rates per second (percentage points)
HUNGER_PER_SEC = 0.05      # full hungry in ~33 min
HAPPINESS_PER_SEC = 0.03
ENERGY_PER_SEC = 0.04


@dataclass
class PetState:
    hunger: float = 80.0      # higher = hungrier
    happiness: float = 95.0   # higher = happier
    energy: float = 35.0      # higher = more energy
    last_tick: float = 0.0
    sleeping: bool = False

    _MAX_DT = 3600.0  # cap delta at 1h to avoid huge jumps after long sleep

    def tick(self) -> None:
        now = time.time()
        if self.last_tick == 0:
            self.last_tick = now
            return
        dt = min(now - self.last_tick, self._MAX_DT)
        self.last_tick = now

        self.hunger = min(100.0, self.hunger + HUNGER_PER_SEC * dt)
        self.happiness = max(0.0, self.happiness - HAPPINESS_PER_SEC * dt)
        if self.sleeping:
            self.energy = min(100.0, self.energy + ENERGY_PER_SEC * 2 * dt)
        else:
            self.energy = max(0.0, self.energy - ENERGY_PER_SEC * dt)

    def feed(self) -> None:
        self.hunger = max(0.0, self.hunger - 35.0)
        self.happiness = min(100.0, self.happiness + 5.0)

    def play(self) -> None:
        self.happiness = min(100.0, self.happiness + 20.0)
        self.energy = max(0.0, self.energy - 10.0)
        self.hunger = min(100.0, self.hunger + 5.0)
        self.sleeping = False

    def wake(self) -> None:
        self.sleeping = False

    def sleep(self) -> None:
        self.sleeping = True

    def save(self) -> None:
        STATE_FILE.write_text(json.dumps(asdict(self)))

    @classmethod
    def load(cls) -> "PetState":
        if STATE_FILE.exists():
            try:
                return cls(**json.loads(STATE_FILE.read_text()))
            except Exception as e:
                import warnings
                warnings.warn(f"TamaClaude: state load failed ({type(e).__name__}), resetting")
        return cls()
