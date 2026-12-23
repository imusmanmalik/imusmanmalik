"""Render assets/badge-<name>-{light,dark}.svg for the links at the top of the README."""

from common import THEMES, Fonts, write_svg

SIZES = {
    "label": ("sans", 12, 0),
    "value": ("sans-med", 12.5, 0),
}
H = 26
PAD = 9
ICON = 14
GAP = 5
STROKE = 'fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"'
ICONS = {
    "globe": f'<g {STROKE}><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3.2 3.2 3.2 14.8 0 18M12 3c-3.2 3.2-3.2 14.8 0 18"/></g>',
    "linkedin": '<g fill="currentColor"><circle cx="5.5" cy="5.5" r="2.2"/><path d="M3.6 9h3.8v11.5H3.6zM10 9h3.7v1.6c.6-1 1.9-1.9 3.8-1.9 '
    '3.9 0 4.5 2.5 4.5 5.8v6h-3.8v-5.3c0-1.3 0-2.9-1.8-2.9s-2.1 1.4-2.1 2.8v5.4H10z"/></g>',
    "x": f'<g {STROKE}><path d="M3 3h4.5L21 21h-4.5zM20 3l-7.2 7.8M4 21l7-7.6"/></g>',
    "speech": f'<g {STROKE}><path d="M4 4h16v12H9l-5 4z"/></g>',
    "led": '<circle cx="12" cy="12" r="7" fill="currentColor"/>',
}
# name, icon, icon colour, label, value
BADGES = [
    ("website", "globe", "own", "", "immalik.com"),
    ("linkedin", "linkedin", "own", "LinkedIn", "imusmanmalik"),
    ("x", "x", "ink", "", "@iamusmanmalik"),
    ("consulting", "led", "led", "available for", "1:1 consulting"),
    ("languages", "speech", "muted", "languages", "EN DE UR"),
]


def build_svg(theme, icon, color, label, value):
    c = THEMES[theme]
    fonts = Fonts(SIZES)
    x = PAD + ICON + GAP
    out = []
    for style, text, cls in (("label", label, "muted"), ("value", value, "ink")):
        if text:
            fragment, width = fonts.text(style, text, x, H / 2 + 4.2, cls)
            out.append(fragment)
            x += width + GAP
    width = round(x - GAP + PAD)
    name = f"{label} {value}".strip()
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {H}" width="{width}" height="{H}" role="img" aria-labelledby="t">'
        f'<title id="t">{name}</title><style>.ink{{fill:{c["ink"]}}}.muted{{fill:{c["muted"]}}}</style><defs>{fonts.defs_svg()}</defs>'
        f'<rect x=".5" y=".5" width="{width - 1}" height="{H - 1}" rx="4" fill="{c["cell"]}" stroke="{c["line"]}"/>'
        f'<g color="{c[color]}" transform="translate({PAD} {(H - ICON) / 2}) scale({ICON / 24:.4f})">{ICONS[icon]}</g>' + "".join(out) + "</svg>\n"
    )


def main():
    for name, *badge in BADGES:
        for theme in THEMES:
            print(write_svg(f"badge-{name}", theme, build_svg(theme, *badge)))


if __name__ == "__main__":
    main()
