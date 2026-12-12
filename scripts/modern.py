"""Render the profile SVGs (header, about, stack, footer) in one shared style.

Usage: python3 scripts/modern.py assets
"""
import base64, datetime, os, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else None
V = set(os.environ.get('VARIANTS', 'B').split(','))  # A: est. mark, B: uptime card, C: about line, D: footer years
FIRST_YEAR = int(os.environ.get('FIRST_YEAR', '2016'))
YEARS_ON = datetime.date.today().year - FIRST_YEAR
HERE = os.path.dirname(os.path.abspath(__file__))
def b64(name):
    return base64.b64encode(open(os.path.join(HERE, 'fonts', name), 'rb').read()).decode()

SANS_FACE = f"@font-face{{font-family:'Geist';src:url(data:font/woff2;base64,{b64('geist-latin.woff2')}) format('woff2');font-weight:100 900;}}"
MONO_FACE = f"@font-face{{font-family:'Geist Mono';src:url(data:font/woff2;base64,{b64('geist-mono-latin.woff2')}) format('woff2');font-weight:100 900;}}"
LICENSE = "<!-- Embeds Geist and Geist Mono, Copyright 2024 The Geist Project Authors (github.com/vercel/geist-font), SIL Open Font License 1.1 (openfontlicense.org). -->"
SANS = "'Geist', -apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Helvetica, Arial, sans-serif"
MONO = "'Geist Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

# palette
BG, PANEL, LINE, TXT, MUTED, DIM = '#09090B', '#111113', '#27272A', '#FAFAFA', '#A1A1AA', '#71717A'
CYAN, CYAN_D, INDIGO, AMBER, GREEN = '#22D3EE', '#0891B2', '#6366F1', '#FBBF24', '#34D399'

def grain(w, h):
    return f'''<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="3" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0"/></filter>'''

def aurora_defs(w, h):
    return f'<filter id="blur" filterUnits="userSpaceOnUse" x="-400" y="-400" width="{w+800}" height="{h+800}"><feGaussianBlur stdDeviation="70"/></filter>'

AURORA_CSS = '''
    .a1 { animation: d1 18s ease-in-out infinite alternate; }
    .a2 { animation: d2 22s ease-in-out infinite alternate; }
    .a3 { animation: d3 26s ease-in-out infinite alternate; }
    @keyframes d1 { to { transform: translate(-70px, 40px) scale(1.08); } }
    @keyframes d2 { to { transform: translate(60px, 30px) scale(.92); } }
    @keyframes d3 { to { transform: translate(-40px, -50px); } }
    .up { opacity: 0; animation: up .9s cubic-bezier(.16,1,.3,1) forwards; }
    @keyframes up { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
    .beam { stroke-dasharray: 160 840; animation: beam 7s linear infinite; }
    @keyframes beam { from { stroke-dashoffset: 1000; } to { stroke-dashoffset: 0; } }
'''

def frame_open(w, h, title, desc, extra_defs='', css=''):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d">
  {LICENSE}
  <title id="t">{title}</title>
  <desc id="d">{desc}</desc>
  <defs>
    <clipPath id="clip"><rect width="{w}" height="{h}" rx="20"/></clipPath>
    {grain(w, h)}
    {aurora_defs(w, h)}
    <linearGradient id="beamG" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w}" y2="0">
      <stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}"/><stop offset="1" stop-color="{INDIGO}" stop-opacity="0"/>
    </linearGradient>
    {extra_defs}
  </defs>
  <style>
    {SANS_FACE}
    {MONO_FACE}
    .sans {{ font-family: {SANS}; }}
    .mono {{ font-family: {MONO}; }}
    {AURORA_CSS}
    {css}
  </style>
  <g clip-path="url(#clip)">
    <rect width="{w}" height="{h}" fill="{BG}"/>
'''

def frame_close(w, h, beam=True):
    b = f'<path d="M24,.75 H{w-24}" pathLength="1000" class="beam" stroke="url(#beamG)" stroke-width="1.5" fill="none"/>' if beam else ''
    return f'''    <rect width="{w}" height="{h}" filter="url(#grain)" opacity=".07"/>
    {b}
  </g>
  <rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="19.5" fill="none" stroke="#FFFFFF" stroke-opacity=".09"/>
