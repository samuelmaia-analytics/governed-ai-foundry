"""Gera o diagrama animado dos READMEs: dois idiomas, dois temas, computador e celular.

Na raiz do repositório:

    python docs/answer_flow.py

As verificações vêm de src/governance_rag.py, e os números da medição, de "python -m demo --evaluate".
Usa só a biblioteca padrão. O SVG não tem scripts nem rede, e fica parado com prefers-reduced-motion.
"""

from html import escape
from pathlib import Path

OUTPUT = Path(__file__).resolve().parent
FONT = "Segoe UI,-apple-system,Helvetica,Arial,sans-serif"
THEMES = {
    "dark": {
        "text": "#f4f7fd",
        "muted": "#a8b8d3",
        "flow": "#6ea8ff",
        "ok": "#3ddc97",
        "warn": "#ffc24d",
        "bad": "#ff7a70",
        "bg": ("#0b1730", "#0d1f3f", "#0a2a3c"),
        "hero": "#0d1b36",
        "pip": "#14284c",
        "seen": "#5f7aa8",
        "ink": "#08152c",
        "shade": ".55",
        "stop": "#3a1f2b",
    },
    "light": {
        "text": "#12213a",
        "muted": "#4a5d7a",
        "flow": "#2563c9",
        "ok": "#0b7a4b",
        "warn": "#8a5a00",
        "bad": "#bf2f26",
        "bg": ("#f4f8ff", "#eef4fe", "#eaf7f3"),
        "hero": "#ffffff",
        "pip": "#ffffff",
        "seen": "#7c90b0",
        "ink": "#ffffff",
        "shade": ".16",
        "stop": "#fdecea",
    },
}
# Ícones próprios, em grade de 24 x 24.
ICONS = {
    "files": "M8 3h7l4 4v11H8zM15 3v4h4M5 7v14h11",
    "check": "M4 12.5l5 5L20 6.5",
    "stop": "M6 6l12 12M18 6L6 18",
    "ask": "M4 5h16v11h-8l-5 4v-4H4zM10 9c0-2 4-2 4 0c0 1.500-2 1.500-2 3M12 13.800v.2",
    "quote": "M4 5h16v11h-8l-5 4v-4H4zM8 9h8M8 12h5",
    "pause": "M12 3a9 9 0 1 1 0 18a9 9 0 1 1 0-18M10 9v6M14 9v6",
    "lock": "M5 11h14v9H5zM8 11V8c0-5 8-5 8 0v3M12 14.500v2",
    "book": "M4 5c3-1 6-1 8 1c2-2 5-2 8-1v14c-3-1-6-1-8 1c-2-2-5-2-8-1zM12 6v14",
}

