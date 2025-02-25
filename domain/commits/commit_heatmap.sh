#/bin/sh
(cd ~/projects/chess/misha && git log --name-only --pretty=format:"commit %H") >log.txt
uv run commit_heatmap.py