</svg>
'''

def aurora(blobs):
    s = '    <g filter="url(#blur)">\n'
    for cls, cx, cy, rx, ry, col, op in blobs:
        s += f'      <ellipse class="{cls}" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{col}" opacity="{op}"/>\n'
    return s + '    </g>\n'

# ---------------------------------------------------------------- header
def header():
    W, H = 1000, 400
    css = f'''
    .live {{ animation: live 2s ease-in-out infinite; }}
    @keyframes live {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: .35; }} }}
    .word {{ opacity: 0; animation: word 12s cubic-bezier(.16,1,.3,1) infinite; }}
    @keyframes word {{
      0%   {{ opacity: 0; transform: translateY(12px); }}
      4%   {{ opacity: 1; transform: none; }}
      22%  {{ opacity: 1; transform: none; }}
      25%  {{ opacity: 0; transform: translateY(-12px); }}
      100% {{ opacity: 0; }}
    }}
    .bar {{ transform-box: fill-box; transform-origin: 50% 100%; transform: scaleY(0); animation: bar .7s cubic-bezier(.16,1,.3,1) forwards; }}
    @keyframes bar {{ to {{ transform: scaleY(1); }} }}
    '''
    defs = f'''<linearGradient id="name" gradientUnits="userSpaceOnUse" x1="370" y1="0" x2="700" y2="0">
      <stop offset="0" stop-color="#A5F3FC"/><stop offset=".55" stop-color="{CYAN}"/><stop offset="1" stop-color="{INDIGO}"/>
    </linearGradient>
    <linearGradient id="fadeV" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{TXT}"/><stop offset="1" stop-color="#D4D4D8"/></linearGradient>
    <radialGradient id="gridMask" cx="80%" cy="20%" r="70%"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
    <mask id="gm"><rect width="{W}" height="{H}" fill="url(#gridMask)"/></mask>
    <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40,0 H0 V40" fill="none" stroke="#FFFFFF" stroke-opacity=".05"/></pattern>'''
    s = frame_open(W, H, 'PEMIDI — Software Engineer',
        "Hey, I'm PEMIDI. A software engineer building calm, reliable backends: Python and Go, distributed systems, realtime and IoT.",
        defs, css)
    s += aurora([('a1', 830, 40, 300, 170, CYAN_D, .55), ('a2', 560, -60, 260, 130, INDIGO, .45), ('a3', 1010, 330, 220, 150, CYAN, .18)])
    s += f'    <rect width="{W}" height="{H}" fill="url(#grid)" mask="url(#gm)"/>\n'

    # eyebrow pill
    s += f'''    <g class="up" style="animation-delay:.05s">
      <rect x="64" y="52" width="196" height="30" rx="15" fill="#FFFFFF" fill-opacity=".04" stroke="#FFFFFF" stroke-opacity=".12"/>
      <circle class="live" cx="82" cy="67" r="4" fill="{GREEN}"/>
      <text class="mono" x="95" y="71.5" font-size="12" letter-spacing="1.6" fill="#D4D4D8">SOFTWARE ENGINEER</text>
    </g>
'''
    # headline
    s += f'''    <text class="sans up" x="60" y="168" font-size="76" font-weight="600" letter-spacing="-3" style="animation-delay:.15s"><tspan fill="url(#fadeV)">Hey, I’m </tspan><tspan fill="url(#name)">PEMIDI</tspan><tspan fill="{CYAN}">.</tspan></text>
'''
    # rotating line: invisible prefix keeps the word in exactly the right place
    prefix = 'I build calm, reliable '
    s += f'    <text class="sans up" x="64" y="224" font-size="26" fill="{MUTED}" letter-spacing="-.4" style="animation-delay:.3s">{prefix}</text>\n'
    for i, w in enumerate(['backends.', 'APIs.', 'event pipelines.', 'realtime systems.']):
        s += f'    <g class="word" style="animation-delay:{i*3}s"><text class="sans" x="64" y="224" font-size="26" letter-spacing="-.4"><tspan fill-opacity="0">{prefix}</tspan><tspan fill="{TXT}" font-weight="500">{w}</tspan></text></g>\n'
    s += f'    <text class="sans up" x="64" y="262" font-size="19" fill="{DIM}" letter-spacing="-.2" style="animation-delay:.4s">Python &amp; Go · distributed systems · realtime · IoT</text>\n'

    # status card
    cx, cy, cw, ch = 700, 186, 236, 108
    s += f'''    <g class="up" style="animation-delay:.55s">
      <rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="14" fill="#FFFFFF" fill-opacity=".035" stroke="#FFFFFF" stroke-opacity=".1"/>
      <text class="mono" x="{cx+18}" y="{cy+26}" font-size="10.5" letter-spacing="1.4" fill="{DIM}">{'UPTIME' if 'B' in V else 'UPTIME · 30D'}</text>
      <text class="sans" x="{cx+cw-18}" y="{cy+28}" font-size="18" font-weight="600" text-anchor="end" fill="{TXT}" letter-spacing="-.4">{f'{YEARS_ON} yrs' if 'B' in V else '99.98%'}</text>
'''
    n, x0, inner = (YEARS_ON + 1 if 'B' in V else 30), cx + 18, cw - 36
    step = inner / n
    gap = 4 if 'B' in V else 2.6
    for i in range(n):
        col, op = (AMBER, 1) if ('B' not in V and i == 19) else (CYAN, .85 if i < n - 1 or 'B' not in V else 1)
        pulse = 'B' in V and i == n - 1
        s += ('      <g class="live">' if pulse else '') + f'<rect class="bar" x="{x0 + i*step:.2f}" y="{cy+42}" width="{step-gap:.2f}" height="28" rx="2" fill="{col}" fill-opacity="{op}" style="animation-delay:{.7 + i*(.06 if 'B' in V else .025):.3f}s"/>' + ('</g>' if pulse else '') + '\n'
    s += f'''      <circle class="live" cx="{cx+22}" cy="{cy+88}" r="3.5" fill="{GREEN}"/>
      <text class="mono" x="{cx+32}" y="{cy+91.5}" font-size="10.5" fill="#D4D4D8">{'still shipping' if 'B' in V else 'all systems normal'}</text>
      <text class="mono" x="{cx+cw-18}" y="{cy+91.5}" font-size="10.5" text-anchor="end" fill="{DIM}">{f'since {FIRST_YEAR}' if 'B' in V else 'p99 42ms'}</text>
    </g>
'''
    # footer row
    s += f'''    <line x1="64" y1="326" x2="936" y2="326" stroke="#FFFFFF" stroke-opacity=".08"/>
    <g class="mono up" font-size="11.5" letter-spacing="2" fill="{DIM}" style="animation-delay:.7s">
      <text x="64" y="360">BACKEND <tspan fill="#3F3F46">/</tspan> DISTRIBUTED SYSTEMS <tspan fill="#3F3F46">/</tspan> REALTIME <tspan fill="#3F3F46">/</tspan> IOT</text>
      <text x="936" y="360" text-anchor="end">{'EST. 2016' if 'A' in V else 'GITHUB.COM/PEMIDI'}</text>
    </g>
'''
    return s + frame_close(W, H)

