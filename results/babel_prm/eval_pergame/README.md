Per-game success (mean over attempts) of every unsealed end-of-run evaluation (valid_seen = `seen_*`,
train-probe = `probe_*`), exported so collaborators without read access to the work dir can run game-paired
comparisons (`analysis.endpoint.paired_diff`). Sealed valid_unseen files are not exported.

Regenerate with `PYTHONPATH=src python -m analysis.export_pergame` (see `src/analysis/export_pergame.py`).
Each file is `{"source": <jsonl name>, "n_games": int, "per_game_success": {game: mean over attempts}}`.
