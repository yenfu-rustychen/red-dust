"""Draws readme/banner.svg, the README's animated header, from the game's own pictures.

Run from the repo's top folder:  python readme/make_banner.py   (FF=path/to/ffmpeg if it is not on the PATH)

The site's header picture (mars-crash-hero.jpg) and the mission patch (mars-crash-logo.png, shrunk to 240 px by
ffmpeg) are written into the SVG as data URLs, because GitHub shows an SVG as an image and an image cannot load
other files. Everything that moves is CSS inside the SVG: the slow pan, the blowing dust, the patch, the button's
pulse. Fonts are the reader's own (an image cannot load web fonts), so the stacks start with the site's fonts.
"""
import base64, os, random, subprocess

FF = os.environ.get("FF", "ffmpeg")
W, H = 1280, 520

hero = base64.b64encode(open("mars-crash-hero.jpg", "rb").read()).decode()
patch = subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-i", "mars-crash-logo.png",
                        "-vf", "scale=240:240:flags=lanczos", "-c:v", "libwebp", "-quality", "85", "-f", "webp", "-"],
                       capture_output=True, check=True).stdout
patch = base64.b64encode(patch).decode()

MONO = "'IBM Plex Mono','SF Mono','Cascadia Mono',Consolas,Menlo,'DejaVu Sans Mono','Courier New',monospace"
SANS = "Inter,system-ui,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"

# the dust: specks that blow left to right across the whole banner, each on one of six drift paths
random.seed(561)
DRIFTS = [(160, -10), (220, 12), (260, -24), (190, 26), (300, 6), (140, -30)]
specks = []
for _ in range(80):
    x, y = random.uniform(-60, W), random.uniform(0, H)
    r = random.choice([0.7, 0.9, 1.1, 1.4, 1.8, 2.3])
    op = round(random.uniform(0.18, 0.65), 2)
    k = random.randrange(len(DRIFTS))
    dur = round(random.uniform(8, 20), 1)
    delay = round(-random.uniform(0, dur), 1)
    specks.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill-opacity="{op}" '
                  f'style="animation:d{k} {dur}s linear {delay}s infinite"/>')

drift_css = "".join(
    f"@keyframes d{k}{{0%{{transform:translate(0,0);opacity:0}}15%{{opacity:1}}85%{{opacity:1}}"
    f"100%{{transform:translate({dx}px,{dy}px);opacity:0}}}}"
    for k, (dx, dy) in enumerate(DRIFTS))

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="RED DUST, a browser game. You are the one they left behind, and everything on this planet is trying to kill you slowly.">
<style>
.pan{{animation:pan 28s ease-in-out infinite alternate}}
@keyframes pan{{from{{transform:translate(0,0) scale(1)}}to{{transform:translate(-46px,-8px) scale(1.04)}}}}
.haze{{animation:haze 26s linear infinite}}
.haze.b{{animation-duration:38s;animation-delay:-19s}}
@keyframes haze{{from{{transform:translateX(-700px)}}to{{transform:translateX(1500px)}}}}
.dust circle{{fill:#ffd9b0}}
{drift_css}
.patch{{transform-box:fill-box;transform-origin:center;animation:bob 7s ease-in-out infinite}}
@keyframes bob{{0%,100%{{transform:translateY(0) rotate(-2deg)}}50%{{transform:translateY(-6px) rotate(2deg)}}}}
.glow{{animation:glow 4.5s ease-in-out infinite}}
@keyframes glow{{0%,100%{{opacity:.55}}50%{{opacity:.95}}}}
.ring{{transform-box:fill-box;transform-origin:center;animation:ring 2.6s ease-out infinite}}
@keyframes ring{{0%{{transform:scale(1);opacity:.7}}100%{{transform:scale(1.18,1.6);opacity:0}}}}
.blink{{animation:blink 1.6s steps(2,start) infinite}}
@keyframes blink{{to{{visibility:hidden}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  <linearGradient id="side" x1="0" x2="1">
    <stop offset="0" stop-color="#0a0503"/><stop offset=".26" stop-color="#0a0503"/><stop offset=".38" stop-color="#0a0503" stop-opacity=".9"/>
    <stop offset=".62" stop-color="#0a0503" stop-opacity=".35"/><stop offset="1" stop-color="#0a0503" stop-opacity=".05"/>
  </linearGradient>
  <linearGradient id="foot" x1="0" y1="0" x2="0" y2="1">
    <stop offset=".55" stop-color="#0a0503" stop-opacity="0"/><stop offset="1" stop-color="#0a0503" stop-opacity=".9"/>
  </linearGradient>
  <radialGradient id="puff"><stop offset="0" stop-color="#ffb070" stop-opacity=".16"/><stop offset="1" stop-color="#ffb070" stop-opacity="0"/></radialGradient>
  <linearGradient id="title" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffb06a"/><stop offset="1" stop-color="#ff6a2c"/></linearGradient>
  <filter id="blur" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
</defs>
<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="#0a0503"/>
  <g class="pan"><image href="data:image/jpeg;base64,{hero}" x="220" y="-20" width="1110" height="555" preserveAspectRatio="xMidYMid slice"/></g>
  <rect width="{W}" height="{H}" fill="url(#side)"/>
  <rect width="{W}" height="{H}" fill="url(#foot)"/>
  <ellipse class="haze" cx="0" cy="330" rx="520" ry="120" fill="url(#puff)"/>
  <ellipse class="haze b" cx="0" cy="190" rx="420" ry="90" fill="url(#puff)"/>
  <g class="dust">{"".join(specks)}</g>

  <image class="patch" href="data:image/webp;base64,{patch}" x="70" y="132" width="150" height="150"/>
  <text x="250" y="178" font-family="{MONO}" font-weight="600" font-size="16" letter-spacing="5" fill="#ff8a3c">A BROWSER GAME</text>
  <text class="glow" x="244" y="268" font-family="{MONO}" font-weight="700" font-size="92" letter-spacing="9" fill="#ff5a2c" filter="url(#blur)">RED DUST</text>
  <text x="244" y="268" font-family="{MONO}" font-weight="700" font-size="92" letter-spacing="9" fill="url(#title)">RED DUST</text>

  <text font-family="{SANS}" font-size="25" fill="#ecd9c8">
    <tspan x="72" y="350">You are the one they left behind, and everything</tspan>
    <tspan x="72" y="384">on this planet is trying to kill you slowly.</tspan>
  </text>

  <rect class="ring" x="72" y="420" width="316" height="50" rx="7" fill="none" stroke="#ff8a3c" stroke-width="1.5"/>
  <rect x="72" y="420" width="316" height="50" rx="7" fill="#ff8a3c" fill-opacity=".16" stroke="#ff8a3c" stroke-width="1.5"/>
  <text x="230" y="451" text-anchor="middle" font-family="{MONO}" font-weight="600" font-size="15" letter-spacing="3" fill="#ffc08f">&#9654;  PLAY IN YOUR BROWSER</text>

  <circle class="blink" cx="836" cy="490" r="4" fill="#ff5030"/>
  <text x="850" y="495" font-family="{MONO}" font-size="12" letter-spacing="3" fill="#e8d3c4" fill-opacity=".8">12 CHAPTERS &#183; 561 SOLS &#183; ONE HTML PAGE</text>
</g>
</svg>
"""
open("readme/banner.svg", "w", encoding="utf-8", newline="\n").write(svg)
print("readme/banner.svg", len(svg.encode()), "bytes")
