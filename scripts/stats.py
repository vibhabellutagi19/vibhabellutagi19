"""Draw assets/stats-{dark,light}.svg from public data. Standard library only."""
import collections, json, os, re, urllib.request
from html import escape

USER = "vibhabellutagi19"
SITE = "https://buildwithvibs.in"

def get(url, token=None):
    headers = {"User-Agent": "profile-stats"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return r.read().decode()

repos = json.loads(get(f"https://api.github.com/users/{USER}/repos?per_page=100", os.environ.get("GITHUB_TOKEN")))
own = [r for r in repos if not r["fork"]]
sitemap = get(f"{SITE}/sitemap.xml")
posts = len([s for s in re.findall(r"/blog/([^/<]+)/</loc>", sitemap) if s != "tags"])
notes = len([s for s in re.findall(r"/notes/([^/<]+)/</loc>", sitemap) if s not in ("tags", "cohort")])
if not (own and posts and notes):
    raise SystemExit("A source returned nothing; keeping the old cards.")

langs = collections.Counter(r["language"] for r in own if r["language"] not in (None, "HTML")).most_common()
if len(langs) > 5:
    langs = langs[:4] + [("Other", sum(n for _, n in langs[4:]))]
total = sum(n for _, n in langs)

THEMES = {
    "dark": dict(bg="#0d1117", card="#161b22", line="#30363d", ink="#e6edf3", mute="#8b949e",
                 tiles=["#d98c52", "#b8c4d1", "#f2c14e"],
                 bars=["#58a6ff", "#f2c14e", "#d98c52", "#3fb950", "#8b949e"]),
    "light": dict(bg="#ffffff", card="#f6f8fa", line="#d0d7de", ink="#1f2328", mute="#59636e",
                  tiles=["#a65a24", "#5f6f82", "#9a6b00"],
                  bars=["#0969da", "#bf8700", "#a65a24", "#1a7f37", "#6e7781"]),
}
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

tiles = [(notes, "wiki notes"), (posts, "blog posts"), (len(own), "public repos")]
summary = ", ".join(f"{n} {label}" for n, label in tiles)

for name, t in THEMES.items():
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="270" viewBox="0 0 900 270" role="img" aria-label="{summary}">'
         f'<rect x=".5" y=".5" width="899" height="269" rx="14" fill="{t["bg"]}" stroke="{t["line"]}"/>']
    for i, ((n, label), colour) in enumerate(zip(tiles, t["tiles"])):
        x = 40 + i * 280
        o.append(f'<rect x="{x}" y="30" width="260" height="105" rx="10" fill="{t["card"]}"/>'
                 f'<text x="{x+20}" y="87" font-family="{SANS}" font-size="46" font-weight="700" fill="{colour}">{n}</text>'
                 f'<text x="{x+20}" y="117" font-family="{MONO}" font-size="17" fill="{t["mute"]}">{label}</text>')
    o.append(f'<text x="40" y="171" font-family="{MONO}" font-size="16" fill="{t["mute"]}">primary language of my public repos (HTML excluded)</text>')
    x, legend = 40.0, 40
    for (lang, n), colour in zip(langs, t["bars"]):
        w = 820 * n / total
        o.append(f'<rect x="{x:.1f}" y="188" width="{max(w-3, 1):.1f}" height="16" rx="3" fill="{colour}"/>'
                 f'<circle cx="{legend+6}" cy="236" r="6" fill="{colour}"/>'
                 f'<text x="{legend+18}" y="242" font-family="{SANS}" font-size="17" fill="{t["ink"]}">{escape(lang)} <tspan fill="{t["mute"]}">{n}</tspan></text>')
        x += w
        legend += 164
    with open(f"assets/stats-{name}.svg", "w") as f:
        f.write("".join(o) + "</svg>\n")
print(summary, dict(langs))
