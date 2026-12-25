"""Text as outlines, so the artwork looks the same on every device (an SVG shown as an image cannot load web fonts).

glyphs.json holds the letter shapes of Saira (name, headings) and IBM Plex Mono (figures, typed lines),
both under the SIL Open Font License.
"""
import json, os, re

_G = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "glyphs.json"), encoding="utf-8"))
_CMD = re.compile(r"([MLQCZ])([^MLQCZ]*)")


def num(v, n=1):
    return (f"{v:.{n}f}".rstrip("0").rstrip(".") if n else str(round(v))) or "0"


class Face:
    def __init__(self, name):
        self.g, self.k = _G[name]["g"], _G[name]["k"]

    def _advances(self, text, size, track):
        x = 0
        for i, ch in enumerate(text):
            yield ch, x
            x += (self.g[ch][0] + self.k.get(text[i:i + 2], 0)) * size / 1000 + track
        yield None, x

    def width(self, text, size, track=0):
        return [x for _, x in self._advances(text, size, track)][-1]

    def path(self, text, x, y, size, track=0, anchor="start", nd=1):
        if anchor != "start":
            w = self.width(text, size, track) - track
            x -= w if anchor == "end" else w / 2
        s, out = size / 1000, []
        for ch, dx in self._advances(text, size, track):
            if ch is None:
                break
            for op, args in _CMD.findall(self.g[ch][1]):
                p = [float(a) for a in args.split()]
                out.append(op + " ".join(num((x + dx if i % 2 == 0 else y) + v * s, nd) for i, v in enumerate(p)))
        return "".join(out)


NAME, SUB, MONO, MONOB = Face("name"), Face("sub"), Face("mono"), Face("monob")