# ---------------------------------------------------------------- about
def about():
    W, H = 1000, 470 + (29 if 'C' in V else 0)
    css = f'''
    .ln {{ opacity: 0; animation: in .5s cubic-bezier(.16,1,.3,1) forwards; }}
    @keyframes in {{ from {{ opacity: 0; transform: translateX(-6px); }} to {{ opacity: 1; transform: none; }} }}
    .k {{ fill: {CYAN}; }} .v {{ fill: #E4E4E7; }} .s {{ fill: {AMBER}; }} .m {{ fill: {DIM}; }} .p {{ fill: {GREEN}; }} .dash {{ fill: #52525B; }}
    .cursor {{ animation: blink 1.05s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    '''
    s = frame_open(W, H, 'about.yaml',
        'A terminal printing about.yaml: PEMIDI, Software Engineer focused on backend and distributed systems, writing Python and Go, with a list of superpowers.',
        '', css)
    s += aurora([('a1', 960, 470, 260, 140, CYAN_D, .28), ('a2', 760, 520, 200, 110, INDIGO, .25)])
    s += f'''    <rect width="{W}" height="44" fill="#FFFFFF" fill-opacity=".025"/>
    <line x1="0" y1="44" x2="{W}" y2="44" stroke="#FFFFFF" stroke-opacity=".07"/>
    <circle cx="26" cy="22" r="6" fill="#3F3F46"/><circle cx="46" cy="22" r="6" fill="#3F3F46"/><circle cx="66" cy="22" r="6" fill="#3F3F46"/>
    <text class="mono" x="{W/2}" y="26.5" font-size="12" text-anchor="middle" fill="{DIM}">~/pemidi — about.yaml</text>
    <g class="mono" font-size="16.5">
'''
    KX = 236
    lines = [
        (36, '<tspan class="p">→</tspan><tspan class="v"> ~ </tspan><tspan class="m">cat</tspan><tspan class="v"> about.yaml</tspan>'),
        (36, '<tspan class="m"># i build the boring parts that keep exciting products alive.</tspan>'),
        (36, f'<tspan class="k">name:</tspan><tspan class="v" x="{KX}">PEMIDI</tspan>'),
        (36, f'<tspan class="k">role:</tspan><tspan class="v" x="{KX}">Software Engineer</tspan><tspan class="m"> · </tspan><tspan class="v">backend &amp; distributed systems</tspan>'),
        (36, f'<tspan class="k">speaks:</tspan><tspan class="m" x="{KX}">[ </tspan><tspan class="s">python</tspan><tspan class="m">, </tspan><tspan class="s">go</tspan><tspan class="m"> ]</tspan><tspan class="m" x="446"># + persian &amp; english, natively-ish</tspan>'),
        *([(36, f'<tspan class="k">first_commit:</tspan><tspan class="v" x="{KX}">2016</tspan><tspan class="m">  # still here, still shipping</tspan>')] if 'C' in V else []),
        (36, f'<tspan class="k">stack:</tspan><tspan class="v" x="{KX}">drawn below as a system, not a badge wall</tspan>'),
        (36, '<tspan class="k">superpowers:</tspan>'),
        (58, '<tspan class="dash">- </tspan><tspan class="v">turning flaky systems into calm ones</tspan>'),
        (58, '<tspan class="dash">- </tspan><tspan class="v">code reviews that teach, not just block</tspan>'),
        (58, '<tspan class="dash">- </tspan><tspan class="v">unit tests before "works on my machine"</tspan>'),
        (58, '<tspan class="dash">- </tspan><tspan class="v">network-level troubleshooting when the logs go quiet</tspan>'),
        (36, f'<tspan class="k">off_duty:</tspan><tspan class="v" x="{KX}">reading</tspan><tspan class="m"> on goodreads · </tspan><tspan class="v">writing</tspan><tspan class="m"> on hashnode</tspan>'),
    ]
    off = 1 if 'C' in V else 0
    y, gaps = 88, {1: 34, 2: 34, 6 + off: 36, 11 + off: 36}
    for i, (x, body) in enumerate(lines):
        if i in gaps: y += gaps[i] - 29
        s += f'      <text class="ln" x="{x}" y="{y}" style="animation-delay:{.15 + i*.22:.2f}s">{body}</text>\n'
        y += 29
    s += f'    </g>\n    <rect class="cursor" x="36" y="{y-12}" width="9" height="18" fill="{CYAN}"/>\n'
    return s + frame_close(W, H, beam=False)

