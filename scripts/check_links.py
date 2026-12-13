#!/usr/bin/env python3
"""Fail loudly when any image the profile depends on stops returning 200.

The profile renders through GitHub's camo proxy, so a dead upstream URL shows up
as a broken image with no error anywhere. This check is the guard for that.
Run locally: python scripts/check_links.py
"""

import sys
import urllib.error
import urllib.request

RAW = "https://raw.githubusercontent.com/Ygfas/Ygfas/main/assets"
SNAKE = "https://raw.githubusercontent.com/Ygfas/Ygfas/output"

ASSETS = [
    "hero-banner.svg", "hero-mobile.svg", "typing-hud.svg", "footer-banner.svg",
    "id-card.svg", "music-player.svg", "anime-character.svg", "quote-bubble.svg",
    "github-stats.svg", "top-langs.svg", "activity-graph.svg", "system-log.svg",
    "achievements.svg", "section-about.svg", "section-stack.svg", "section-projects.svg",
    "section-stats.svg", "section-activity.svg", "section-snake.svg", "section-connect.svg",
]

THIRD_PARTY = [
    "https://skillicons.dev/icons?i=react,nextjs,tailwind,ts,js,html,css,sass",
    "https://img.shields.io/badge/EMAIL-000000?style=for-the-badge&logo=gmail",
    "https://komarev.com/ghpvc/?username=Ygfas",
]


def check(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Ygfas-LinkCheck", "Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = resp.read(256)
            if resp.status == 200 and len(body) > 32:
                return True, resp.status
            return False, f"{resp.status} but body too small"
    except urllib.error.HTTPError as e:
        return False, e.code
    except Exception as e:
        return False, str(e)


def main():
    urls = [f"{RAW}/{a}" for a in ASSETS]
    urls += [f"{SNAKE}/github-contribution-grid-snake.svg",
             f"{SNAKE}/github-contribution-grid-snake-dark.svg"]
    urls += THIRD_PARTY

    broken = []
    for u in urls:
        ok, status = check(u)
        print(("OK  " if ok else "FAIL"), status, u)
        if not ok:
            broken.append((u, status))

    print(f"\n{len(urls) - len(broken)}/{len(urls)} reachable")
    if broken:
        print("Broken dependencies:")
        for u, s in broken:
            print(" -", u, s)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
