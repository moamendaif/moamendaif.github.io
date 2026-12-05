#!/usr/bin/env python3
"""Build the portfolio from apps.json.

    python3 build.py

Writes index.html and apps/<slug>/index.html. To add an app:
  1. put its icon (and screenshots) in assets/apps/<slug>/
  2. add an entry to "apps" in apps.json
  3. run this script
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">')


def e(text):
    return html.escape(str(text), quote=True)


def head(title, description, url, image, base):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{e(url)}">
<meta property="og:image" content="{e(image)}">
<meta name="twitter:card" content="summary">
<link rel="icon" href="{base}assets/favicon.png">
{FONTS}
<link rel="stylesheet" href="{base}assets/style.css">
</head>
<body>"""


def nav(site, base, home):
    apps_href = "#apps" if home else f"{base}#apps"
    return f"""
<header><div class="wrap nav">
  <a class="brand" href="{base}"><span class="dot"></span><span>{e(site['name'])}</span></a>
  <nav class="nav-links">
    <a href="{apps_href}">Apps</a>
    <a href="#contact">Contact</a>
  </nav>
</div></header>"""


def footer(site):
    links = "\n    ".join(f'<a href="{e(l["url"])}" target="_blank" rel="noopener">{e(l["label"])}</a>'
                           for l in site["links"])
    return f"""
<footer id="contact"><div class="wrap cta">
  <h2>Let's make something</h2>
  <a class="mail" href="mailto:{e(site['email'])}">{e(site['email'])}</a>
  <div class="links">
    {links}
  </div>
  <div class="copy">&copy; 2026 {e(site['name'])} &middot; Daif Studio</div>
</div></footer>
</body>
</html>
"""


def icon_tag(app, base, alt=""):
    cls = "icon mac" if app.get("iconStyle") == "mac" else "icon"
    return f'<img class="{cls}" src="{base}assets/apps/{e(app["slug"])}/{e(app["icon"])}" alt="{e(alt)}">'


def tags(app):
    t = "".join(f'<span class="tag">{e(p)}</span>' for p in app["platforms"])
    if app.get("status"):
        cls = "status" if app["status"] == "Coming soon" else "status ok"
        t += f'<span class="{cls}">{e(app["status"])}</span>'
    return f'<div class="tags">{t}</div>'


def build_home(site, apps):
    cards = "\n".join(f"""      <a class="card" href="apps/{e(a['slug'])}/" style="--c:{e(a['accent'])}">
        {icon_tag(a, '')}
        <h3>{e(a['name'])}</h3>
        <p>{e(a['tagline'])}</p>
        {tags(a)}
        <span class="more">View app &rarr;</span>
      </a>""" for a in apps)
    n = len(apps)
    page = head(f"{site['name']} — {site['title']}", site["bio"], site["url"] + "/",
                site["url"] + "/" + site["avatar"], "")
    page += '\n<div class="glow"></div>' + nav(site, "", True) + f"""
<main class="wrap">
  <section class="hero">
    <div class="avatar-ring"><img class="avatar" src="{e(site['avatar'])}" alt="{e(site['name'])}"></div>
    <div class="pill"><i></i><span>{e(site['title'])}</span></div>
    <h1>{e(site['name'])}</h1>
    <p class="bio">{e(site['bio'])}</p>
  </section>

  <section id="apps">
    <div class="section-head">
      <h2>Apps</h2>
      <span class="count">{n} app{'s' if n != 1 else ''}</span>
    </div>
    <div class="grid">
{cards}
    </div>
  </section>
</main>""" + footer(site)
    (ROOT / "index.html").write_text(page, encoding="utf-8")


def build_app(site, app):
    base = "../../"
    features = "\n".join(f'      <div class="feature"><b>{e(f["title"])}</b><span>{e(f["text"])}</span></div>'
                         for f in app["features"])
    wide = app.get("iconStyle") == "mac"
    if app["screenshots"]:
        shots = "\n".join(f'      <img src="{base}assets/apps/{e(app["slug"])}/{e(s)}" alt="{e(app["name"])} screenshot" loading="lazy">'
                          for s in app["screenshots"])
    else:
        shots = "\n".join(f'      <div class="ph{" wide" if wide else ""}">Screenshot</div>' for _ in range(2 if wide else 4))
    if app["links"]:
        actions = "".join(f'<a class="btn{" primary" if i == 0 else ""}" href="{e(l["url"])}" target="_blank" rel="noopener">{e(l["label"])}</a>'
                          for i, l in enumerate(app["links"]))
    else:
        actions = f'<span class="btn disabled">{e(app.get("status") or "Coming soon")}</span>'
    install = ""
    if app.get("install"):
        steps = "\n".join(f"      <li>{e(step)}</li>" for step in app["install"])
        install = f"""
  <div class="section-head"><h2>How to install</h2></div>
  <ol class="steps">
{steps}
  </ol>
"""
    url = f"{site['url']}/apps/{app['slug']}/"
    page = head(f"{app['name']} — {site['name']}", app["tagline"], url,
                f"{site['url']}/assets/apps/{app['slug']}/{app['icon']}", base)
    page = page.replace("<body>", f'<body style="--accent:{e(app["accent"])}">')
    page += '\n<div class="glow app"></div>' + nav(site, base, False) + f"""
<main class="wrap">
  <a class="back" href="{base}">&larr; All apps</a>
  <section class="app-hero">
    {icon_tag(app, base, app['name'] + ' icon')}
    <div>
      <h1>{e(app['name'])}</h1>
      <p class="tagline">{e(app['tagline'])}</p>
      <div class="actions">{actions}</div>
    </div>
  </section>

  <p class="about">{e(app['description'])}</p>

  <div class="section-head"><h2>Features</h2></div>
  <div class="features">
{features}
  </div>

  <div class="section-head"><h2>Screenshots</h2></div>
  <div class="shots{' stack' if wide and app['screenshots'] else ''}">
{shots}
  </div>
{install}
  <div class="info">
    <div><small>Platforms</small>{e(' · '.join(app['platforms']))}</div>
    <div><small>{'Version' if app.get('version') else 'Status'}</small>{e(app.get('version') or app.get('status') or 'Available')}{(' · ' + e(app['requirements'])) if app.get('requirements') else ''}</div>
    <div><small>Support</small><a href="mailto:{e(site['email'])}?subject={e(app['name'])}">{e(site['email'])}</a></div>
  </div>
</main>""" + footer(site)
    out = ROOT / "apps" / app["slug"]
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page, encoding="utf-8")


def main():
    data = json.loads((ROOT / "apps.json").read_text(encoding="utf-8"))
    site, apps = data["site"], data["apps"]
    for app in apps:
        icon = ROOT / "assets" / "apps" / app["slug"] / app["icon"]
        if not icon.exists():
            raise SystemExit(f"missing icon: {icon}")
    build_home(site, apps)
    for app in apps:
        build_app(site, app)
    print(f"built index.html + {len(apps)} app pages")


if __name__ == "__main__":
    main()
