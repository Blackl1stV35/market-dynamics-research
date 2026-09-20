"""Colour-vision check for the dashboard chart palettes (OKLab delta-E x100, Machado 2009 CVD, severity 1.0)."""
import itertools, math

def hex2rgb(h): h = h.lstrip('#'); return [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
def lin(c): return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def unlin(c): c = min(max(c, 0), 1); return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
def oklab(rgb):
    r, g, b = [lin(c) for c in rgb]
    l = 0.4122214708*r + 0.5363325363*g + 0.0514459929*b
    m = 0.2119034982*r + 0.6806995451*g + 0.1073969566*b
    s = 0.0883024619*r + 0.2817188376*g + 0.6299787005*b
    l, m, s = [x ** (1/3) for x in (l, m, s)]
    return (0.2104542553*l + 0.7936177850*m - 0.0040720468*s,
            1.9779984951*l - 2.4285922050*m + 0.4505937099*s,
            0.0259040371*l + 0.7827717662*m - 0.8086757660*s)
MATS = {
 'normal': [[1,0,0],[0,1,0],[0,0,1]],
 'protan': [[0.152286,1.052583,-0.204868],[0.114503,0.786281,0.099216],[-0.003882,-0.048116,1.051998]],
 'deutan': [[0.367322,0.860646,-0.227968],[0.280085,0.672501,0.047413],[-0.011820,0.042940,0.968881]],
 'tritan': [[1.255528,-0.076749,-0.178779],[-0.078411,0.930809,0.147602],[0.004733,0.691367,0.303900]],
}
def sim(rgb, M):
    l = [lin(c) for c in rgb]
    return [unlin(sum(M[i][j] * l[j] for j in range(3))) for i in range(3)]
def de(a, b): return 100 * math.sqrt(sum((x - y) ** 2 for x, y in zip(oklab(a), oklab(b))))

FAMILIES = {
 'light': {'arms': ['#1F5F99', '#C9711F', '#7A4FA0', '#5F6B78'], 'pools': ['#0E8A94', '#B03A78', '#74821A'],
           'pnl': ['#3E7CB1', '#D98A2B', '#3F8F5F', '#8B95A1']},
 'dark':  {'arms': ['#6DB0F2', '#F0A659', '#B99BE6', '#9AA6B2'], 'pools': ['#4CC9D3', '#EE7DB4', '#B7CC52'],
           'pnl': ['#6DA6DC', '#F0A659', '#63C08A', '#8794A1']},
}
SURF = {'light': '#FFFFFF', 'dark': '#161B21'}
for theme, fams in FAMILIES.items():
    for fam, cols in fams.items():
        worst = {}
        for mode, M in MATS.items():
            vals = [de(sim(hex2rgb(a), M), sim(hex2rgb(b), M)) for a, b in itertools.combinations(cols, 2)]
            worst[mode] = min(vals)
        surf_de = min(de(hex2rgb(c), hex2rgb(SURF[theme])) for c in cols)
        print(f"{theme:5s} {fam:6s} min pair dE  " + "  ".join(f"{k}:{v:5.1f}" for k, v in worst.items()) + f"   min dE vs surface {surf_de:5.1f}")
