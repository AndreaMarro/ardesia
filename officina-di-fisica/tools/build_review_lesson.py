#!/usr/bin/env python3
"""Compile the authored CRIC lesson to safe HTML without third-party packages.

This is intentionally a small renderer for this manuscript, not a general
Markdown engine. Only paragraph, emphasis, headings, details and display-math
constructs are supported. Any other input HTML is escaped.
"""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
import re


PACKAGE_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = PACKAGE_ROOT / "docs/evidence/revisione-didattica-20261204/lesson-content.json"
DEFAULT_OUTPUT = PACKAGE_ROOT / "preview/revisione/lesson.json"


def inline(text: str) -> str:
    text = html.escape(text, quote=True)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", text)
    return text


def compact_math(latex: str) -> str:
    """Use explicit pedagogical lines instead of making phone users pan."""
    clean = re.sub(r"\s+", " ", latex).strip()
    replacements = {
        r"V_{\mathrm{immerso}}+V_{\mathrm{emerso}}=V_{\mathrm{totale}}=450\,\mathrm{cm^3}.":
            r"\begin{gathered}V_{\mathrm{immerso}}+V_{\mathrm{emerso}}\\=V_{\mathrm{totale}}\\=450\,\mathrm{cm^3}\end{gathered}",
        r"\frac{\rho_{\mathrm{blocco}}}{\rho_{\mathrm{acqua}}} =\frac{800}{1000}=\frac{8}{10}=0{,}80.":
            r"\begin{aligned}\frac{\rho_{\mathrm{blocco}}}{\rho_{\mathrm{acqua}}}&=\frac{800}{1000}\\&=\frac{8}{10}=0{,}80\end{aligned}",
        r"\rho=\frac{m}{V} \quad\Longrightarrow\quad m=\rho V.":
            r"\begin{aligned}\rho&=\frac{m}{V}\\m&=\rho V\end{aligned}",
        r"P=m_{\mathrm{blocco}}g=\rho_b Vg.":
            r"\begin{aligned}P&=m_{\mathrm{blocco}}g\\&=\rho_b Vg\end{aligned}",
        r"S=m_{\mathrm{acqua\ spostata}}g=\rho_a V_i g.":
            r"\begin{aligned}S&=m_{\mathrm{acqua\ spostata}}g\\&=\rho_a V_i g\end{aligned}",
        r"V_i=\frac{800\,\mathrm{kg/m^3}}{1000\,\mathrm{kg/m^3}} \times450\,\mathrm{cm^3}.":
            r"\begin{aligned}V_i&=\frac{800\,\mathrm{kg/m^3}}{1000\,\mathrm{kg/m^3}}\\&\quad\times450\,\mathrm{cm^3}\end{aligned}",
        r"V_i=0{,}80\times450\,\mathrm{cm^3} =360\,\mathrm{cm^3}.":
            r"\begin{aligned}V_i&=0{,}80\times450\,\mathrm{cm^3}\\&=360\,\mathrm{cm^3}\end{aligned}",
        r"V_e=V-V_i=450\,\mathrm{cm^3}-360\,\mathrm{cm^3} =\boxed{90\,\mathrm{cm^3}}.":
            r"\begin{aligned}V_e&=V-V_i\\&=(450-360)\,\mathrm{cm^3}\\&=\boxed{90\,\mathrm{cm^3}}\end{aligned}",
        r"\frac{V_i}{V}=\frac{900}{1000}=0{,}90.":
            r"\begin{aligned}\frac{V_i}{V}&=\frac{900}{1000}\\&=0{,}90\end{aligned}",
        r"V_i=0{,}90\times450=405\,\mathrm{cm^3}, \qquad V_e=450-405=45\,\mathrm{cm^3}.":
            r"\begin{aligned}V_i&=0{,}90\times450\,\mathrm{cm^3}\\&=405\,\mathrm{cm^3}\\[0.5em]V_e&=(450-405)\,\mathrm{cm^3}\\&=45\,\mathrm{cm^3}\end{aligned}",
    }
    return replacements.get(clean, latex.strip().removesuffix("."))


