# PuckPedia Player Rundown — John Klingberg

Live demo of a PuckPedia-style player-page "Player Rundown" audio player.
Narration: Google Gemini-TTS (voice Charon), four sections — Contract, Profile,
Season Stats, Outlook (~2:00). Content sourced from the PuckPedia player page.

Regenerate audio: `python3 generate_audio.py` (needs a Gemini API key via argv,
`GOOGLE_TTS_KEY`, or a `.google-tts-key` file — never committed).

Serve locally: `python3 -m http.server` (the player fetches WAVs, so no `file://`).
