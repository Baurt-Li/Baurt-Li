"""Frame the animated GitHub calendar in the profile's paper and ink colors."""

from pathlib import Path
import sys
from xml.etree import ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)

THEMES = {
    "light": {
        "paper": "#F7F1E5", "ink": "#403126", "muted": "#6D5C50",
        "rule": "#D7CAB5", "snake": "#557331",
        "cells": ["#E9E0D1", "#E8BD8B", "#D99A63", "#B6683D", "#843F28"],
    },
    "dark": {
        "paper": "#24231F", "ink": "#F5E8D3", "muted": "#C7BBA6",
        "rule": "#494439", "snake": "#D9F982",
        "cells": ["#39362F", "#73513B", "#AA6F43", "#DC9B60", "#F5CE91"],
    },
}


def style_calendar(source, theme, destination):
    tree = ET.parse(source)
    svg = tree.getroot()
    left, top, width, height = map(int, svg.attrib["viewBox"].split())
    left, top, width, height = left - 12, top - 40, width + 24, height + 52
    svg.set("viewBox", f"{left} {top} {width} {height}")
    svg.set("width", str(width))
    svg.set("height", str(height))
    days = [r for r in svg.findall(f"{{{SVG}}}rect") if r.get("class", "").split()[:1] == ["c"]]
    if not days:
        raise ValueError("The source SVG contains no calendar cells")
    active = sum(len(r.get("class").split()) > 1 for r in days)
    title = ET.Element("title")
    title.text = f"Baurt-Li 的贡献贪吃蛇 · 过去一年有 {active} 个活跃日"
    svg.insert(0, title)
    border = ET.Element("rect", {
        "x": str(left + 1), "y": str(top + 1),
        "width": str(width - 2), "height": str(height - 2), "rx": "16",
        "fill": theme["paper"], "stroke": theme["rule"],
    })
    svg.insert(1, border)
    colors = theme["cells"]
    variables = {"cs": theme["snake"], "cb": theme["rule"], "ce": colors[0]}
    variables.update({f"c{i}": color for i, color in enumerate(colors)})
    style = ET.SubElement(svg, "style")
    style.text = ":root{" + ";".join(f"--{k}:{v}" for k, v in variables.items()) + "}" + (
        "@media(prefers-reduced-motion:reduce){.c,.s,.u{animation:none!important}.s,.u{visibility:hidden}}"
    )
    header = ET.SubElement(svg, "g", {"font-family": "system-ui,sans-serif"})
    x0, baseline = left + 28, top + 34
    label = ET.SubElement(header, "text", {
        "x": str(x0), "y": str(baseline), "font-size": "14",
        "font-weight": "600", "fill": theme["ink"],
    })
    label.text = f"过去一年 · {active} 个活跃日"
    x1 = left + width - 129
    for offset, text in [(-21, "少"), (83, "多")]:
        ET.SubElement(header, "text", {
            "x": str(x1 + offset), "y": str(baseline - 1),
            "font-size": "12", "fill": theme["muted"],
        }).text = text
    for i, color in enumerate(colors):
        ET.SubElement(header, "rect", {
            "x": str(x1 + 16 * i), "y": str(baseline - 11), "rx": "3",
            "width": "12", "height": "12", "fill": color,
        })
    tree.write(destination, encoding="utf-8")
    print(f"{destination.name}: {active} active days, {len(days)} calendar days")


if __name__ == "__main__":
    file = Path(sys.argv[1])
    for name, palette in THEMES.items():
        style_calendar(file, palette, file.with_name(f"snake-{name}.svg"))