def render(markdown: str) -> str:
    lines = markdown.splitlines()
    output: list[str] = []
    paragraph: list[str] = []
    equation: list[str] | None = None
    details_depth = 0

    def flush() -> None:
        if paragraph:
            output.append("<p>" + inline(" ".join(paragraph)) + "</p>")
            paragraph.clear()

    for raw in lines:
        line = raw.strip()
        if equation is not None:
            if line == r"\]":
                latex = compact_math("\n".join(equation))
                output.append('<div class="formula" data-math="' + html.escape(latex, quote=True) + '"></div>')
                equation = None
            else:
                equation.append(raw)
            continue
        if line == r"\[":
            flush()
            equation = []
        elif not line:
            flush()
        elif line == "<details>":
            flush()
            output.append("<details>")
            details_depth += 1
        elif line == "</details>":
            flush()
            if not details_depth:
                raise ValueError("Unmatched details closure")
            output.append("</details>")
            details_depth -= 1
        elif line.startswith("<summary>") and line.endswith("</summary>"):
            flush()
            if not details_depth:
                raise ValueError("Summary outside details")
            output.append("<summary>" + inline(line[len("<summary>"):-len("</summary>")]) + "</summary>")
        elif line.startswith("### "):
            flush()
            title = re.sub(r"^\d+[.)]\s*", "", line[4:])
            output.append("<h3>" + inline(title) + "</h3>")
        else:
            paragraph.append(line)
    flush()
    if equation is not None or details_depth:
        raise ValueError("Unclosed math or details block")
    return "\n".join(output)


def compile_lesson(source: Path, destination: Path) -> dict:
    data = json.loads(source.read_text(encoding="utf-8"))
    for section in data["sections"]:
        markdown = section.pop("markdown")
        section["title"] = re.sub(r"^\d+[.)]\s*", "", section["title"])
        if section["id"] == "problema":
            markdown = markdown.split("### Una previsione prima del calcolo", 1)[0].strip()
            section["introHtml"] = render(markdown)
            section["bodyHtml"] = ""
        elif section["id"] in {"equilibrio", "calcolo"}:
            markers = {"equilibrio": "### Confronta tre posizioni del blocco",
                       "calcolo": "### Dal risultato al disegno"}
            marker = markers[section["id"]]
            if markdown.count(marker) != 1:
                raise ValueError(f"Expected exactly one teaching transition in {section['id']}")
            intro, remainder = markdown.split(marker, 1)
            section["introHtml"] = render(intro.strip())
            section["bodyHtml"] = render(remainder.strip())
        elif section["id"] == "variazione":
            intro, remainder = markdown.split("\n\n", 1)
            # The comparison prediction is rendered by the app before the explanation.
            remainder = remainder.split("\n\n", 1)[1]
            section["introHtml"] = render(intro)
            section["bodyHtml"] = render(remainder)
            markdown = intro + "\n\n" + remainder
        elif section["id"] == "prova":
            markdown = markdown.split("Puoi chiedere un suggerimento", 1)[0].strip()
        section["html"] = render(markdown)
    data["rendering"] = {
        "format": "safe-authored-html/1",
        "math": "katex-display-data-math",
        "initialPredictionPlacement": "after-problema-before-densita",
        "comparisonPredictionPlacement": "after-variazione-introHtml-before-bodyHtml",
        "transferControls": "render-from-transfer-metadata-not-hidden-solution-html",
        "forcePlacement": "after-equilibrio-introHtml-before-bodyHtml",
        "resultPlacement": "after-calcolo-introHtml-before-bodyHtml",
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    data = compile_lesson(args.source, args.output)
    print(json.dumps({"output": str(args.output), "sections": len(data["sections"]), "math_blocks": sum(s["html"].count('class="formula"') for s in data["sections"])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
