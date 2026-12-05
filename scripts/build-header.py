"""Gera o cabeçalho animado do perfil (escuro e claro) com o texto convertido em caminhos.

Texto em <path> não depende das fontes de quem visita; a animação é só CSS dentro do SVG,
que o GitHub preserva quando exibe a imagem.

Uso (fontes OFL: Anton e Space Grotesk do Google Fonts, JetBrains Mono Medium):
    uv run --with fonttools python scripts/build-header.py Anton-Regular.ttf SpaceGrotesk.ttf \
        JetBrainsMono-Medium.ttf assets
"""

import sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ANTON, SPACE, MONO, OUT = sys.argv[1:5]

W, H = 1200, 400
anton, space, mono = TTFont(ANTON), TTFont(SPACE), TTFont(MONO)


def text_path(font, text, size, tracking=0.0):
    gs, cmap = font.getGlyphSet(), font.getBestCmap()
    scale = size / font['head'].unitsPerEm
    parts, x = [], 0.0
    for ch in text:
        name = cmap[ord(ch)]
        pen = SVGPathPen(gs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'))
        gs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x, 0)))
        parts.append(pen.getCommands())
        x += gs[name].width * scale + tracking
    return ' '.join(p for p in parts if p), x - tracking


THEMES = {
    'dark': dict(bg='#09090b', fg='#fafafa', muted='#a1a1aa', line='#27272a', amber='#fbbf24',
                 cyan='#22d3ee', red='#ef4444', blend='screen', grid='#fbbf24', glow=0.22),
    'light': dict(bg='#fafaf9', fg='#09090b', muted='#52525b', line='#e4e4e7', amber='#b45309',
                  cyan='#0891b2', red='#dc2626', blend='multiply', grid='#b45309', glow=0.14),
}

PHRASES = [
    'Senior Software Engineer · Full Stack',
    'Vue/Nuxt · React/Next · TypeScript',
    'Java/Spring · PHP/Laravel · Node.js',
    'Led ~12 engineers · 300K peak users',
]

NAME_SIZE, NAME_TRACK, NAME_BASE = 118, 6, 196
MONO_SIZE, MONO_BASE = 28, 252
SLOT, TYPE, HOLD, ERASE = 4.0, 1.3, 2.1, 0.45  # segundos por frase
CYCLE = SLOT * len(PHRASES)


