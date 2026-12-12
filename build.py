#!/usr/bin/env python3
"""Build the portfolio from apps.json.

    python3 build.py

Writes index.html and apps/<slug>/index.html. To add an app:
  1. put its icon (and screenshots) in assets/apps/<slug>/
  2. add an entry to "apps" in apps.json; if it ships on GitHub Releases,
     add "releases": "moamendaif/<Repo>" to show its download count
  3. run this script
"""
import html
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">')


ICONS = {
    "heart": '<path d="M12 20.5s-7.5-4.6-9.4-9.3C1.3 7.9 3.5 4.5 7 4.5c2 0 3.4 1.1 5 3 1.6-1.9 3-3 5-3 3.5 0 5.7 3.4 4.4 6.7-1.9 4.7-9.4 9.3-9.4 9.3z" fill="currentColor"/>',
    "instapay": '<path d="M13.5 2.5 5 13.5h6l-1.5 8 8.5-11h-6z" fill="currentColor"/>',
    "paypal": '<rect x="2.5" y="5" width="19" height="14" rx="3" fill="none" stroke="currentColor" stroke-width="2"/><path d="M2.5 9.5h19" stroke="currentColor" stroke-width="2.4"/><path d="M6 15h4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    "github": '<path d="M12 20.5s-7.5-4.6-9.4-9.3C1.3 7.9 3.5 4.5 7 4.5c2 0 3.4 1.1 5 3 1.6-1.9 3-3 5-3 3.5 0 5.7 3.4 4.4 6.7-1.9 4.7-9.4 9.3-9.4 9.3z" fill="currentColor"/>',
}


INSTALLERS = (".dmg", ".exe", ".msi", ".apk")
DOWNLOADS_JS = """<script>
(function () {
  var box = document.querySelector('.downloads[data-repo]');
  if (!box) return;
  var key = 'dl:' + box.dataset.repo;
  function show(n) {
    box.querySelector('b').textContent = n.toLocaleString('en-US');
    box.querySelector('span').textContent = n === 1 ? 'download' : 'downloads';
    box.hidden = false;
  }
  var cached = sessionStorage.getItem(key);
  if (cached !== null) { show(+cached); return; }
  fetch('https://api.github.com/repos/' + box.dataset.repo + '/releases?per_page=100')
    .then(function (r) { if (!r.ok) throw r; return r.json(); })
    .then(function (releases) {
      var n = 0;
      releases.forEach(function (rel) {
        rel.assets.forEach(function (a) {
          if (/\\.(dmg|exe|msi|apk)$/i.test(a.name)) n += a.download_count;
        });
      });
      sessionStorage.setItem(key, n);
      show(n);
    })
    .catch(function () {});
})();
</script>"""


def download_count(repo):
    """Downloads of installer files across all releases (not update files)."""
    try:
        req = urllib.request.Request(f"https://api.github.com/repos/{repo}/releases?per_page=100",
                                     headers={"Accept": "application/vnd.github+json", "User-Agent": "portfolio-build"})
        with urllib.request.urlopen(req, timeout=15) as r:
            releases = json.load(r)
        return sum(a["download_count"] for rel in releases for a in rel["assets"]
                   if a["name"].lower().endswith(INSTALLERS))
    except Exception as err:
        print(f"  ({repo}: download count not fetched: {err})")
        return None


SHOWCASE_JS = """<script>
(() => {
  const items = document.querySelectorAll(".showcase .reveal");
  const io = new IntersectionObserver(entries => {
    for (const en of entries) {
      const el = en.target;
      if (en.isIntersecting) { el.classList.add("in"); if (el.tagName === "VIDEO") el.play().catch(() => {}); }
      else if (el.tagName === "VIDEO") el.pause();
    }
  }, { threshold: 0.15 });
  items.forEach(el => io.observe(el));
})();
</script>"""


