Episode 1 of the animated series (Appu and the dog Kuttan).

- `scene.py`: toon shader and modelling primitives. `film.py`: characters, sets, camera, renderer (`film.py <start> <end>`).
- `text.py`, `script.py`: dialogue. `align.py`: voice takes (folder in `$VOICES`) to `align.json` timings for lip sync.
- `timeline.py`: the shot list. `post.py`: audio mix, captions, titles, encode.

Not stored here: the voice recordings, and `sfx/*.mp3` (CC0 sounds from BigSoundBank).
Needs Python with bpy, pillow (raqm), numpy, torch, torchaudio, transformers; ffmpeg; the Manjari font.
