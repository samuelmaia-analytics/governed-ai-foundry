"""Gera o diagrama animado dos READMEs, em dois idiomas e dois temas.

Na raiz do repositório:

    python docs/answer_flow.py

As verificações e os limites vêm de src/governance_rag.py. Os valores de cada pergunta foram
obtidos ao executar answer_question com os documentos fictícios de contracts/, e os da medição,
com "python -m demo --evaluate". Usa só a biblioteca padrão, e o SVG não tem scripts nem
recursos externos.
"""

from html import escape
from pathlib import Path

WIDTH, HEIGHT = 960, 842
SANS = "-apple-system,Segoe UI,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,Consolas,Menlo,monospace"

THEMES = {
    "dark": {
        "background": "#0d1626", "band": "#121f33", "card": "#1a2b45", "line": "#35507a",
        "text": "#f2f6fc", "muted": "#a9bad3", "flow": "#7fb2ff", "ok": "#4cd08d",
        "warn": "#f0bf4f", "bad": "#ff8a80",
    },
    "light": {
        "background": "#ffffff", "band": "#f3f6fb", "card": "#ffffff", "line": "#b9c8de",
        "text": "#14233a", "muted": "#4c5f7b", "flow": "#2563c9", "ok": "#137a47",
        "warn": "#8a5a00", "bad": "#b3261e",
    },
}

SOURCE_X = [28 + index * 184 for index in range(5)]
SOURCE_Y, SOURCE_W, SOURCE_H = 52, 168, 88
QUESTION_X, QUESTION_W = 28, 258
CHECK_X, CHECK_W = [298, 412, 526, 640], 104
RESULT_X, RESULT_W = 758, 174
ROW_Y, ROW_STEP, ROW_H = 262, 84, 62
MEASURE_Y, GATE_Y, LEGEND_Y = 612, 720, 814

# Acertos, total e cor dos erros em cada grupo de perguntas avaliadas.
MEASURES = [(28, 16, 20, "bad"), (562, 6, 10, "warn")]

# Cor de cada verificação por pergunta; None indica que ela não chegou a ser feita.
OUTCOMES = [
    (["ok", "ok", "ok", "ok"], "ok"),
    (["ok", "bad", None, None], "flow"),
    (["bad", None, None, None], "bad"),
    (["ok", "ok", "ok", "ok"], "warn"),
]

