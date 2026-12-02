"""Helper: show where a regex matches in a downloaded book (as % of the text). Usage: find_marker.py PG REGEX"""
import re, sys
sys.path.insert(0, ".")
from echoes.data_prep import raw_path, strip_gutenberg
pg, pat = int(sys.argv[1]), sys.argv[2]
t = strip_gutenberg(raw_path(pg).read_text(encoding="utf-8", errors="replace"))
for m in list(re.finditer(pat, t, re.M))[:8]:
    ctx = t[m.start():m.start()+90].replace("\n", " | ")
    print(f"  pg{pg} {100*m.start()/len(t):5.1f}%  {ctx}")
