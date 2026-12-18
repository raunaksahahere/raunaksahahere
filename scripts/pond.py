#!/usr/bin/env python3
"""Composes assets/pond.svg: an animated pond with the day's koi (koi/koi.gif) swimming in it."""
import base64, math, random

W, H = 1000, 340
KOI = 300                                  # koi sprite is drawn at KOI x KOI px (smaller = smaller koi)
rnd = random.Random(7)
gif = base64.b64encode(open("koi/koi.gif", "rb").read()).decode()


def pad(cx, cy, r, rot, fill="#2f8f4e", dark="#1f6b39", dur=6.0, delay=0.0):
    a = math.radians(24)
    x1, y1, x2, y2 = r * math.cos(a), r * math.sin(a), r * math.cos(-a), r * math.sin(-a)
    veins = "".join(
        f'<line x1="0" y1="0" x2="{r*.92*math.cos(t):.1f}" y2="{r*.92*math.sin(t):.1f}"/>'
        for t in [math.radians(v) for v in range(50, 320, 45)])
    return (f'<g transform="translate({cx} {cy}) rotate({rot})">'
            f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 2.5;0 0" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/>'
            f'<path d="M0,0 L{x1:.1f},{y1:.1f} A{r},{r} 0 1 1 {x2:.1f},{-y2*-1:.1f} Z" fill="{fill}" stroke="{dark}" stroke-width="2"/>'
            f'<path d="M0,0 L{x1*.55:.1f},{y1*.55:.1f} A{r*.55:.1f},{r*.55:.1f} 0 1 1 {x2*.55:.1f},{y2*.55:.1f} Z" fill="#fff" opacity=".08"/>'
            f'<g stroke="{dark}" stroke-width="1" opacity=".55">{veins}</g></g></g>')


def lotus(cx, cy, s=1.0, petal="#ffb3cc", tip="#ff7fa8", dur=5.0):
    ps = ""
    for k in range(10):
        ps += (f'<ellipse cx="0" cy="-15" rx="6" ry="15" fill="{petal if k % 2 else tip}" '
               f'stroke="#fff" stroke-opacity=".5" stroke-width=".8" transform="rotate({k*36})"/>')
    return (f'<g transform="translate({cx} {cy}) scale({s})"><g>'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -2;0 0" dur="{dur}s" repeatCount="indefinite"/>'
            f'{ps}<circle r="6" fill="#FFD400" stroke="#d9a900" stroke-width="1.5"/></g></g>')


def ripple(cx, cy, dur, delay, rx=46):
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="3" ry="1.4" fill="none" stroke="#e8fbff" stroke-width="1.6" opacity="0">'
            f'<animate attributeName="rx" values="3;{rx}" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/>'
            f'<animate attributeName="ry" values="1.4;{rx*.42:.0f}" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;.55;0" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/></ellipse>')


def rock(cx, cy, rx, ry):
    g = rnd.choice(["#6b6f73", "#7c7f82", "#5a5e62", "#8a8a86"])
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{g}" stroke="#2c2f31" stroke-width="2"/>'
            f'<ellipse cx="{cx-rx*.25:.0f}" cy="{cy-ry*.35:.0f}" rx="{rx*.5:.0f}" ry="{ry*.3:.0f}" fill="#fff" opacity=".18"/>')


def reeds(x, base, n, lean):
    out = []
    for i in range(n):
        bx = x + i * 11 + rnd.randint(-3, 3); h = rnd.randint(70, 130); tx = bx + lean * h * .25 + rnd.randint(-8, 8)
        out.append(f'<path d="M{bx},{base} Q{bx+lean*8},{base-h*.6:.0f} {tx:.0f},{base-h}" fill="none" stroke="#3f7a3a" stroke-width="3" stroke-linecap="round">'
                   f'<animateTransform attributeName="transform" type="rotate" values="0 {bx} {base};{lean*1.6} {bx} {base};0 {bx} {base}" dur="{4+i%3}s" repeatCount="indefinite"/></path>')
        if i % 2 == 0:
            out.append(f'<ellipse cx="{tx:.0f}" cy="{base-h+10}" rx="4.5" ry="13" fill="#6b3f1d" stroke="#3a210e" stroke-width="1.5"/>')
    return "".join(out)


