#!/usr/bin/env python3
"""Generate the 4-section John Klingberg player rundown with Google Gemini-TTS.

Key resolution: argv[1] -> GOOGLE_TTS_KEY env -> .google-tts-key file.
Writes audio/01-contract.wav ... audio/04-outlook.wav (24 kHz PCM WAV).
"""
import base64
import json
import os
import struct
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = "Charon"

SECTIONS = [
    ("01-contract", """
This is your John Klingberg rundown. The Swedish defenseman is currently an
unrestricted free agent — his last deal, one year at four million dollars with the
San Jose Sharks, expired at the end of the twenty twenty-five, twenty-six season.
That contract, signed July first, twenty twenty-five by general manager Mike Grier,
carried a modified no-trade clause and took up four point one nine percent of the cap.
It capped a nomadic stretch: seven million in Anaheim, four point one five with
Toronto, a mid-season one point seven six in Edmonton, then the four million dollar
bet in San Jose. Estimated career earnings so far: over forty-eight million dollars.
"""),
    ("02-profile", """
Klingberg wears number three: a right-shot, right-side defenseman, six foot one and
one hundred eighty-five pounds. Born August fourteenth, nineteen ninety-two in
Gothenburg, Sweden, he turns thirty-four this summer. He's a true late-round steal —
Dallas grabbed him in the fifth round, pick one thirty-one, back in twenty ten. He
first hit unrestricted free agency in twenty twenty, he's represented by agent Craig
Oster, and he shoots with a CCM JetSpeed FT6 Pro.
"""),
    ("03-season-stats", """
In twenty twenty-five, twenty-six with San Jose: fifty-six games, ten goals,
seventeen assists — twenty-seven points, nearly half a point per game — with
twenty-four penalty minutes. He logged sixteen minutes fifty a night at five-on-five,
plus almost three minutes on the power play. The underlying numbers were quietly
encouraging: a plus two point eight relative expected-goals share, plus three point
six relative Corsi, and a plus five penalty differential. He did miss time in January
with a lower-body injury. The career line now reads seven hundred games, ninety-two
goals, four hundred forty-three points.
"""),
    ("04-outlook", """
So, what's next? Klingberg hits the open market coming off a genuine bounce-back
season in San Jose — double-digit goals, positive relative possession numbers, and
durability restored after the hip problems that derailed his Edmonton stint. At
thirty-four, he profiles as an affordable right-shot puck-mover who can still
quarterback a second power-play unit, and his four million dollar previous cap hit
sets the bargaining baseline. That's John Klingberg in two minutes — full numbers
at PuckPedia dot com.
"""),
]

STYLE = ("Read this as a polished, energetic sports-radio host delivering an NHL "
         "player scouting rundown. Brisk broadcast pace, slight emphasis on dollar "
         "figures and stats: ")

def wav_from_pcm(pcm, rate=24000, channels=1, width=2):
    header = struct.pack("<4sI4s4sIHHIIHH4sI", b"RIFF", 36 + len(pcm), b"WAVE",
                         b"fmt ", 16, 1, channels, rate, rate * channels * width,
                         channels * width, width * 8, b"data", len(pcm))
    return header + pcm

def tts(key, text, out):
    url = ("https://generativelanguage.googleapis.com/v1beta/models/"
           "gemini-2.5-flash-preview-tts:generateContent")
    payload = {
        "contents": [{"parts": [{"text": STYLE + " ".join(text.split())}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}},
        },
    }
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json",
                                          "x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.loads(resp.read())
    pcm = base64.b64decode(data["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
    with open(out, "wb") as f:
        f.write(wav_from_pcm(pcm))
    print(f"wrote {out} ({os.path.getsize(out)} bytes)")

def main():
    key = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get("GOOGLE_TTS_KEY", "")).strip()
    if not key:
        kf = os.path.join(HERE, ".google-tts-key")
        if os.path.exists(kf):
            key = open(kf).read().strip()
    if not key:
        sys.exit("No Google TTS key (argv, GOOGLE_TTS_KEY, or .google-tts-key)")
    outdir = os.path.join(HERE, "audio")
    os.makedirs(outdir, exist_ok=True)
    for name, text in SECTIONS:
        tts(key, text, os.path.join(outdir, f"{name}.wav"))

if __name__ == "__main__":
    main()