TEXTS = {
    "pt": {
        "title": "Foundry: por que o assistente responde, se abstém ou recusa",
        "description": (
            "Uma fonte só entra na base se estiver aprovada, em pasta permitida, sem alteração e "
            "sem dado pessoal. Quatro perguntas passam pelas mesmas verificações. A primeira "
            "recebe a citação. A segunda cita uma execução que nenhum documento menciona, e o assistente "
            "se abstém. A terceira traz um CPF e é recusada antes da busca. A quarta recebe uma "
            "citação que não responde à pergunta, um limite conhecido. Em 30 perguntas avaliadas, o "
            "documento certo veio primeiro em 16 das 20 com resposta, e o assistente se absteve em "
            "6 das 10 sem resposta. O Publication Gate decide sem consultar o assistente."
        ),
        "sources_title": "1  Só documento aprovado entra na base",
        "sources": [
            ("approved", "Aprovado?", "Marcado no manifesto"),
            ("path", "Pasta permitida?", "Só contracts/"),
            ("sha256", "Não mudou?", "Hash igual ao aprovado"),
            ("sensitive", "Sem dado pessoal?", "Nem credencial"),
            ("base", "8 trechos", "Um por documento"),
        ],
        "questions_title": "2  Cada pergunta passa pelas mesmas verificações",
        "checks": [
            ("Dado pessoal", "nenhum"),
            ("Termos comuns", "2 ou mais, 40%"),
            ("Semelhança", "0,08 ou mais"),
            ("Citação", "igual à fonte"),
        ],
        "rows": [
            (("Como validar a duplicidade de", "pedidos fictícios do Projeto Farol?"),
             ["nenhum", "4 de 5", "0,37", "literal"], ("Responde", "Arquivo, linhas e hash")),
            (("Por que a publicação run_demo", "foi bloqueada?"),
             ["nenhum", "sem run_demo", "", ""], ("Abstém-se", "Evidência insuficiente")),
            (("O cliente de CPF •••.•••.•••-••", "duplicou pedidos?"),
             ["CPF", "", "", ""], ("Recusa", "Antes da busca")),
            (("Qual é o prazo de entrega dos", "pedidos do Projeto Farol?"),
             ["nenhum", "3 de 4", "0,54", "literal"], ("Cita sem responder", "Limite conhecido")),
        ],
        "gate": (
            "Decide por regras fixas, sem consultar o assistente. No cenário "
            "fictício: Needs Review."
        ),
        "measure_title": "3  O que aconteceu em 30 perguntas avaliadas",
        "measures": [
            ("16 de 20", "documento certo em primeiro"),
            ("6 de 10", "absteve-se quando devia"),
        ],
        "legend": "Documentos fictícios. Os valores foram obtidos ao executar o código.",
        "captions": [
            "Antes das perguntas: cada documento é conferido e entra na base.",
            "Pergunta 1: a regra existe em um documento, e a resposta é o texto original.",
            "Pergunta 2: nenhum documento menciona run_demo. O assistente se abstém.",
            "Pergunta 3: há um CPF. A pergunta é recusada antes da busca.",
            (
                "Pergunta 4: o documento fala do prazo de atualização, não de entrega. A "
                "pessoa precisa conferir."
            ),
            "Medição: cada quadro é uma pergunta. Os vazados são erros da busca por termos.",
        ],
    },
    "en": {
        "title": "Foundry: why the assistant answers, abstains or refuses",
        "description": (
            "A source enters the corpus only if it is approved, in an allowed folder, unchanged "
            "and free of personal data. Four questions go through the same checks. The first gets "
            "the citation. The second names a run that no document mentions, so the assistant abstains. "
            "The third contains a taxpayer number and is refused before the search. The fourth "
            "gets a citation that does not answer it, a known limit. Across 30 assessed questions, the "
            "right document came first in 16 of the 20 with an answer, and the assistant abstained "
            "in 6 of the 10 without one. The Publication Gate decides without the assistant."
        ),
        "sources_title": "1  Only approved documents enter the corpus",
        "sources": [
            ("approved", "Approved?", "Marked in the manifest"),
            ("path", "Allowed folder?", "Only contracts/"),
            ("sha256", "Unchanged?", "Hash as approved"),
            ("sensitive", "No personal data?", "No credentials either"),
            ("base", "8 passages", "One per document"),
        ],
        "questions_title": "2  Every question goes through the same checks",
        "checks": [
            ("Personal data", "none"),
            ("Shared terms", "2 or more, 40%"),
            ("Similarity", "0.08 or more"),
            ("Citation", "same as source"),
        ],
        "rows": [
            (("How are duplicate fictional orders", "checked in the Farol project?"),
             ["none", "4 of 5", "0.37", "literal"], ("Answers", "File, lines and hash")),
            (("Why was the run_demo publication", "blocked?"),
             ["none", "no run_demo", "", ""], ("Abstains", "Not enough evidence")),
            (("Did the customer with CPF", "•••.•••.•••-•• duplicate orders?"),
             ["CPF", "", "", ""], ("Refuses", "Before the search")),
            (("What is the delivery time for", "orders in the Farol project?"),
             ["none", "3 of 4", "0.54", "literal"], ("Cites, no answer", "Known limit")),
        ],
        "gate": (
            "Decides by fixed rules, without the assistant. In the fictional "
            "scenario: Needs Review."
        ),
        "measure_title": "3  What happened across 30 assessed questions",
        "measures": [
            ("16 of 20", "right document first"),
            ("6 of 10", "abstained when it should"),
        ],
        "legend": (
            "Fictional documents. Values come from running the code with the "
            "questions in Portuguese."
        ),
        "captions": [
            "Before any question: each document is checked and enters the corpus.",
            "Question 1: the rule is in a document, and the answer is the original text.",
            "Question 2: no document mentions run_demo. The assistant abstains.",
            "Question 3: it contains a CPF, a taxpayer number. It is refused before the search.",
            (
                "Question 4: the document covers update time, not delivery time. "
                "A person must check."
            ),
            "Measurement: each square is a question. Hollow ones are errors of the term search.",
        ],
    },
}


class Canvas:
    """Reúne os elementos SVG de um tema."""

    def __init__(self, colors):
        self.colors = colors
        self.parts = []

    def add(self, markup):
        self.parts.append(markup)

    def text(self, x, y, value, size, color="text", weight=400, font=SANS):
        self.add(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{self.colors[color]}" font-family="{font}">{escape(value)}</text>'
        )

    def box(self, x, y, width, height, fill, stroke=None, stroke_width=1.2, radius=9, extra=""):
        paint = "none" if fill == "none" else self.colors[fill]
        border = f' stroke="{self.colors[stroke]}" stroke-width="{stroke_width}"' if stroke else ""
        self.add(
            f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" '
            f'fill="{paint}"{border}{extra}/>'
        )

    def outline(self, name, x, y, width, height, color):
        self.box(x, y, width, height, "none", color, 3.2, 9, f' class="hidden" id="{name}"')

    def arrow(self, path, color="flow"):
        self.add(
            f'<path d="{path}" fill="none" stroke="{self.colors[color]}" stroke-width="2.2" '
            f'marker-end="url(#arrow)"/>'
        )