# ---------------------------------------------------------------- stack
def stack():
    W, H = 1000, 560
    css = f'''
    .t {{ font-family: {SANS}; font-size: 15px; font-weight: 600; fill: {TXT}; letter-spacing: -.2px; }}
    .s {{ font-family: {MONO}; font-size: 11.5px; fill: {DIM}; }}
    .c {{ font-family: {MONO}; font-size: 12.5px; fill: #D4D4D8; }}
    .h {{ font-family: {MONO}; font-size: 10.5px; letter-spacing: 2px; fill: #52525B; }}
    .bx {{ opacity: 0; animation: up .8s cubic-bezier(.16,1,.3,1) forwards; }}
    .flow {{ animation: flow 1.2s linear infinite; }}
    @keyframes flow {{ to {{ stroke-dashoffset: -12; }} }}
    '''
    defs = '<filter id="soft" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    s = frame_open(W, H, 'Stack — drawn as a system',
        "Architecture diagram of PEMIDI's stack. Web (Leaflet), IoT devices and WebSocket clients go through an APIMAN gateway to FastAPI, Django/DRF, Flask and Go services, which talk over a bus to RabbitMQ, Redis, PostgreSQL and MongoDB, with realtime pushes back to clients. Runs on Docker, OpenShift and Linux. Craft: unit testing, code review, network engineering, troubleshooting.",
        defs, css)
    s += aurora([('a1', 120, -40, 260, 120, CYAN_D, .3), ('a2', 980, 600, 260, 130, INDIGO, .25)])

    def box(x, y, w, h, title, sub, accent, sub2=None, delay=0):
        r = f'''    <g class="bx" style="animation-delay:{delay:.2f}s">
      <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{PANEL}" stroke="#FFFFFF" stroke-opacity=".09"/>
      <circle cx="{x+18}" cy="{y+19}" r="4" fill="{accent}"/>
      <text x="{x+30}" y="{y+24}" class="t">{title}</text>
      <text x="{x+16}" y="{y+42}" class="s">{sub}</text>
'''
        if sub2: r += f'      <text x="{x+16}" y="{y+58}" class="s">{sub2}</text>\n'
        return r + '    </g>\n'

    def chips(x, y, items):
        r = ''
        for name, col in items:
            w = round(len(name) * 7.6 + 36)
            r += f'    <rect x="{x}" y="{y}" width="{w}" height="28" rx="14" fill="#FFFFFF" fill-opacity=".03" stroke="#FFFFFF" stroke-opacity=".1"/>\n'
            r += f'    <circle cx="{x+15}" cy="{y+14}" r="3.5" fill="{col}"/>\n    <text x="{x+26}" y="{y+18.5}" class="c">{name}</text>\n'
            x += w + 8
        return r

    s += f'''    <text class="sans" x="36" y="54" font-size="24" font-weight="600" fill="{TXT}" letter-spacing="-.6">Stack</text>
    <text class="sans" x="112" y="54" font-size="15" fill="{DIM}">Not a badge wall. A system.</text>
    <g class="mono" font-size="11" fill="{DIM}">
      <circle cx="716" cy="49" r="3.5" fill="{TXT}"/><text x="726" y="53">request</text>
      <circle cx="800" cy="49" r="3.5" fill="{AMBER}"/><text x="810" y="53">event</text>
      <line x1="868" y1="49" x2="888" y2="49" stroke="#A78BFA" stroke-width="1.6" stroke-dasharray="4 3"/><text x="896" y="53">realtime</text>
    </g>
    <text x="36" y="96" class="h">CLIENTS</text>
    <text x="262" y="166" class="h">EDGE</text>
    <text x="466" y="96" class="h">SERVICES</text>
    <text x="740" y="96" class="h">DATA &amp; MESSAGING</text>
    <g fill="none" stroke="#FFFFFF" stroke-opacity=".12" stroke-width="1.3">
      <path d="M206,137 C234,137 234,227 262,227"/><path d="M206,227 L262,227"/><path d="M206,317 C234,317 234,227 262,227"/>
      <path d="M412,227 C439,227 439,131 466,131"/><path d="M412,227 C439,227 439,197 466,197"/>
      <path d="M412,227 C439,227 439,263 466,263"/><path d="M412,227 C439,227 439,329 466,329"/>
      <path d="M662,131 L740,131 M662,197 L740,197 M662,263 L740,263 M662,329 L740,329"/>
      <path d="M700,131 L700,329" stroke-opacity=".22" stroke-width="2"/>
    </g>
    <path d="M564,356 L564,384 L121,384 L121,344" fill="none" stroke="#A78BFA" stroke-opacity=".7" stroke-width="1.4" stroke-dasharray="6 6" class="flow"/>
'''
    P = {
        'A': 'M120,137 L206,137 C234,137 234,227 262,227 L412,227 C439,227 439,131 466,131 L700,131 L850,131',
        'B': 'M120,227 L412,227 C439,227 439,329 466,329 L700,329 L850,329',
        'C': 'M120,137 L206,137 C234,137 234,227 262,227 L412,227 C439,227 439,197 466,197 L700,197 L700,263 L850,263',
        'D': 'M120,317 L206,317 C234,317 234,227 262,227 L412,227 C439,227 439,263 466,263 L700,263 L700,197 L850,197',
        'E': 'M850,131 L700,131 L700,329 L560,329',
        'F': 'M564,330 L564,384 L121,384 L121,317',
    }
    for key, col, dur, begins in [('A', TXT, 5.5, [0, -2.7]), ('B', CYAN, 6, [-1, -4]), ('C', CYAN, 6.5, [-2, -5]),
                                  ('D', TXT, 6, [-3.3]), ('E', AMBER, 4.2, [0, -2.1]), ('F', '#C4B5FD', 4.8, [-1.2, -3.6])]:
        for b in begins:
            s += f'    <circle r="2.8" fill="{col}" filter="url(#soft)"><animateMotion dur="{dur}s" begin="{b}s" repeatCount="indefinite" path="{P[key]}"/></circle>\n'

    d = .1
    for t, sub, c, y in [('Web', 'leaflet maps', '#03C03C', 110), ('IoT devices', 'telemetry in', '#FF5722', 200), ('WS clients', 'websocket', '#A78BFA', 290)]:
        s += box(36, y, 170, 54, t, sub, c, delay=d); d += .07
    s += box(262, 180, 150, 94, 'APIMAN', 'api gateway', '#00BFFF', sub2='policies · quotas', delay=d); d += .07
    for (t, sub, c), y in zip([('FastAPI', 'python · async', '#009688'), ('Django · DRF', 'python · batteries', '#44B78B'),
                               ('Flask', 'python · small &amp; sharp', '#E4E4E7'), ('Go', 'go · the hot paths', '#00ADD8')], [104, 170, 236, 302]):
        s += box(466, y, 196, 54, t, sub, c, delay=d); d += .07
    for (t, sub, c), y in zip([('RabbitMQ', 'events · work queues', '#FF6600'), ('Redis', 'cache · locks · pub/sub', '#DC382D'),
                               ('PostgreSQL', 'the source of truth', '#4169E1'), ('MongoDB', 'documents · telemetry', '#47A248')], [104, 170, 236, 302]):
        s += box(740, y, 224, 54, t, sub, c, delay=d); d += .07

    s += f'''    <rect x="290" y="376" width="160" height="16" fill="{BG}"/>
    <text x="370" y="388" class="mono" font-size="10.5" letter-spacing="1.5" fill="#A78BFA" text-anchor="middle">WS:// REALTIME PUSH</text>
'''
    s += f'''    <line x1="36" y1="420" x2="964" y2="420" stroke="#FFFFFF" stroke-opacity=".07"/>
    <text x="36" y="458" class="h">RUNS ON</text>
{chips(150, 439, [('Docker', '#2496ED'), ('OpenShift', '#EE0000'), ('Linux', '#FCC624')])}
    <text x="964" y="458" class="mono" font-size="11" fill="#52525B" text-anchor="end">containers all the way down</text>
    <text x="36" y="510" class="h">CRAFT</text>
{chips(150, 491, [('unit testing', '#FFA500'), ('code review', '#32CD32'), ('network engineering', '#4A90E2'), ('troubleshooting', '#FF5722')])}
'''
    return s + frame_close(W, H, beam=False)