# Os textos em par são (português, inglês). Cada caso de "runs" lista os passos da animação.
DATA = {
    "title": (
        "Foundry: responde com fonte ou se abstém",
        "Foundry: answers with a source or abstains",
    ),
    "pill": (
        (
            "Demonstração offline, documentos fictícios",
            "Offline demo, made-up documents",
        ),
        "flow",
    ),
    "desc": (
        (
            "Um documento só entra na base se estiver aprovado, em pasta permitida, sem alteração e sem dado pessoal. Cada pergunta passa por quatro "
            "verificações. O assistente responde com a fonte, se abstém ou recusa. Às vezes cita um trecho que não responde, um limite conhecido. Em "
            "30 perguntas, o documento certo veio primeiro em 16 das 20 com resposta, e ele se absteve em 6 das 10 sem resposta."
        ),
        (
            "A document only enters the base if it is approved, in an allowed folder, unchanged and free of personal data. Every question goes through "
            "four checks. The assistant answers with the source, abstains or refuses. Sometimes it cites a passage that does not answer, a known "
            "limit. In 30 questions, the right document came first in 16 of the 20 with an answer, and it abstained in 6 of the 10 without one."
        ),
    ),
    "zones": {
        "in": (
            ("Só documento aprovado entra", "Only approved documents enter"),
            "flow",
            40,
            400,
            520,
            225,
        ),
        "out": (
            ("Três saídas possíveis", "Three possible outcomes"),
            "ok",
            930,
            100,
            310,
            525,
        ),
    },
    "nodes": {
        "ask": {
            "at": (120, 250),
            "icon": "ask",
            "name": ("Pergunta", "Question"),
            "role": ("Em texto livre", "In free text"),
            "kind": "tile",
        },
        "doc": {
            "at": (120, 505),
            "icon": "files",
            "name": ("Documentos", "Documents"),
            "role": ("Fictícios", "Made-up"),
            "kind": "tile",
        },
        "chk": {
            "at": (300, 505),
            "icon": "check",
            "name": ("Conferir", "Check"),
            "role": ("4 verificações", "4 checks"),
            "kind": "tile",
        },
        "base": {
            "at": (480, 505),
            "icon": "book",
            "name": "Base",
            "role": ("8 trechos", "8 passages"),
            "kind": "tile",
        },
        "gate": {
            "at": (720, 290),
            "icon": "quote",
            "name": (["Assistente", "só leitura"], ["Read-only", "assistant"]),
            "badge": ("Sem modelo de linguagem", "No language model"),
            "asks": [
                (("Tem dado pessoal?", "Any personal data?"), "bad"),
                (("Termos em comum?", "Shared terms?"), "flow"),
                (("Semelhança suficiente?", "Similar enough?"), "flow"),
                (("Trecho igual à fonte", "Passage matches source"), "ok"),
            ],
            "rest": ("Quatro verificações", "Four checks"),
            "note": None,
            "kind": "hero",
        },
        "yes": {
            "at": (1020, 205),
            "icon": "quote",
            "name": ("Responde", "Answers"),
            "role": ("Arquivo, linhas e hash", "File, lines and hash"),
            "kind": "tile",
        },
        "abs": {
            "at": (1150, 360),
            "icon": "pause",
            "name": ("Abstém-se", "Abstains"),
            "role": ("Sem evidência", "No evidence"),
            "kind": "tile",
        },
        "no": {
            "at": (1020, 505),
            "icon": "lock",
            "name": ("Recusa", "Refuses"),
            "role": ("Antes da busca", "Before searching"),
            "kind": "stop",
        },
    },
    "edges": {
        "d": ("doc", "chk", "flow"),
        "e": ("chk", "base", "flow"),
        "f": ("base", "gate", "flow", "M522 505C600 505 560 360 637 328"),
        "q": ("ask", "gate", "flow"),
        "ok": ("gate", "yes", "ok"),
        "abs": ("gate", "abs", "flow", "M808 300C920 310 980 360 1106 360"),
        "no": ("gate", "no", "bad"),
    },
    "footer": (
        ("Em 30 perguntas", "In 30 questions"),
        [
            (
                "bar:16,20,bad",
                (
                    "16 de 20 · documento certo em primeiro",
                    "16 of 20 · right document first",
                ),
            ),
            (
                "bar:6,10,warn",
                (
                    "6 de 10 · absteve-se quando devia",
                    "6 of 10 · abstained when it should",
                ),
            ),
        ],
    ),
    "mobile": [
        "zone:in",
        "doc",
        "chk",
        "base",
        "zone:",
        "ask",
        "gate",
        "zone:out",
        "yes",
        "abs",
        "no",
        "zone:",
    ],
    "runs": [
        (
            (
                "Há evidência: responde com a fonte.",
                "There is evidence: it answers with the source.",
            ),
            ["d", "e", "f", "q", "?0", "?1", "?2", "!3", "ok"],
        ),
        (
            (
                "Ninguém menciona o assunto: abstém-se.",
                "No document mentions it: it abstains.",
            ),
            ["q", "?0", "!1", "abs"],
        ),
        (
            (
                "A pergunta traz um CPF: recusa.",
                "The question has a personal ID: it refuses.",
            ),
            ["q", "!0", "no"],
        ),
        (
            (
                "Limite: às vezes cita um trecho que não responde.",
                "Limit: it may cite a passage that does not answer.",
            ),
            ["q", "?0", "?1", "?2", "!3", "ok:warn"],
        ),
    ],
}


