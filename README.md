# maeen-media
Images and videos for the Ma'een auto-poster (MaeenRecitations/maeen-publisher), served by GitHub Pages at
https://maeenrecitations.github.io/maeen-media/media/

- `media/` = only files the schedule still needs. Every Sunday the history starts again (weekly reset),
  so this repo stays small. Finals are archived in the PC Content Bank, not here.
- `.github/workflows/media.yml` copies new files from maeen-publisher/media (bridge while load scripts move here)
  and does the weekly reset.
- `.nojekyll` makes Pages serve files as they are.