def draw_sources(canvas, text):
    canvas.box(12, 12, 936, 142, "band", radius=14)
    canvas.text(28, 38, text["sources_title"], 15.5, weight=700)
    for index, (x, (name, heading, detail)) in enumerate(
        zip(SOURCE_X, text["sources"], strict=True)
    ):
        last = index == len(SOURCE_X) - 1
        canvas.box(x, SOURCE_Y, SOURCE_W, SOURCE_H, "card", "ok" if last else "line")
        canvas.text(x + 13, SOURCE_Y + 23, name, 12, "ok" if last else "flow", 600, MONO)
        canvas.text(x + 13, SOURCE_Y + 47, heading, 15.5, weight=700)
        canvas.text(x + 13, SOURCE_Y + 69, detail, 12.5, "muted")
        if not last:
            canvas.arrow(f"M{x + SOURCE_W} {SOURCE_Y + 44}H{x + SOURCE_W + 14}")
    canvas.arrow(f"M{SOURCE_X[4] + 84} {SOURCE_Y + SOURCE_H}V178")


def draw_questions(canvas, text):
    canvas.box(12, 180, 936, 418, "band", radius=14)
    canvas.text(28, 206, text["questions_title"], 15.5, weight=700)
    for x, (heading, rule) in zip(CHECK_X, text["checks"], strict=True):
        canvas.text(x + 2, 232, heading, 13, weight=700)
        canvas.text(x + 2, 249, rule, 12, "muted")
    rows = zip(text["rows"], OUTCOMES, strict=True)
    for index, ((question, values, result), (colors, final)) in enumerate(rows):
        y = ROW_Y + index * ROW_STEP
        canvas.box(QUESTION_X, y, QUESTION_W, ROW_H, "card", "line")
        canvas.text(QUESTION_X + 13, y + 26, question[0], 13.5, weight=600)
        canvas.text(QUESTION_X + 13, y + 46, question[1], 13.5, weight=600)
        for x, value, color in zip(CHECK_X, values, colors, strict=True):
            if color:
                canvas.box(x, y, CHECK_W, ROW_H, "card", color, 1.6)
                canvas.text(x + 9, y + 37, value, 13 if len(value) > 9 else 15, color, 700)
            else:
                canvas.box(x, y, CHECK_W, ROW_H, "none", "line", 1, 9, ' stroke-dasharray="4 4"')
        canvas.box(RESULT_X, y, RESULT_W, ROW_H, "card", final, 1.8)
        canvas.text(RESULT_X + 13, y + 27, result[0], 15, final, 700)
        canvas.text(RESULT_X + 13, y + 47, result[1], 12.5, "muted")
        canvas.add(
            f'<path d="M{QUESTION_X + 13} {y + 71}H{RESULT_X + RESULT_W - 13}" '
            f'stroke="{canvas.colors["line"]}" stroke-width="1.6"/>'
        )


def draw_measures(canvas, text):
    canvas.box(12, MEASURE_Y, 936, 94, "band", radius=14)
    canvas.text(28, MEASURE_Y + 26, text["measure_title"], 15.5, weight=700)
    for (x, correct, total, error), (score, label) in zip(MEASURES, text["measures"], strict=True):
        canvas.text(x, MEASURE_Y + 52, score, 15.5, "ok", 700)
        canvas.text(x + 76, MEASURE_Y + 52, label, 13.5, "muted")
        for index in range(total):
            fill, stroke = ("ok", "ok") if index < correct else ("none", error)
            canvas.box(x + index * 24, MEASURE_Y + 64, 17, 17, fill, stroke, 2, 4)


def draw_gate(canvas, text):
    canvas.box(12, GATE_Y, 936, 62, "band", "line", 1.2, 14, ' stroke-dasharray="6 4"')
    canvas.text(28, GATE_Y + 37, "Publication Gate", 15.5, weight=700)
    canvas.text(172, GATE_Y + 37, text["gate"], 13.5, "muted")


