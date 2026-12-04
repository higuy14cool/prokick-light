#!/usr/bin/env python3
"""Build ProKickLight-Offline.html: one self-contained file with the 3D engine and
crowd audio embedded, so the game runs with no network access (opened from disk
or from a device's file browser instead of a web server)."""
import base64
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER = os.path.join(ROOT, "index.html")
OUT = os.path.join(ROOT, "ProKickLight-Offline.html")
THREE = os.path.join(ROOT, "assets", "three.min.js")
CHEER = os.path.join(ROOT, "assets", "audio", "crowd-cheer.mp3")
AMBIENCE = os.path.join(ROOT, "assets", "audio", "crowd-ambience.mp3")
ROAR = os.path.join(ROOT, "assets", "audio", "stadium-roar.mp3")

THREE_TAG = '<script src="assets/three.min.js"></script>'
CHEER_URL = ("https://raw.githubusercontent.com/opstiger/aiba-percent-battle/main/"
             "assets/aiba-audio/crowd-cheer-stadium.mp3")
REPLAY_URL = "assets/audio/crowd-cheer.mp3"
LOCAL_AUDIO = (
    ("assets/audio/crowd-cheer.mp3", "window.PK_CHEER_SRC"),
    ("assets/audio/crowd-ambience.mp3", "window.PK_AMBIENCE_SRC"),
    ("assets/audio/stadium-roar.mp3", "window.PK_ROAR_SRC"),
)


def main():
    html = io.open(MASTER, encoding="utf-8").read()
    three = io.open(THREE, encoding="utf-8").read()
    cheer = base64.b64encode(open(CHEER, "rb").read()).decode("ascii")

    assert html.count(THREE_TAG) == 1, "three.js script tag not found"
    html = html.replace(THREE_TAG, "<script>\n" + three + "\n</script>")

    ambience = base64.b64encode(open(AMBIENCE, "rb").read()).decode("ascii")
    roar = base64.b64encode(open(ROAR, "rb").read()).decode("ascii")

    embed = (
        "<script>window.PK_CHEER_SRC='data:audio/mpeg;base64,%s';"
        "window.PK_AMBIENCE_SRC='data:audio/mpeg;base64,%s';"
        "window.PK_ROAR_SRC='data:audio/mpeg;base64,%s';</script>\n"
        % (cheer, ambience, roar)
    )
    html = html.replace("</head>", embed + "</head>", 1)

    assert html.count("'" + CHEER_URL + "'") == 1, "cheer url not found"
    html = html.replace("'" + CHEER_URL + "'", "window.PK_CHEER_SRC")
    for path, var in LOCAL_AUDIO:
        count = html.count("'" + path + "'")
        assert count >= 1, path + " not found"
        html = html.replace("'" + path + "'", var)

    left = [u for u in ("https://", "http://") if u in html]
    io.open(OUT, "w", encoding="utf-8").write(html)
    print("build-offline: wrote %s (%d bytes)" % (os.path.basename(OUT), len(html.encode("utf-8"))))
    print("build-offline: remaining absolute urls ->", [u for u in left] or "none referenced at load time")


if __name__ == "__main__":
    main()
