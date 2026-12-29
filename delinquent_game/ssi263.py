"""The SSI 263 in the game itself (the user, 2026-12-29: permission to ship it): the Braille Lite 2000,
English, from tgeczy's ssi263-speech (github.com/tgeczy/ssi263-speech), version 0.9.6 of its add-on.

vendor/ssi263_blazie is the add-on's own engine, unchanged: the Braille Lite's firmware and RAM
snapshot, its host in C (bin/x64/ssi263speech.dll: the Z180, the board) and the chip model
(ssi263/, its DSP in ssi263/_bin/x64/ssi263.dll). Their code is MIT, MAME's cores BSD 3; the notices
are in vendor/ssi263_blazie/licenses. Nothing of NVDA: the game's own Python calls it, so it talks in
the frozen release too. The boot and the reading loop follow the add-on's driver
(synthDrivers/_ssi263_unified/blazie.py, _boot and _unitBlocks).
"""

import array  # noqa: F401  what the vendored engine imports, so the frozen game has it
import ctypes  # noqa: F401
import math  # noqa: F401
import os
import re
import struct  # noqa: F401
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "vendor", "ssi263_blazie")
DLL = os.path.join(HERE, "bin", "x64", "ssi263speech.dll")
FIRMWARE = os.path.join(HERE, "BL2ENG.BNS")
STATE = os.path.join(HERE, "bl2_2003_warm.state")
CHIP_DLL = os.path.join(HERE, "ssi263", "_bin", "x64", "ssi263.dll")

RATE = 22050  # the add-on's default (its ssi263_rates.DEFAULT)
BLOCK_S = 0.03
TAIL_MAX_S = 0.3
UNIT_VOLUME = 6  # the unit's factory volume
MAKEUP = 2.0  # +6 dB, as the driver
BOARD_LOWPASS_HZ = 5000.0
CLOSURE_NOISE_LEAD_MS = 10.0
LEAD_THRESHOLD = 0.003
LEAD_PREROLL = 64
LONGEST = 30.0  # seconds of speech for one line at most: never a runaway unit
ODD = re.compile(r"[^\x20-\x7e]")  # the English unit reads plain ASCII; the rest is a space


def here():
    """Whether the game has it: 64-bit Windows, and the files."""
    return os.name == "nt" and sys.maxsize > 2 ** 32 and all(os.path.isfile(p) for p in (DLL, FIRMWARE, STATE, CHIP_DLL))


def trim_lead(y):
    """The unit reads the whole line before it speaks: that silence is only delay."""
    for k, v in enumerate(y):
        if v > LEAD_THRESHOLD or v < -LEAD_THRESHOLD:
            return y[max(0, k - LEAD_PREROLL):], True
    return y[:0], False


class BrailleLite:
    """One unit, booted once, on a thread of its own: it isn't shared between threads."""

    def __init__(self):
        self.thread = ThreadPoolExecutor(1, thread_name_prefix="ssi263")
        self.unit = None
        self.broken = False
        self.lock = threading.Lock()

    def _boot(self):
        vendor = os.path.dirname(HERE)
        if vendor not in sys.path:
            sys.path.insert(0, vendor)
        from ssi263_blazie.native_blazie import NativeBlazie
        from ssi263_blazie.ssi263.native import SSI263C

        chip = SSI263C(params={"closure_noise_lead_ms": CLOSURE_NOISE_LEAD_MS}, out_rate=RATE)
        unit = NativeBlazie(DLL, FIRMWARE, STATE, chip=chip, out_rate=RATE, menu=("punct_none", "numbers_toggle"),
                            key_start=3000000, key_gap=1500000, board_lowpass_hz=BOARD_LOWPASS_HZ, status=())
        unit.send(b"\x18")
        unit.send(b"\r\x06")
        unit.run(0.3)
        unit.send(b"\x05%dV" % UNIT_VOLUME)
        unit.run(0.05)
        unit.whine = None
        return unit

    def _say(self, text):
        if self.unit is None:
            self.unit = self._boot()
        unit = self.unit
        line = ODD.sub(" ", text).strip()
        if not line:
            return b"", RATE
        unit.say([line])
        out, lead, tail, made = [], True, 0.0, 0.0
        while made < LONGEST:
            y = unit.run(BLOCK_S)
            made += BLOCK_S
            if lead:
                y, found = trim_lead(y)
                lead = not found
            if len(y):
                out.append(unit.chip.dsp.pcm16(y, MAKEUP))
            if not unit.busy():
                if tail < TAIL_MAX_S and any(abs(v) > LEAD_THRESHOLD for v in y):
                    tail += BLOCK_S  # its last sound still dying away
                    continue
                break
        return b"".join(out), RATE

    def say(self, text, wait=40.0):
        """(16-bit mono samples, rate), or None if it can't."""
        if self.broken or not here():
            return None
        try:
            return self.thread.submit(self._say, text).result(wait)
        except Exception:
            self.broken = True  # it's Klattara from then on
            return None


UNIT = BrailleLite()