# Wait until most of a fixed-size scene is in view so the introduction
# doesn't finish while the visitor is still reading the previous section.
SCENE_JS = """<script>
(() => {
  const io = new IntersectionObserver(entries => {
    for (const en of entries) {
      const el = en.target;
      if (en.isIntersecting) el.classList.add("in");
      if (el.tagName !== "VIDEO") continue;
      const visible = en.intersectionRect.height / Math.min(en.boundingClientRect.height, window.innerHeight);
      if (visible >= 0.7) el.play().catch(() => {});
      else el.pause();
    }
  }, { threshold: Array.from({length: 21}, (_, i) => i / 20) });
  document.querySelectorAll("#showcase .reveal").forEach(el => io.observe(el));
})();
</script>"""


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
    <a class="nav-contact" href="#contact">Contact</a>
    <a class="nav-support" href="{base}support/"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS['heart']}</svg>Support</a>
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
    downloads, script = "", ""
    features = "\n".join(f'      <div class="feature"><b>{e(f["title"])}</b><span>{e(f["text"])}</span></div>'
                         for f in app["features"])
    wide = app.get("iconStyle") == "mac"
    if app["screenshots"]:
        shots = "\n".join(f'      <img src="{base}assets/apps/{e(app["slug"])}/{e(s)}" alt="{e(app["name"])} screenshot" loading="lazy">'
                          for s in app["screenshots"])
    else:
        shots = "\n".join(f'      <div class="ph{" wide" if wide else ""}">Screenshot</div>' for _ in range(2 if wide else 4))
    showcase = ""
    size = app.get("showcaseSize")
    if app.get("showcase"):
        # Full-width images and looping videos (.mp4, with a .jpg poster of the same name),
        # stacked with no gaps so they read as one continuous presentation.
        folder = f'{base}assets/apps/{e(app["slug"])}/'
        dims = f' width="{int(size[0])}" height="{int(size[1])}"' if size else ""
        items = []
        for s in app["showcase"]:
            src, alt = (s["file"], s.get("alt", "")) if isinstance(s, dict) else (s, "")
            alt = e(alt or f'{app["name"]}')
            if src.endswith(".mp4"):
                poster = src[:-4] + ".jpg"
                items.append(f'      <video class="reveal"{dims} src="{folder}{e(src)}" poster="{folder}{e(poster)}" muted loop playsinline preload="metadata" aria-label="{alt}"></video>')
            else:
                items.append(f'      <img class="reveal"{dims} src="{folder}{e(src)}" alt="{alt}" loading="lazy">')
        showcase = f"""
  <div class="section-head"><h2>A closer look</h2></div>
  <div class="showcase"{' id="showcase"' if size else ''}>
{chr(10).join(items)}
  </div>
"""
        script += "\n" + (SCENE_JS if size else SHOWCASE_JS)
    shots_section = "" if showcase and not app["screenshots"] else f"""  <div class="section-head"><h2>Screenshots</h2></div>
  <div class="shots{' stack' if wide and app['screenshots'] else ''}">
{shots}
  </div>
"""
    if app["links"]:
        actions = "".join(f'<a class="btn{" primary" if i == 0 else ""}" href="{e(l["url"])}" target="_blank" rel="noopener">{e(l["label"])}</a>'
                          for i, l in enumerate(app["links"]))
    else:
        actions = f'<span class="btn disabled">{e(app.get("status") or "Coming soon")}</span>'
    if app.get("releases"):
        n = download_count(app["releases"])
        num = f"{n:,}" if n is not None else ""
        word = "download" if n == 1 else "downloads"
        downloads = (f'\n      <div class="downloads" data-repo="{e(app["releases"])}"{"" if n is not None else " hidden"}>'
                     f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v11m0 0-4.5-4.5M12 15l4.5-4.5M5 19.5h14" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
                     f'<b>{num}</b> <span>{word}</span></div>')
        script += "\n" + DOWNLOADS_JS
    install = ""
    if app.get("install"):
        # A list of steps, or {"Mac": [...], "Windows": [...]} for apps on more than one platform.
        groups = app["install"] if isinstance(app["install"], dict) else {"": app["install"]}
        blocks = ""
        for platform, items in groups.items():
            steps = "\n".join(f"      <li>{e(step)}</li>" for step in items)
            title = f'\n  <h3 class="steps-title">{e(platform)}</h3>' if platform else ""
            last = " last" if platform == list(groups)[-1] else ""
            blocks += f"""{title}
  <ol class="steps{'' if len(groups) == 1 else ' grouped' + last}">
{steps}
  </ol>
"""
        install = f"""
  <div class="section-head"><h2>How to install</h2></div>{blocks}"""
    if guide := app.get("guide"):
        instructions = "\n".join(f"      <li>{e(step)}</li>" for step in guide["steps"])
        install += f"""
  <div class="section-head" id="how-to-use"><h2>How to use</h2></div>
  <ol class="steps grouped">
{instructions}
  </ol>
  <p class="about"><a class="btn" href="{e(guide['url'])}">Install guide, shortcuts &amp; FAQ ↗</a></p>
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
      <div class="actions">{actions}</div>{downloads}
    </div>
  </section>

  <p class="about"{' style="margin-bottom:40px"' if size else ''}>{e(app['description'])}</p>
{showcase}
  <div class="section-head"><h2>Features</h2></div>
  <div class="features">
{features}
  </div>

{shots_section}{install}
  <div class="info">
    <div><small>Platforms</small>{e(' · '.join(app['platforms']))}</div>
    <div><small>{'Version' if app.get('version') else 'Status'}</small>{e(app.get('version') or app.get('status') or 'Available')}{(' · ' + e(app['requirements'])) if app.get('requirements') else ''}</div>
    <div><small>Support</small><a href="mailto:{e(site['email'])}?subject={e(app['name'])}">{e(site['email'])}</a></div>
  </div>
</main>""" + script + footer(site)
    out = ROOT / "apps" / app["slug"]
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page, encoding="utf-8")