def wrap(value, width, size):
    lines = [""]
    for word in value.split():
        joined = f"{lines[-1]} {word}".strip()
        if len(joined) * size * 0.53 > width and lines[-1]:
            lines.append(word)
        else:
            lines[-1] = joined
    return lines


class Drawing:
    def __init__(self, data, language, theme, mobile):
        self.d, self.lang, self.c, self.m = (
            data,
            0 if language == "pt" else 1,
            THEMES[theme],
            mobile,
        )
        (
            self.parts,
            self.css,
            self.windows,
            self.moves,
            self.spots,
            self.paths,
            self.asked,
        ) = [], [], [], [], {}, {}, []

    def t(self, value):
        return value[self.lang] if isinstance(value, tuple) else value

    def add(self, markup):
        self.parts.append(markup)

    def text(self, x, y, value, size, color="text", weight=400, anchor="middle"):
        self.add(
            f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{weight}" fill="{self.c.get(color, color)}" text-anchor="{anchor}" '
            f'font-family="{FONT}">{escape(self.t(value))}</text>'
        )

    def icon(self, x, y, size, name, color="#2563c9"):
        scale = size / 24
        self.add(
            f'<path transform="translate({x - size / 2:g} {y - size / 2:g}) scale({scale:g})" d="{ICONS[name]}" fill="none" stroke="{color}" '
            f'stroke-width="1.900" stroke-linecap="round" stroke-linejoin="round"/>'
        )

    def halo(self, key, color):
        """Brilho em volta de uma etapa; aparece quando o ponto chega."""
        x, y, radius = self.spots[key]
        self.halos.setdefault(
            (key, color),
            f'<circle class="hid" id="h-{key}-{color}" cx="{x:g}" cy="{y:g}" r="{radius * 1.5:g}" fill="url(#g-{color})"/>',
        )
        return f"h-{key}-{color}"

    def node(self, key, x, y):
        item = self.d["nodes"][key]
        kind = item.get("kind", "tile")
        self.spots[key] = (x, y, 42)
        if kind == "hero":
            return self.hero(key, x, y)
        half = 36 if self.m else 40
        if kind == "stop":
            self.add(
                f'<rect x="{x - half}" y="{y - half}" width="{half * 2}" height="{half * 2}" rx="21" fill="{self.c["stop"]}" stroke="{self.c["bad"]}" stroke-width="2"/>'
            )
            self.icon(x, y, 44, item.get("icon", "stop"), self.c["bad"])
        elif kind == "ghost":
            self.add(
                f'<rect x="{x - half}" y="{y - half}" width="{half * 2}" height="{half * 2}" rx="21" fill="{self.c["hero"]}" stroke="{self.c["muted"]}" stroke-width="2" stroke-dasharray="6 6"/>'
            )
            self.icon(x, y, 44, item["icon"], self.c["muted"])
        else:
            self.add(
                f'<rect x="{x - half}" y="{y - half}" width="{half * 2}" height="{half * 2}" rx="21" fill="#fff" filter="url(#sh)"/>'
            )
            self.icon(x, y, 46, item["icon"])
        if self.m:
            self.text(x + 54, y - 3, item["name"], 17.5, weight=650, anchor="start")
            self.text(x + 54, y + 20, item["role"], 15.5, "muted", anchor="start")
        else:
            self.text(x, y + 68, item["name"], 18, weight=650)
            self.text(x, y + 91, item["role"], 15.5, "muted")

    def hero(self, key, x, y):
        item, c = self.d["nodes"][key], self.c
        radius = 40 if self.m else 86
        self.spots[key] = (x, y, radius)
        self.add(
            f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{c["hero"]}" stroke="url(#gt)" stroke-width="{4 if self.m else 6}" filter="url(#sh)"/>'
        )
        names = self.t(item["name"])
        if self.m:
            self.icon(x, y, 46, item["icon"], "url(#gt)")
            self.text(x + 54, y - 3, " ".join(names), 19, weight=700, anchor="start")
            self.text(x + 54, y + 20, item["badge"], 15.5, "ok", 600, "start")
            left, level, anchor, start = x + 54, y + 50, "start", x + 66
        else:
            self.icon(x, y - 24, 70, item["icon"], "url(#gt)")
            for index, line in enumerate(names):
                self.text(
                    x,
                    y + (40 if len(names) > 1 else 50) + index * 18,
                    line,
                    15.5,
                    weight=700,
                )
            width = len(self.t(item["badge"])) * 7.6 + 30
            self.add(
                f'<rect x="{x - width / 2:g}" y="{y - 132}" width="{width:g}" height="28" rx="14" fill="{c["ok"]}" fill-opacity=".14"/>'
            )
            self.text(x, y - 113, item["badge"], 14.5, "ok", 600)
            left, level, anchor, start = (
                x,
                y + 118,
                "middle",
                x - (len(item["asks"]) - 1) * 16,
            )
        below = level + (34 if self.m else 38)
        if not item["asks"]:
            below = y + (44 if self.m else 110)
        for index, (question, color) in enumerate(item["asks"]):
            px = start + index * 32
            mark = f'<text x="{px:g}" y="{level + 5:g}" font-size="13.500" font-weight="700" text-anchor="middle" font-family="{FONT}" fill="'
            self.add(
                f'<circle cx="{px:g}" cy="{level:g}" r="12" fill="{c["pip"]}" stroke="{c[color]}" stroke-width="2"/>{mark}{c["text"]}">{index + 1}</text>'
            )
            self.add(
                f'<g class="hid" id="d{index}"><circle cx="{px:g}" cy="{level:g}" r="13" fill="{c[color]}"/>{mark}{c["ink"]}">{index + 1}</text></g>'
            )
            self.add(
                f'<g class="hid" id="k{index}"><circle cx="{px:g}" cy="{level:g}" r="13" fill="{c["seen"]}"/><path d="M{px - 5:g} {level:g}l4 4l7-8" stroke="#fff" stroke-width="2.400" fill="none"/></g>'
            )
            self.add(f'<g class="hid" id="q{index}">')
            self.text(left, below, question, 16, weight=600, anchor=anchor)
            self.add("</g>")
        self.add('<g class="base">')
        self.text(left, below, item["rest"], 16, "muted", anchor=anchor)
        self.add("</g>")
        if item.get("note"):
            self.text(left, below + 23, item["note"], 15, "muted", anchor=anchor)

    def line(self, key):
        """Caminho entre duas etapas; no celular, quem não é vizinho passa pela lateral."""
        edge = self.d["edges"][key]
        (x1, y1, r1), (x2, y2, r2) = self.spots[edge[0]], self.spots[edge[1]]
        if self.m:
            order = [item for item in self.d["mobile"] if not item.startswith("zone:")]
            if order.index(edge[1]) - order.index(edge[0]) == 1:
                hero = self.d["nodes"][edge[0]].get("kind") == "hero"
                return (
                    f"M{x1} {y1 + 44}V{y2 - 46}"
                    if not hero
                    else f"M{x1} {y1 + 46}V{y2 - 46}"
                )
            turn, lane = (
                12 if y2 > y1 else -12,
                {"bad": 9, "flow": 15, "ok": 21}.get(edge[2], 15),
            )
            return f"M{x1 - 42} {y1}H{lane + 12}Q{lane} {y1} {lane} {y1 + turn}V{y2 - turn}Q{lane} {y2} {lane + 12} {y2}H{x2 - 44}"
        if len(edge) > 3:
            return edge[3]
        if x1 == x2:
            return f"M{x1} {y1 + 102}V{y2 - 44}"
        a, b = x1 + r1 + (2 if r1 > 50 else -2), x2 - r2 - (4 if r2 > 50 else 0)
        if y1 == y2:
            return f"M{a} {y1}H{b}"
        if r1 > 50:
            turn = 30 if y2 > y1 else -30
            return f"M{x1 + 82} {y1 + turn}C{x1 + 82 + (b - a) * 0.6:g} {y1 + turn * 1.700:g} {b - (b - a) * 0.7:g} {y2} {b} {y2}"
        end = y2 + ((24 if y1 > y2 else -24) if r2 > 50 else 0)
        return f"M{a} {y1}C{(a + b) / 2:g} {y1} {(a + b) / 2:g} {end} {b} {end}"

    def build(self):
        d, c, mobile = self.d, self.c, self.m
        self.halos = {}
        self.title = (
            wrap(self.t(d["title"]), 360, 22) if mobile else [self.t(d["title"])]
        )
        self.shift = 27 * (len(self.title) - 1)
        places, zones = {}, []
        if mobile:
            width, y, opened = 420, 184 + self.shift, None
            for index, item in enumerate(d["mobile"]):
                if item.startswith("zone:"):
                    if opened:
                        zones.append((*opened, y - opened[1] - 62))
                        y += 8
                    opened = None
                    if item != "zone:":
                        opened = (item[5:], y - 44)
                        y += 38
                    continue
                places[item] = (76, y)
                y += (
                    196
                    if d["nodes"][item].get("kind") == "hero"
                    and d["nodes"][item].get("note")
                    else 170
                    if d["nodes"][item].get("kind") == "hero"
                    else 112
                )
            if opened:
                zones.append((*opened, y - opened[1] - 62))
            foot = y - 28
        else:
            width, foot = 1280, d.get("foot", 710)
            places = {key: item["at"] for key, item in d["nodes"].items()}
        for key, x_y in places.items():
            self.spots[key] = (
                *x_y,
                (40 if mobile else 86) if d["nodes"][key].get("kind") == "hero" else 42,
            )
        self.paths = {key: self.line(key) for key in d["edges"]}
        body = self.parts
        for zone in zones:
            name, tone = d["zones"][zone[0]][:2]
            body.append(
                f'<rect x="24" y="{zone[1]}" width="384" height="{zone[2]}" rx="28" fill="{c[tone]}" fill-opacity=".08"/>'
            )
            self.text(100, zone[1] + 27, name, 16, tone, 650, "start")
        if not mobile:
            for name, tone, x, y, w, h in d.get("zones", {}).values():
                body.append(
                    f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="34" fill="{c[tone]}" fill-opacity=".08"/>'
                )
                self.text(x + 24, y + 33, name, 16, tone, 650, "start")
        for key, edge in d["edges"].items():
            tone = edge[2]
            self.add(
                f'<path d="{self.paths[key]}" fill="none" stroke="{c[tone]}" stroke-opacity=".3" stroke-width="3"/><path class="run" d="{self.paths[key]}" fill="none" '
                f'stroke="{c[tone]}" stroke-width="3" stroke-linecap="round" stroke-dasharray="2 12" marker-end="url(#a-{tone})"/>'
            )
        mark = len(self.parts)
        for key, place in places.items():
            self.node(key, *place)
        if not mobile:
            for x, y, value, tone in d.get("labels", []):
                size = len(self.t(value)) * 8.2 + 30
                self.add(
                    f'<rect x="{x - size / 2:g}" y="{y - 17}" width="{size:g}" height="34" rx="17" fill="{c["bg"][1]}"/>'
                )
                self.text(x, y + 6, value, 16, tone, 600)
        height = self.footer(width, foot)
        self.timeline(width)
        self.parts[mark:mark] = self.halos.values()
        return self.finish(width, height)

    def footer(self, width, y):
        foot = self.d.get("footer")
        if not foot:
            return y + (20 if self.m else 50)
        title, items = foot
        if self.m:
            self.text(28, y, title, 16, "muted", anchor="start")
            columns = 1 if items[0][0].startswith("bar:") else 2
            spots = [
                (46 + (i % columns) * 192, y + 40 + (i // columns) * 56)
                for i in range(len(items))
            ]
            bottom = spots[-1][1] + 42
        else:
            self.text(40, y + 5, title, 16, "muted", anchor="start")
            left = 40 + len(self.t(title)) * 8 + 44
            spots = [
                (left + i * (1250 - left) / len(items), y) for i in range(len(items))
            ]
            bottom = y + 50
        for (name, label), (x, level) in zip(items, spots, strict=True):
            if name.startswith("bar:"):
                done, total, tone = name[4:].split(",")
                for i in range(int(total)):
                    fill = self.c["ok"] if i < int(done) else "none"
                    self.add(
                        f'<rect x="{x - 16 + i * 17:g}" y="{level - 22}" width="13" height="13" rx="4" fill="{fill}" stroke="{self.c["ok" if i < int(done) else tone]}" stroke-width="1.800"/>'
                    )
                self.text(x - 16, level + 14, label, 15.5, weight=500, anchor="start")
                continue
            self.add(
                f'<rect x="{x - 19:g}" y="{level - 19:g}" width="38" height="38" rx="11" fill="#fff" filter="url(#sh)"/>'
            )
            self.icon(x, level, 23, name)
            self.text(x + 29, level + 6, label, 15.5, weight=500, anchor="start")
        return bottom

    def timeline(self, width):
        """Cada caso é uma lista de passos: 'aresta', 'aresta:cor', '?n' (pergunta), '!n' (decisão) ou 'etapa=cor'."""
        now, hero = (
            0.0,
            next(
                (k for k, v in self.d["nodes"].items() if v.get("kind") == "hero"), None
            ),
        )
        for run, (caption, steps) in enumerate(self.d["runs"]):
            start, lit, asked = now, [], []
            now += 0.5
            lit.append(
                (
                    self.halo(self.d["edges"][steps[0].split(":")[0]][0], "flow"),
                    now - 0.2,
                )
            )
            for step in steps:
                if step[0] in "?!":
                    asked.append((f"q{step[1:]}", now, now + 0.8))
                    lit.append((("d" if step[0] == "!" else "k") + step[1:], now + 0.1))
                    now += 0.85
                    if step[0] == "!":
                        tone = self.d["nodes"][hero]["asks"][int(step[1:])][1]
                        lit.append((self.halo(hero, tone), now - 0.3))
                        now += 0.25
                elif "=" in step:
                    key, tone = step.split("=")
                    lit.append((self.halo(key, tone), now))
                    now += 0.4
                else:
                    key, _, tone = step.partition(":")
                    edge = self.d["edges"][key]
                    tone = tone or edge[2]
                    length = 1.8 if len(edge) > 4 else 0.7
                    self.moves.append((key, tone, now, now + length))
                    now += length
                    if self.d["nodes"][edge[1]].get("kind") != "hero":
                        lit.append((self.halo(edge[1], tone), now))
                    now += 0.25
            end = now + 1.9
            self.windows.append((f"c{run}", start + 0.1, end))
            self.windows += [(key, begin, end) for key, begin in lit]
            if asked:
                asked[-1] = (*asked[-1][:2], end)
                self.asked.append((asked[0][1], end))
            self.windows += asked
            self.add(f'<g class="hid" id="c{run}">')
            if self.m:
                for index, line in enumerate(wrap(self.t(caption), 376, 16)):
                    self.text(
                        22,
                        104 + self.shift + index * 20,
                        line,
                        16,
                        weight=600,
                        anchor="start",
                    )
            else:
                self.text(width - 40, 52, caption, 18, weight=600, anchor="end")
            self.add("</g>")
            now = end + 0.5
        self.total = now

    def finish(self, width, height):
        d, c, total = self.d, self.c, self.total

        def at(moment):
            return f"{max(0, min(100, moment / total * 100)):.2f}%"

        groups = {}
        for key, begin, end in self.windows:
            groups.setdefault(key, []).append((begin, end))
        for key, spans in groups.items():
            frames = "".join(
                f"{at(b)}{{opacity:0}}{at(b + 0.25)},{at(e - 0.25)}{{opacity:1}}{at(e)}{{opacity:0}}"
                for b, e in sorted(spans)
            )
            self.css.append(
                f"@keyframes w{key}{{0%{{opacity:0}}{frames}100%{{opacity:0}}}}#{key}{{animation:w{key} {total:.2f}s linear infinite}}"
            )
        for index, (key, tone, begin, end) in enumerate(self.moves):
            self.add(
                f'<g class="hid" id="m{index}" style="offset-path:path(\'{self.paths[key]}\');offset-rotate:0deg"><circle r="20" fill="url(#g-{tone})"/>'
                f'<circle r="7.500" fill="#fff" stroke="{c[tone]}" stroke-width="2.500"/></g>'
            )
            self.css.append(
                f"@keyframes v{index}{{0%,{at(begin - 0.02)}{{opacity:0;offset-distance:0%}}{at(begin)}{{opacity:1;offset-distance:0%;animation-timing-function:ease-in-out}}"
                f"{at(end)}{{opacity:1;offset-distance:100%}}{at(end + 0.12)},100%{{opacity:0;offset-distance:100%}}}}#m{index}{{animation:v{index} {total:.2f}s linear infinite}}"
            )
        if self.asked:
            frames = "".join(
                f"{at(b - 0.05)}{{opacity:1}}{at(b)},{at(e)}{{opacity:0}}{at(e + 0.05)}{{opacity:1}}"
                for b, e in self.asked
            )
            self.css.append(
                f"@keyframes b{{0%{{opacity:1}}{frames}100%{{opacity:1}}}}.base{{animation:b {total:.2f}s linear infinite}}"
            )
        tones = "".join(
            f'<radialGradient id="g-{k}"><stop offset=".45" stop-color="{c[k]}" stop-opacity=".65"/><stop offset="1" stop-color="{c[k]}" stop-opacity="0"/></radialGradient>'
            f'<marker id="a-{k}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M1 1L8 5L1 9" fill="none" stroke="{c[k]}" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></marker>'
            for k in ("flow", "ok", "warn", "bad")
        )
        size, left, top = (22, 22, 42) if self.m else (28, 40, 52)
        pill, tone = d["pill"]
        wide = len(self.t(pill)) * 7.6 + 28
        head = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height:g}" width="{width}" height="{height:g}" role="img" aria-labelledby="t d">'
            f'<title id="t">{escape(self.t(d["title"]))}</title><desc id="d">{escape(self.t(d["desc"]))}</desc><defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
            + "".join(
                f'<stop offset="{o}" stop-color="{v}"/>'
                for o, v in zip((0, 0.55, 1), c["bg"], strict=True)
            )
            + f'</linearGradient><linearGradient id="gt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4f83ff"/><stop offset="1" stop-color="#22c493"/></linearGradient>'
            f'<filter id="sh" x="-40%" y="-40%" width="180%" height="190%"><feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#020814" flood-opacity="{c["shade"]}"/></filter>{tones}</defs>'
            f'<rect width="{width}" height="{height:g}" rx="24" fill="url(#bg)"/>'
        ]
        body, self.parts = self.parts, head
        for line in self.title:
            self.text(left, top, line, size, weight=700, anchor="start")
            top += 27
        top -= 27
        self.add(
            f'<rect x="{left}" y="{top + 14}" width="{wide:g}" height="28" rx="14" fill="{c[tone]}" fill-opacity=".15"/>'
        )
        self.text(left + wide / 2, top + 33, pill, 14.5, tone, 600)
        rules = "".join(self.css)
        return (
            "\n".join(
                [
                    *self.parts,
                    *body,
                    (
                        f"<style>.hid{{opacity:0}}@media (prefers-reduced-motion:no-preference){{.run{{animation:f 1.4s linear infinite}}"
                        f"@keyframes f{{to{{stroke-dashoffset:-28}}}}{rules}}}</style></svg>"
                    ),
                ]
            )
            + "\n"
        )


def main():
    for language in ("pt", "en"):
        for theme in THEMES:
            for suffix in ("", "-mobile"):
                target = OUTPUT / f"answer-flow-{language}-{theme}{suffix}.svg"
                svg = Drawing(DATA, language, theme, bool(suffix)).build()
                target.write_text(svg, encoding="utf-8", newline="\n")
                print(target.name)


if __name__ == "__main__":
    main()
