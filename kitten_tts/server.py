"""Wyoming TTS server for KittenTTS (small ONNX models, CPU).

Home Assistant connects to it through the Wyoming Protocol integration on port 10210.
Run with --selftest to synthesize one sentence and exit (used by CI).
"""
import asyncio
import json
import logging
import os
import re
import sys
import urllib.request
from functools import partial

import numpy as np
from kittenml import KittenTTS
from wyoming.audio import AudioChunk, AudioStart, AudioStop
from wyoming.event import Event
from wyoming.info import Attribution, Describe, Info, TtsProgram, TtsVoice
from wyoming.server import AsyncEventHandler, AsyncServer
from wyoming.tts import Synthesize

PORT = 10210
RATE = 24000
VOICES = ["Bella", "Jasper", "Luna", "Bruno", "Rosie", "Hugo", "Kiki", "Leo"]
VERSION = os.environ.get("KITTEN_APP_VERSION", "dev")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("kitten_tts")


def load_options() -> dict:
    try:
        with open("/data/options.json", encoding="utf-8") as f:
            return json.load(f)
    except OSError:
        return {}


OPTS = load_options()
MODEL = OPTS.get("model", "KittenML/kitten-tts-mini-0.8")
DEFAULT_VOICE = OPTS.get("voice", "Luna")
SPEED = float(OPTS.get("speed", 1.0))


def split_text(text: str) -> list[str]:
    parts = [p.strip() for p in re.split(r"(?<=[.!?;:])\s+", text.strip()) if p.strip()]
    return parts or [text.strip()]


def synthesize(tts: KittenTTS, text: str, voice: str) -> bytes:
    """Return 16-bit mono PCM at 24 kHz."""
    pieces = []
    gap = np.zeros(int(RATE * 0.12), dtype=np.float32)
    for part in split_text(text):
        audio = np.asarray(tts.generate(part, voice=voice, speed=SPEED), dtype=np.float32).flatten()
        pieces.extend([audio, gap])
    audio = np.concatenate(pieces) if pieces else gap
    return (np.clip(audio, -1.0, 1.0) * 32767).astype("<i2").tobytes()


class Handler(AsyncEventHandler):
    def __init__(self, info: Info, tts: KittenTTS, lock: asyncio.Lock, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.info = info
        self.tts = tts
        self.lock = lock

    async def handle_event(self, event: Event) -> bool:
        if Describe.is_type(event.type):
            await self.write_event(self.info.event())
            return True

        if Synthesize.is_type(event.type):
            syn = Synthesize.from_event(event)
            voice = DEFAULT_VOICE
            if syn.voice and syn.voice.name in VOICES:
                voice = syn.voice.name
            log.info("Synthesizing %d chars with %s", len(syn.text), voice)
            async with self.lock:
                pcm = await asyncio.get_running_loop().run_in_executor(
                    None, synthesize, self.tts, syn.text, voice
                )
            await self.write_event(AudioStart(rate=RATE, width=2, channels=1).event())
            step = 2048 * 2
            for i in range(0, len(pcm), step):
                await self.write_event(
                    AudioChunk(rate=RATE, width=2, channels=1, audio=pcm[i:i + step]).event()
                )
            await self.write_event(AudioStop().event())
            return True

        return True


def build_info() -> Info:
    attribution = Attribution(name="KittenML", url="https://github.com/KittenML/KittenTTS")
    return Info(
        tts=[
            TtsProgram(
                name="kitten-tts",
                description=f"KittenTTS ({MODEL.split('/')[-1]})",
                attribution=attribution,
                installed=True,
                version=VERSION,
                voices=[
                    TtsVoice(
                        name=v,
                        description=v,
                        attribution=attribution,
                        installed=True,
                        version=VERSION,
                        languages=["en"],
                    )
                    for v in VOICES
                ],
            )
        ]
    )


def announce_to_home_assistant() -> None:
    """Tell Home Assistant where this Wyoming service is, so it shows up as discovered."""
    token = os.environ.get("SUPERVISOR_TOKEN")
    if not token:
        return
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    try:
        req = urllib.request.Request("http://supervisor/addons/self/info", headers=headers)
        with urllib.request.urlopen(req, timeout=10) as resp:
            hostname = json.load(resp)["data"]["hostname"]
        body = json.dumps({"service": "wyoming", "config": {"uri": f"tcp://{hostname}:{PORT}"}}).encode()
        req = urllib.request.Request("http://supervisor/discovery", data=body, headers=headers, method="POST")
        urllib.request.urlopen(req, timeout=10).close()
        log.info("Announced to Home Assistant as tcp://%s:%d", hostname, PORT)
    except Exception as err:  # discovery is a convenience; never block startup
        log.warning("Could not announce to Home Assistant: %s", err)


async def main() -> None:
    log.info("Kitten TTS app %s, loading %s", VERSION, MODEL)
    tts = KittenTTS(MODEL, cache_dir="/data/models")
    server = AsyncServer.from_uri(f"tcp://0.0.0.0:{PORT}")
    log.info("Ready on port %d (default voice %s)", PORT, DEFAULT_VOICE)
    announce_to_home_assistant()
    await server.run(partial(Handler, build_info(), tts, asyncio.Lock()))


def selftest() -> None:
    tts = KittenTTS(MODEL, cache_dir="/tmp/models")
    pcm = synthesize(tts, "Self test. The garage door is open.", DEFAULT_VOICE)
    seconds = len(pcm) / 2 / RATE
    print(f"selftest ok: {seconds:.1f} s of audio")
    if seconds < 1.0:
        sys.exit("selftest failed: audio too short")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        asyncio.run(main())