def build_support(site, support):
    base = "../"

    def method(m):
        handle = ""
        if m.get("handle"):
            handle = (f'<div class="handle"><code>{e(m["handle"])}</code>'
                      f'<button type="button" class="copy-btn" data-copy="{e(m["handle"])}">Copy</button></div>')
        if m.get("url"):
            action = f'<a class="btn primary" href="{e(m["url"])}" target="_blank" rel="noopener">{e(m["button"])}</a>'
        elif not handle:
            action = '<span class="btn disabled">Coming soon</span>'
        else:
            action = ""
        return f"""      <article class="pay" style="--c:{e(m['accent'])}">
        <div class="pay-top">
          <span class="pay-icon"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[m['id']]}</svg></span>
          <span class="tag">{e(m['region'])}</span>
        </div>
        <h3>{e(m['name'])}</h3>
        <p>{e(m['text'])}</p>
        {handle}
        <div class="pay-action">{action}</div>
      </article>"""

    def items(rows, cls):
        return "\n".join(f'      <div class="{cls}"><b>{e(r["title"])}</b><span>{e(r["text"])}</span></div>' for r in rows)

    methods = "\n".join(method(m) for m in support["methods"])
    page = head(f"{support['title']} — {site['name']}", support["intro"], f"{site['url']}/support/",
                f"{site['url']}/{site['avatar']}", base)
    page += '\n<div class="glow support"></div>' + nav(site, base, False) + f"""
<main class="wrap">
  <section class="support-hero">
    <span class="heart"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS['heart']}</svg></span>
    <h1>{e(support['title'])}</h1>
    <p class="bio">{e(support['intro'])}</p>
  </section>

  <div class="pay-grid">
{methods}
  </div>

  <div class="section-head"><h2>Where it goes</h2></div>
  <div class="features">
{items(support['uses'], 'feature')}
  </div>

  <div class="section-head"><h2>Free ways to help</h2></div>
  <div class="features free">
{items(support['free'], 'feature')}
  </div>

  <p class="thanks">Thank you for being part of this. &mdash; {e(site['name'])}</p>
</main>
<script>
document.querySelectorAll('.copy-btn').forEach(function (b) {{
  b.addEventListener('click', function () {{
    navigator.clipboard.writeText(b.dataset.copy).then(function () {{
      b.textContent = 'Copied';
      setTimeout(function () {{ b.textContent = 'Copy'; }}, 1600);
    }});
  }});
}});
</script>""" + footer(site)
    out = ROOT / "support"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(page, encoding="utf-8")


def build_privacy(site, apps, policy):
    """privacy/<slug>/ — one bilingual (English + Arabic) privacy policy per app."""
    base = "../../"
    # "appSlug" when the policy's URL differs from the app page (Mushaf Mujawwad's page is still musahf-tajweed).
    app = next((a for a in apps if a["slug"] == policy.get("appSlug", policy["slug"])), None)

    def part(lang, updated):
        rows = "\n".join(f'      <div class="policy-item"><h3>{e(s["title"])}</h3><p>{e(s["text"])}</p></div>'
                         for s in policy[lang]["sections"])
        label = "Last updated" if lang == "en" else "آخر تحديث"
        contact = "Questions?" if lang == "en" else "لديك سؤال؟"
        rtl = ' dir="rtl"' if lang == "ar" else ""
        return f"""  <section class="policy" lang="{lang}"{rtl}>
    <p class="policy-summary">{e(policy[lang]['summary'])}</p>
    <div class="policy-list">
{rows}
      <div class="policy-item"><h3>{contact}</h3><p><a href="mailto:{e(policy['email'])}">{e(policy['email'])}</a></p></div>
    </div>
    <p class="policy-date">{label}: {e(updated)}</p>
  </section>"""

    title = f"{policy['app']} Privacy Policy"
    style = f' style="--accent:{e(app["accent"])}"' if app else ""
    icon = icon_tag(app, base) if app else ""
    page = head(f"{title} — {site['name']}", policy["en"]["summary"], f"{site['url']}/privacy/{policy['slug']}/",
                f"{site['url']}/{site['avatar']}", base)
    page = page.replace("<body>", f'<link href="https://fonts.googleapis.com/css2?family=Readex+Pro:wght@400;600;700&display=swap" rel="stylesheet">\n<body{style}>')
    page += '\n<div class="glow app"></div>' + nav(site, base, False) + f"""
<main class="wrap">
  <section class="policy-hero">
    {icon}
    <h1>Privacy Policy</h1>
    <p class="tagline">{e(policy['app'])} · <span lang="ar">سياسة الخصوصية — {e(policy['appAr'])}</span></p>
    <div class="lang-switch"><a href="#en">English</a><a href="#ar" lang="ar">العربية</a></div>
  </section>
<div id="en"></div>
{part('en', policy['updated'])}
<div id="ar"></div>
{part('ar', policy['updatedAr'])}
</main>""" + footer(site)
    out = ROOT / "privacy" / policy["slug"]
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
    if data.get("support"):
        build_support(site, data["support"])
    for policy in data.get("privacy", []):
        build_privacy(site, apps, policy)
    print(f"built index.html + {len(apps)} app pages" + (" + support page" if data.get("support") else ""))


if __name__ == "__main__":
    main()