stones = "".join(rock(x, 330 + rnd.randint(-3, 6), rnd.randint(22, 38), rnd.randint(12, 18)) for x in range(10, 1000, 46))
stones += "".join(rock(rnd.randint(-5, 15), y, rnd.randint(18, 28), rnd.randint(14, 20)) for y in range(40, 330, 50))
stones += "".join(rock(rnd.randint(985, 1005), y, rnd.randint(18, 28), rnd.randint(14, 20)) for y in range(25, 330, 50))
rays = "".join(
    f'<polygon points="{x},0 {x+60},0 {x+60-150},340 {x-150},340" fill="url(#ray)">'
    f'<animate attributeName="opacity" values=".05;.22;.05" dur="{7+i}s" begin="-{i*2}s" repeatCount="indefinite"/></polygon>'
    for i, x in enumerate([120, 330, 560, 760, 900]))
ripples = "".join([ripple(210, 120, 5.5, 0), ripple(790, 250, 6.5, 2, 52), ripple(640, 90, 7, 4, 38),
                   ripple(150, 260, 6, 3, 40), ripple(860, 110, 5, 1, 34)])
sparkles = "".join(
    f'<circle cx="{rnd.randint(60,940)}" cy="{rnd.randint(30,300)}" r="1.8" fill="#fff">'
    f'<animate attributeName="opacity" values="0;.9;0" dur="{2+rnd.random()*3:.1f}s" begin="{rnd.random()*4:.1f}s" repeatCount="indefinite"/></circle>'
    for _ in range(26))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
<clipPath id="c"><rect width="{W}" height="{H}" rx="20"/></clipPath>
<linearGradient id="w" x1="0" y1="0" x2="0.4" y2="1"><stop offset="0" stop-color="#1b8a8f"/><stop offset=".5" stop-color="#0f5e78"/><stop offset="1" stop-color="#0a3552"/></linearGradient>
<radialGradient id="g" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#7fe3e0" stop-opacity=".35"/><stop offset="1" stop-color="#7fe3e0" stop-opacity="0"/></radialGradient>
<linearGradient id="ray" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff9c4" stop-opacity=".5"/><stop offset="1" stop-color="#fff9c4" stop-opacity="0"/></linearGradient>
<filter id="n" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.012 0.03" numOctaves="3" seed="4"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .45 -.12"/></filter>
</defs>
<g clip-path="url(#c)">
<rect width="{W}" height="{H}" fill="url(#w)"/>
<rect width="{W}" height="{H}" filter="url(#n)" opacity=".5"/>
<ellipse cx="500" cy="170" rx="360" ry="150" fill="url(#g)"/>
{rays}
{ripples}
<g>{reeds(18, 336, 6, 1)}</g><g>{reeds(905, 336, 6, -1)}</g>
{pad(120, 90, 34, 20)}{pad(165, 128, 24, 190, dur=7)}{lotus(122, 88)}
{pad(870, 255, 38, 200, dur=5.5)}{pad(820, 292, 26, 80, dur=7.5)}{lotus(872, 253, 1.1, "#fff0b0", "#ffd400")}
{pad(930, 120, 22, 10, dur=6.5)}{pad(70, 250, 28, 120, dur=8)}
<image x="{(W-KOI)/2:.0f}" y="{(H-KOI)/2:.0f}" width="{KOI}" height="{KOI}" href="data:image/gif;base64,{gif}"/>
{sparkles}
{stones}
</g>
<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="19" fill="none" stroke="#FFD400" stroke-width="3"/>
</svg>'''
open("assets/pond.svg", "w").write(svg)
print("pond.svg", len(svg) // 1024, "KB")
