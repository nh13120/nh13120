# nh13120 (GitHub profile README)

README.md is the profile page. assets/ holds the animated header cards (build_card.py) and one animated diagram per featured project (build_projects.py).

- Setup: `python3.13 -m venv .venv && .venv/bin/pip install -r requirements.txt`, then put Geist v1.9.2 static TTFs (Geist-Regular/Medium/SemiBold, GeistMono-Regular, from github.com/vercel/geist-font releases) in `fonts/` (gitignored).
- Build: `.venv/bin/python build_card.py && .venv/bin/python build_projects.py` (build_projects prints a WARNING for any label outside the margin).
- Check: no `<text>` or links in the SVGs: `grep -c '<text\|href=\|https://' assets/*.svg` should print 0s. The only `@media` allowed is the prefers-reduced-motion rule.
- Motion: each element's resting style is the finished picture, so reduced motion shows a complete static image. Test frames by inlining one SVG per iframe and pausing `document.getAnimations()` at a time (class names repeat across SVGs).
- GitHub wraps `<picture>` images in links and fixes them with its own script; a plain-browser preview of GitHub's HTML must unwrap them. Never wrap `<picture>` in `<a>` yourself: GitHub breaks it.
- README: visible text stays readable in 15 seconds; detail goes in `<details>`. Every number must trace to a repo README.
