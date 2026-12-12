"""Render the Signal card: headline numbers, contributions per year, languages.

Usage: python3 scripts/signal.py data.json assets/signal.svg
"""
import json
import sys

import modern as M

data = json.load(open(sys.argv[1]))
OUT = sys.argv[2]

YEARS = [int(y) for y in data['per_year']]
PER_YEAR = list(data['per_year'].values())
TOTAL = sum(PER_YEAR)
langs = sorted(data['languages'].items(), key=lambda kv: -kv[1]['size'])
lang_total = sum(v['size'] for _, v in langs) or 1
TOP = [(name, v['size'] / lang_total, v['color']) for name, v in langs[:5] if v['size'] / lang_total >= .01]  # under 1% goes to Other
OTHER = max(0.0, 1 - sum(p for _, p, _ in TOP))

CSS = '''
    .bar { transform-box: fill-box; transform-origin: 50% 100%; transform: scaleY(0); animation: grow 1s cubic-bezier(.16,1,.3,1) forwards; }
    @keyframes grow { to { transform: scaleY(1); } }
    .fade { opacity: 0; animation: fadein .6s ease forwards; }
    @keyframes fadein { to { opacity: 1; } }
    .seg { transform-box: fill-box; transform-origin: 0 50%; transform: scaleX(0); animation: segx 1s cubic-bezier(.16,1,.3,1) forwards; }
    @keyframes segx { to { transform: scaleX(1); } }
    .now { animation: nowp 2.4s ease-in-out infinite; }
    @keyframes nowp { 0%,100% { opacity: 1; } 50% { opacity: .55; } }
'''
DEFS = f'''<linearGradient id="barG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{M.CYAN}"/><stop offset="1" stop-color="{M.INDIGO}" stop-opacity=".55"/></linearGradient>
    <linearGradient id="barDim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{M.CYAN}" stop-opacity=".55"/><stop offset="1" stop-color="{M.INDIGO}" stop-opacity=".2"/></linearGradient>'''


def fmt(n):
    return f'{n:,}'


def hairline(y):
    return f'    <line x1="48" y1="{y}" x2="952" y2="{y}" stroke="#FFFFFF" stroke-opacity=".08"/>\n'


def title_row():
    return f'''    <text class="sans" x="48" y="62" font-size="24" font-weight="600" fill="{M.TXT}" letter-spacing="-.6">Signal</text>
    <text class="sans" x="128" y="62" font-size="15" fill="{M.DIM}">{len(YEARS) - 1} years of commits.</text>
    <text class="mono" x="952" y="60" font-size="10.5" letter-spacing="1.6" fill="#52525B" text-anchor="end">UPDATED NIGHTLY</text>
'''


def stats_row(y):
    items = [('CONTRIBUTIONS', fmt(TOTAL), f'since {YEARS[0]}'),
             ('PULL REQUESTS', fmt(data['merged_prs']), 'merged'),
             ('STARS', fmt(data['stars']), f'across {data["public_repos"]} public repos')]
    s, w = '', 904 / 3
    for i, (label, num, sub) in enumerate(items):
        x = 48 + i * w
        if i:
            s += f'    <line x1="{x-24:.0f}" y1="{y-18}" x2="{x-24:.0f}" y2="{y+62}" stroke="#FFFFFF" stroke-opacity=".08"/>\n'
        s += f'''    <g class="up" style="animation-delay:{.1 + i*.1:.1f}s">
      <text class="mono" x="{x:.0f}" y="{y}" font-size="10.5" letter-spacing="1.8" fill="{M.DIM}">{label}</text>
      <text class="sans" x="{x:.0f}" y="{y+46}" font-size="44" font-weight="600" fill="{M.TXT}" letter-spacing="-1.8">{num}</text>
      <text class="sans" x="{x:.0f}" y="{y+68}" font-size="13" fill="#52525B">{sub}</text>
    </g>
'''
    return s


def year_bars(base, maxh, x0=64, x1=936):
    s, n = '', len(YEARS)
    slot = (x1 - x0) / n
    bw = slot * .52
    top = max(PER_YEAR) or 1
    for i, (year, v) in enumerate(zip(YEARS, PER_YEAR)):
        cx = x0 + slot * i + slot / 2
        last = i == n - 1
        if v:
            h = max(4, maxh * v / top)
            fill = 'url(#barG)' if last else 'url(#barDim)'
            group = '<g class="now">' if last else '<g>'
            s += (f'    {group}<rect class="bar" x="{cx-bw/2:.1f}" y="{base-h:.1f}" width="{bw:.1f}" '
                  f'height="{h:.1f}" rx="5" fill="{fill}" style="animation-delay:{.3 + i*.06:.2f}s"/></g>\n')
            s += (f'    <text class="mono fade" x="{cx:.1f}" y="{base-h-10:.1f}" font-size="11" text-anchor="middle" '
                  f'fill="{M.TXT if last else M.DIM}" style="animation-delay:{.9 + i*.06:.2f}s">{fmt(v)}</text>\n')
        else:
            s += f'    <rect x="{cx-bw/2:.1f}" y="{base-2}" width="{bw:.1f}" height="2" rx="1" fill="#3F3F46"/>\n'
        s += f'    <text class="mono" x="{cx:.1f}" y="{base+24}" font-size="11" text-anchor="middle" fill="{M.TXT if last else "#52525B"}">’{str(year)[2:]}</text>\n'
    return s + f'    <line x1="{x0}" y1="{base+.5}" x2="{x1}" y2="{base+.5}" stroke="#FFFFFF" stroke-opacity=".08"/>\n'


def lang_bar(x0, y, w=904):
    parts = TOP + ([('Other', OTHER, '#3F3F46')] if OTHER > .005 else [])
    s, x = '', x0
    for i, (_, p, col) in enumerate(parts):
        s += f'    <rect class="seg" x="{x:.1f}" y="{y}" width="{max(w*p-3, 1):.1f}" height="8" rx="4" fill="{col}" style="animation-delay:{.4 + i*.08:.2f}s"/>\n'
        x += w * p
    lx = x0
    for name, p, col in parts:
        pct = f'{p*100:.0f}%'
        s += (f'    <circle cx="{lx+4}" cy="{y+32}" r="4" fill="{col}"/><text class="mono" x="{lx+14}" y="{y+36}" font-size="11.5" '
              f'fill="#D4D4D8">{name} <tspan fill="#52525B">{pct}</tspan></text>\n')
        lx += 14 + len(f'{name} {pct}') * 7.2 + 26
    return s


W, H = 1000, 580
body = (title_row() + stats_row(118) + hairline(214) + year_bars(408, 150) + hairline(456)
        + '    <text class="mono" x="48" y="492" font-size="10.5" letter-spacing="1.8" fill="#71717A">LANGUAGES</text>\n'
        + lang_bar(48, 510))
svg = (M.frame_open(W, H, 'Signal',
                    f'{fmt(TOTAL)} contributions since {YEARS[0]}, {data["merged_prs"]} merged pull requests, {data["stars"]} stars. '
                    'Top languages: ' + ', '.join(f'{n} {p*100:.0f}%' for n, p, _ in TOP) + '.', DEFS, CSS)
       + M.aurora([('a1', 900, -40, 280, 140, M.CYAN_D, .35), ('a2', 80, H + 60, 240, 120, M.INDIGO, .25)])
       + body + M.frame_close(W, H, beam=False))
open(OUT, 'w').write(svg)
print(f'wrote {OUT}: {TOTAL} contributions, {data["merged_prs"]} PRs, {data["stars"]} stars')
