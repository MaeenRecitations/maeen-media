# maeen-media
Images and videos for the Ma'een auto-poster (MaeenRecitations/maeen-publisher), served by GitHub Pages at
https://maeenrecitations.github.io/maeen-media/media/

- `media/` = only files the schedule still needs. Every Sunday the history starts again (weekly reset),
  so this repo stays small. Finals are archived in the PC Content Bank, not here.
- `.github/workflows/media.yml` does the weekly reset. Loads push media here directly (publisher tools/load_all.py).
- `.nojekyll` makes Pages serve files as they are.