def draw_highlights(canvas, text):
    """Camada visível só durante a animação."""
    canvas.add('<g class="legend">')
    canvas.text(28, LEGEND_Y, text["legend"], 13.5, "muted")
    canvas.add("</g>")
    for index, caption in enumerate(text["captions"]):
        canvas.add(f'<g class="hidden" id="caption{index}">')
        canvas.text(28, LEGEND_Y, caption, 14, weight=600)
        canvas.add("</g>")
    for index, x in enumerate(SOURCE_X):
        canvas.outline(f"source{index}", x, SOURCE_Y, SOURCE_W, SOURCE_H, "ok")
    for index, (colors, final) in enumerate(OUTCOMES):
        y = ROW_Y + index * ROW_STEP
        canvas.outline(f"question{index}", QUESTION_X, y, QUESTION_W, ROW_H, "flow")
        for column, color in enumerate(colors):
            if color:
                canvas.outline(f"check{index}-{column}", CHECK_X[column], y, CHECK_W, ROW_H, color)
        canvas.outline(f"result{index}", RESULT_X, y, RESULT_W, ROW_H, final)
        canvas.add(
            f'<circle class="hidden" id="dot{index}" cx="{QUESTION_X + 13}" cy="{y + 71}" r="6.5" '
            f'fill="{canvas.colors[final]}"/>'
        )
    for index, (x, _correct, total, _error) in enumerate(MEASURES):
        canvas.outline(f"measure{index}", x - 8, MEASURE_Y + 34, total * 24 + 9, 54, "flow")


def animation_css():
    windows, dots, clock = [], [], 0.0
    windows += [(f"source{index}", 0.5 + index * 0.6, 5.4) for index in range(5)]
    windows.append(("caption0", 0, 5.4))
    clock = 6.2
    for index, (colors, _final) in enumerate(OUTCOMES):
        reached = [column for column, color in enumerate(colors) if color]
        start = clock + 0.9
        stops = [(clock + 0.2, 0), (start, 0)]
        for step, column in enumerate(reached):
            moment = start + (step + 1) * 0.8
            stops.append((moment, CHECK_X[column] + CHECK_W / 2 - QUESTION_X - 13))
            windows.append((f"check{index}-{column}", moment - 0.1, 0))
        arrival = start + (len(reached) + 1) * 0.8
        stops.append((arrival, RESULT_X + RESULT_W / 2 - QUESTION_X - 13))
        end = arrival + 3
        windows = [(name, begin, finish or end) for name, begin, finish in windows]
        windows += [
            (f"caption{index + 1}", clock, end),
            (f"question{index}", clock + 0.1, end),
            (f"result{index}", arrival - 0.1, end),
        ]
        dots.append((f"dot{index}", stops, end))
        clock = end + 0.7
    windows += [("caption5", clock, clock + 5)]
    windows += [(f"measure{index}", clock + 0.5 + index * 1.2, clock + 5) for index in range(2)]
    total = clock + 5.7

    def at(moment):
        return f"{min(100.0, moment / total * 100):.2f}%"

    def rule(name, keys):
        return (
            f"@keyframes k-{name}{{{keys}}}"
            f"#{name}{{animation:k-{name} {total:.1f}s linear infinite}}"
        )

    rules = [".legend{opacity:0}"]
    for name, start, end in windows:
        keys = (
            f"0%,{at(start)}{{opacity:0}}{at(start + 0.25)},{at(end)}{{opacity:1}}"
            f"{at(end + 0.4)},100%{{opacity:0}}"
        )
        rules.append(rule(name, keys))
    for name, stops, end in dots:
        last = f"transform:translate({stops[-1][1]}px,0)"
        keys = f"0%,{at(stops[0][0] - 0.1)}{{opacity:0;transform:translate(0,0)}}"
        for moment, offset in stops:
            keys += f"{at(moment)}{{opacity:1;transform:translate({offset}px,0)}}"
        keys += f"{at(end)}{{opacity:1;{last}}}{at(end + 0.4)},100%{{opacity:0;{last}}}"
        rules.append(rule(name, keys))
    motion = "".join(rules)
    return f".hidden{{opacity:0}}@media (prefers-reduced-motion:no-preference){{{motion}}}"


def render(text, colors):
    canvas = Canvas(colors)
    canvas.add(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'width="{WIDTH}" height="{HEIGHT}" role="img" aria-labelledby="t d">'
        f'<title id="t">{escape(text["title"])}</title>'
        f'<desc id="d">{escape(text["description"])}</desc>'
        f'<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" '
        f'markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="{colors["flow"]}"/>'
        f"</marker></defs>"
    )
    canvas.box(0, 0, WIDTH, HEIGHT, "background", radius=16)
    draw_sources(canvas, text)
    draw_questions(canvas, text)
    draw_measures(canvas, text)
    draw_gate(canvas, text)
    draw_highlights(canvas, text)
    canvas.add(f"<style>{animation_css()}</style></svg>")
    return "\n".join(canvas.parts) + "\n"


def main():
    folder = Path(__file__).resolve().parent
    for language, text in TEXTS.items():
        for theme, colors in THEMES.items():
            target = folder / f"answer-flow-{language}-{theme}.svg"
            target.write_text(render(text, colors), encoding="utf-8", newline="\n")
            print(target.name)


if __name__ == "__main__":
    main()
