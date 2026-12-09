# nh13120 (GitHub profile README)

README.md is the profile page. assets/ holds the four header cards, built by build_card.py.

- Setup: `python3.13 -m venv .venv && .venv/bin/pip install -r requirements.txt`, then put Geist v1.9.2 static TTFs (Geist-Regular/Medium/SemiBold, GeistMono-Regular, from github.com/vercel/geist-font releases) in `fonts/` (gitignored).
- Build: `.venv/bin/python build_card.py` (prints line widths to check nothing overlaps).
- Check: no `<text>`, links or `@media` in the SVGs: `grep -c '<text\|href\|@media' assets/*.svg` should print 0s.
- README body (below the card) stays under 200 words; every number must trace to a repo README.