def build(theme):
    t = THEMES[theme]
    name_d, name_w = text_path(anton, 'GUILHERME ESDRAS', NAME_SIZE, NAME_TRACK)
    name_x = (W - name_w) / 2
    brand_a, brand_aw = text_path(space, 'DEVELOPER', 17, 3.2)
    brand_b, _ = text_path(space, '.ESDRAS', 17, 3.2)
    status_d, status_w = text_path(mono, 'open to remote roles', 15)
    char_w = 600 / 1000 * MONO_SIZE

    pct = lambda s: f'{s / CYCLE * 100:.3f}%'
    css_phr, phrases_svg = [], []
    for i, text in enumerate(PHRASES):
        d, w = text_path(mono, text, MONO_SIZE)
        n, x0 = len(text), (W - len(text) * char_w) / 2
        start = i * SLOT
        a, b, c, e = start, start + TYPE, start + TYPE + HOLD, start + TYPE + HOLD + ERASE
        css_phr.append(f"""
      @keyframes vis{i} {{ 0%,{pct(max(a - 0.001, 0))} {{ opacity:0 }} {pct(a)},{pct(e)} {{ opacity:1 }} {pct(e + 0.001)},100% {{ opacity:0 }} }}
      @keyframes typ{i} {{
        0%,{pct(a)} {{ transform:translateX(0); animation-timing-function:steps({n}) }}
        {pct(b)},{pct(c)} {{ transform:translateX({n * char_w:.1f}px); animation-timing-function:steps({n}) }}
        {pct(e)},100% {{ transform:translateX(0) }}
      }}
      .p{i} {{ animation: vis{i} {CYCLE}s linear infinite both; {'opacity:1' if i == 0 else 'opacity:0'} }}
      .p{i} .cur {{ animation: typ{i} {CYCLE}s linear infinite both; {f'transform:translateX({n * char_w:.1f}px)' if i == 0 else ''} }}""")
        phrases_svg.append(f"""
    <g class="p{i}">
      <path transform="translate({x0:.1f} {MONO_BASE})" d="{d}" fill="{t['amber']}"/>
      <g class="cur">
        <rect x="{x0:.1f}" y="{MONO_BASE - 26}" width="{n * char_w + 4:.1f}" height="36" fill="{t['bg']}"/>
        <rect class="caret" x="{x0:.1f}" y="{MONO_BASE - 23}" width="3" height="30" fill="{t['amber']}"/>
      </g>
    </g>""")

    # Piso em perspectiva: raios até o ponto de fuga e linhas que correm na direção de quem vê.
    horizon, vx = 292, W / 2
    rays = ''.join(
        f'<line x1="{vx + k * 22:.0f}" y1="{horizon}" x2="{vx + k * 140:.0f}" y2="{H}"/>'
        for k in range(-11, 12)
    )
    floor_lines = ''.join(
        f'<line class="fl" style="animation-delay:{-i * 0.7:.1f}s" x1="0" y1="{horizon}" x2="{W}" y2="{horizon}"/>'
        for i in range(5)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
  <title id="t">Guilherme Esdras</title>
  <desc id="d">Senior Software Engineer, full stack. Vue/Nuxt, React/Next, TypeScript, Java/Spring, PHP/Laravel, Node.js.</desc>
  <style>
    .name-c {{ mix-blend-mode:{t['blend']}; animation: g2 2.5s infinite; opacity:.55 }}
    .name-r {{ mix-blend-mode:{t['blend']}; animation: g3 2.5s infinite; opacity:.55 }}
    .name {{ animation: g1 2.5s infinite; transform-box: fill-box; transform-origin: center }}
    .slice {{ animation: sl 5s steps(1) infinite }}
    .slice2 {{ animation: sl2 5s steps(1) infinite }}
    @keyframes g1 {{ 0%,6%,10%,27%,35%,52%,58%,72%,80%,100% {{ transform:none; opacity:1 }}
      7% {{ transform:skew(-.5deg,-.9deg); opacity:.8 }} 30% {{ transform:skew(.8deg,-.1deg); opacity:.8 }}
      55% {{ transform:skew(-1deg,.2deg); opacity:.8 }} 75% {{ transform:skew(.4deg,1deg); opacity:.8 }} }}
    @keyframes g2 {{ 0%,10%,27%,35%,52%,58%,72%,80%,100% {{ transform:translate(-2px,0) }}
      7% {{ transform:translate(-5px,-3px) }} 30% {{ transform:translate(-8px,-2px) }}
      55% {{ transform:translate(-7px,-1px) }} 75% {{ transform:translate(-3px,-6px) }} }}
    @keyframes g3 {{ 0%,10%,27%,35%,52%,58%,72%,80%,100% {{ transform:translate(2px,0) }}
      7% {{ transform:translate(5px,3px) }} 30% {{ transform:translate(8px,2px) }}
      55% {{ transform:translate(7px,1px) }} 75% {{ transform:translate(3px,6px) }} }}
    @keyframes sl {{ 0%,100% {{ transform:none; opacity:0 }} 31% {{ transform:translateX(18px); opacity:1 }}
      33% {{ transform:translateX(-10px); opacity:1 }} 35% {{ transform:none; opacity:0 }}
      76% {{ transform:translateX(-14px); opacity:1 }} 77.5% {{ transform:none; opacity:0 }} }}
    @keyframes sl2 {{ 0%,100% {{ transform:none; opacity:0 }} 32% {{ transform:translateX(-22px); opacity:1 }}
      34% {{ transform:none; opacity:0 }} 77% {{ transform:translateX(12px); opacity:1 }} 78% {{ transform:none; opacity:0 }} }}
    .caret {{ animation: blink 1s steps(1) infinite }}
    @keyframes blink {{ 50% {{ opacity:0 }} }}
    .fl {{ animation: run 3.5s cubic-bezier(.55,0,1,.45) infinite }}
    @keyframes run {{ 0% {{ transform:translateY(0); opacity:0 }} 15% {{ opacity:.9 }} 100% {{ transform:translateY({H - horizon}px); opacity:1 }} }}
    .dot {{ transform-box: fill-box; transform-origin: center; animation: pulse 2s ease-out infinite }}
    @keyframes pulse {{ 0% {{ transform:scale(1); opacity:.7 }} 100% {{ transform:scale(3); opacity:0 }} }}
    {''.join(css_phr)}
    @media (prefers-reduced-motion: reduce) {{
      *, *::before, *::after {{ animation: none !important }}
    }}
  </style>
  <defs>
    <path id="nm" d="{name_d}"/>
    <radialGradient id="glow" cx="88%" cy="0%" r="70%">
      <stop offset="0" stop-color="{t['amber']}" stop-opacity="{t['glow']}"/>
      <stop offset="1" stop-color="{t['amber']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/>
      <stop offset=".45" stop-color="#fff" stop-opacity=".55"/>
      <stop offset="1" stop-color="#fff" stop-opacity="1"/>
    </linearGradient>
    <mask id="floor"><rect y="{horizon}" width="{W}" height="{H - horizon}" fill="url(#fade)"/></mask>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="28"/></clipPath>
    <clipPath id="band1"><rect x="0" y="{NAME_BASE - 70}" width="{W}" height="16"/></clipPath>
    <clipPath id="band2"><rect x="0" y="{NAME_BASE - 34}" width="{W}" height="10"/></clipPath>
  </defs>

  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="{t['bg']}"/>

    <g mask="url(#floor)" stroke="{t['grid']}" stroke-opacity=".35" stroke-width="1">
      {rays}
      {floor_lines}
    </g>

    <g transform="translate(56 64)">
      <path d="{brand_a}" fill="{t['fg']}"/>
      <path transform="translate({brand_aw + 3.2:.1f} 0)" d="{brand_b}" fill="{t['amber']}"/>
    </g>
    <g transform="translate({W - 56 - status_w:.1f} 62)">
      <path d="{status_d}" fill="{t['muted']}"/>
      <circle class="dot" cx="-16" cy="-5" r="5" fill="#22c55e"/>
      <circle cx="-16" cy="-5" r="5" fill="#22c55e"/>
    </g>

    <g transform="translate({name_x:.1f} {NAME_BASE})">
      <use href="#nm" class="name-c" fill="{t['cyan']}"/>
      <use href="#nm" class="name-r" fill="{t['red']}"/>
      <use href="#nm" class="name" fill="{t['fg']}"/>
    </g>
    <g clip-path="url(#band1)"><g class="slice"><use href="#nm" transform="translate({name_x:.1f} {NAME_BASE})" fill="{t['cyan']}"/></g></g>
    <g clip-path="url(#band2)"><g class="slice2"><use href="#nm" transform="translate({name_x:.1f} {NAME_BASE})" fill="{t['fg']}"/></g></g>
    {''.join(phrases_svg)}
    <rect width="{W}" height="{H}" fill="url(#glow)"/>
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="27.5" fill="none" stroke="{t['line']}"/>
</svg>
"""


for theme in THEMES:
    with open(f'{OUT}/header-{theme}.svg', 'w') as f:
        f.write(build(theme))