# ---------------------------------------------------------------- footer
def footer():
    W, H = 1000, 120
    s = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
  {LICENSE}
  <title id="t">Thanks for stopping by.</title>
  <defs>
    <linearGradient id="hl" gradientUnits="userSpaceOnUse" x1="120" y1="0" x2="880" y2="0">
      <stop offset="0" stop-color="#71717A" stop-opacity="0"/><stop offset=".5" stop-color="#71717A" stop-opacity=".6"/><stop offset="1" stop-color="#71717A" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="bm" gradientUnits="userSpaceOnUse" x1="120" y1="0" x2="880" y2="0">
      <stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}"/><stop offset="1" stop-color="{INDIGO}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    {SANS_FACE}
    {MONO_FACE}
    .beam {{ stroke-dasharray: 140 860; animation: beam 6s linear infinite; }}
    @keyframes beam {{ from {{ stroke-dashoffset: 1000; }} to {{ stroke-dashoffset: 0; }} }}
  </style>
  <line x1="120" y1="24" x2="880" y2="24" stroke="url(#hl)"/>
  <line x1="120" y1="24" x2="880" y2="24" pathLength="1000" class="beam" stroke="url(#bm)" stroke-width="1.5"/>
  <text x="500" y="72" text-anchor="middle" font-family="{SANS}" font-size="22" font-weight="600" letter-spacing="-.5" fill="#71717A">Thanks for stopping by<tspan fill="{CYAN}">.</tspan></text>
  <text x="500" y="100" text-anchor="middle" font-family="{MONO}" font-size="11.5" letter-spacing="1.6" fill="#71717A">{'2016 — 2026 · ' if 'D' in V else ''}BUILT WITH TEA, CURIOSITY &amp; A HEALTHY FEAR OF PROD</text>
</svg>
'''
    return s

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, fn in [('header', header), ('about', about), ('stack', stack), ('footer', footer)]:
        open(os.path.join(OUT, name + '.svg'), 'w').write(fn())
    print('ok')
