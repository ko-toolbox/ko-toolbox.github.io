#!/usr/bin/env python3
"""Build the ko-toolbox site (English at /, French at /fr/) from the plugin manifest.

Usage: python3 build.py [path/to/koreader-plugins]
Default source: ../koreader-plugins (manifest.json, categories.json, images/).
Writes index.html, fr/index.html, sitemap.xml, robots.txt and assets/screens/ here.
Screenshots are converted with ImageMagick (`magick`) when it is available.
"""

from __future__ import annotations

import html
import json
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT.parent / "koreader-plugins"

SITE = "https://ko-toolbox.github.io"
ORG = "ko-toolbox"
INDEX_REPO = "ko-toolbox/koreader-plugins"
INDEX_BRANCH = "master"

# Plugin id -> screenshot file in koreader-plugins/images/.
SCREENS = {
    "sudokukiller": "killer-sudoku.png",
    "chess": "chess.png",
    "bridges": "bridges.png",
    "anagram": "anagram.png",
    "galaxies": "galaxies.png",
    "2048": "2048.png",
    "boggle": "boggle.png",
    "futoshiki": "futoshiki.png",
    "cave": "cave.png",
    "arrowsudoku": "arrow-sudoku.png",
    "binairo": "binairo.png",
    "fillomino": "fillomino.png",
    "fifteen": "fifteen-puzzle.png",
    "betweenlines": "between-lines-sudoku.png",
}

CATEGORY_FR = {
    "logic": "Casse-têtes logiques",
    "sudoku": "Sudoku",
    "words": "Jeux de mots",
    "board": "Jeux de plateau",
    "cards": "Cartes et dés",
    "classic": "Casse-têtes classiques",
    "party": "Jeux de groupe",
    "duo": "À deux liseuses",
    "tools": "Utilitaires",
}

T = {
    "en": {
        "lang": "en",
        "path": "/",
        "title": "ko-toolbox — Games and tools for KOReader",
        "meta": "{n} free plugins for KOReader e-readers: logic puzzles, sudoku, word and board "
                "games, and everyday tools. Designed for e-ink, tested on Kobo.",
        "skip": "Skip to the catalogue",
        "nav_catalogue": "Catalogue",
        "nav_install": "Install",
        "switch_label": "Français",
        "switch_href": "/fr/",
        "eyebrow": "Plugins for KOReader",
        "h1": "{games} games and {tools} tools for your e‑reader",
        "lede": "Free, open-source plugins designed for e-ink: logic puzzles, sudoku, word games, "
                "board games for one or two readers, and small tools for everyday reading.",
        "cta_primary": "Get the Plugin Manager",
        "cta_secondary": "Browse the catalogue",
        "cta_note": "Install it once, then add and update everything from your reader.",
        "stat_plugins": "plugins",
        "stat_categories": "categories",
        "stat_languages": "languages",
        "stat_languages_list": "EN · FR · ES · DE",
        "why_h": "Made for e-ink",
        "why": [
            ("Sharp on paper-like screens",
             "High contrast, no animation, layouts checked at 212 dpi so the screen refreshes cleanly."),
            ("Light on old hardware",
             "Built for a Kobo Aura with 256 MB of RAM: nothing heavy at start-up, no lag between moves."),
            ("Fair puzzles",
             "Every logic puzzle has a single solution you can reach by reasoning. No guessing, ever."),
            ("Quiet",
             "Games run offline. No account, no ads, no tracking."),
        ],
        "shots_h": "On the screen",
        "shots_note": "Screenshots taken on a Kobo, at the device's real resolution.",
        "install_h": "Install",
        "install_steps": [
            ("Download the Plugin Manager",
             "Get <a href=\"{pm}\"><code>pluginmanager.koplugin.zip</code></a>."),
            ("Copy it to your reader",
             "Unzip it into the <code>plugins/</code> folder of KOReader: <code>.adds/koreader/plugins/</code> on a Kobo."),
            ("Restart KOReader",
             "Open <strong>Tools → Plugin Manager</strong>, then <strong>Plugin list</strong> to pick what you want, "
             "or <strong>Install everything</strong>."),
        ],
        "install_alt": "Prefer to do it by hand? Each plugin below has its own zip, and "
                       "<a href=\"{full}\">one archive holds all the games</a>.",
        "devices": "Tested on Kobo. Kindle, PocketBook and Android run KOReader too, but are not tested yet.",
        "catalogue_h": "Catalogue",
        "search_label": "Search the catalogue",
        "search_placeholder": "Search: sudoku, chess, words…",
        "filter_all": "All",
        "count": "{n} plugins",
        "empty": "No plugin matches this search.",
        "download": "Download",
        "source": "Source",
        "version": "v{v}",
        "footer_independent": "ko-toolbox is an independent project, not affiliated with the "
                              "<a href=\"https://koreader.rocks/\">KOReader</a> project.",
        "footer_license": "Plugins released under the GPL-3.0 license.",
        "footer_github": "ko-toolbox on GitHub",
        "footer_issues": "Report a problem",
        "updated": "Catalogue updated on {d}.",
    },
    "fr": {
        "lang": "fr",
        "path": "/fr/",
        "title": "ko-toolbox — Jeux et outils pour KOReader",
        "meta": "{n} plugins gratuits pour les liseuses sous KOReader : casse-têtes logiques, sudoku, "
                "jeux de mots et de plateau, outils du quotidien. Pensés pour l'encre électronique, testés sur Kobo.",
        "skip": "Aller au catalogue",
        "nav_catalogue": "Catalogue",
        "nav_install": "Installation",
        "switch_label": "English",
        "switch_href": "/",
        "eyebrow": "Plugins pour KOReader",
        "h1": "{games} jeux et {tools} outils pour votre liseuse",
        "lede": "Des plugins gratuits et libres, pensés pour l'encre électronique : casse-têtes logiques, "
                "sudoku, jeux de mots, jeux de plateau à une ou deux liseuses, et petits outils pour la lecture de tous les jours.",
        "cta_primary": "Installer le Plugin Manager",
        "cta_secondary": "Parcourir le catalogue",
        "cta_note": "Installez-le une fois, puis ajoutez et mettez tout à jour depuis la liseuse.",
        "stat_plugins": "plugins",
        "stat_categories": "catégories",
        "stat_languages": "langues",
        "stat_languages_list": "EN · FR · ES · DE",
        "why_h": "Pensés pour l'encre électronique",
        "why": [
            ("Nets sur écran papier",
             "Contraste élevé, aucune animation, mises en page vérifiées à 212 dpi pour un rafraîchissement propre."),
            ("Légers, même sur une vieille liseuse",
             "Conçus pour une Kobo Aura et ses 256 Mo de mémoire : rien de lourd au démarrage, pas d'attente entre deux coups."),
            ("Des grilles honnêtes",
             "Chaque casse-tête logique a une solution unique, atteignable par le raisonnement. Jamais de hasard."),
            ("Discrets",
             "Les jeux fonctionnent hors ligne. Pas de compte, pas de publicité, pas de pistage."),
        ],
        "shots_h": "À l'écran",
        "shots_note": "Captures faites sur une Kobo, à la résolution réelle de l'appareil.",
        "install_h": "Installation",
        "install_steps": [
            ("Téléchargez le Plugin Manager",
             "Récupérez <a href=\"{pm}\"><code>pluginmanager.koplugin.zip</code></a>."),
            ("Copiez-le sur la liseuse",
             "Décompressez-le dans le dossier <code>plugins/</code> de KOReader : <code>.adds/koreader/plugins/</code> sur une Kobo."),
            ("Redémarrez KOReader",
             "Ouvrez <strong>Outils → Plugin Manager</strong>, puis <strong>Liste des plugins</strong> pour choisir, "
             "ou <strong>Tout installer</strong>."),
        ],
        "install_alt": "Vous préférez à la main ? Chaque plugin ci-dessous a son propre zip, et "
                       "<a href=\"{full}\">une archive réunit tous les jeux</a>.",
        "devices": "Testé sur Kobo. Kindle, PocketBook et Android font aussi tourner KOReader, mais ne sont pas encore testés.",
        "catalogue_h": "Catalogue",
        "search_label": "Rechercher dans le catalogue",
        "search_placeholder": "Rechercher : sudoku, échecs, mots…",
        "filter_all": "Tous",
        "count": "{n} plugins",
        "empty": "Aucun plugin ne correspond à cette recherche.",
        "download": "Télécharger",
        "source": "Code",
        "version": "v{v}",
        "footer_independent": "ko-toolbox est un projet indépendant, sans lien avec le projet "
                              "<a href=\"https://koreader.rocks/\">KOReader</a>.",
        "footer_license": "Plugins publiés sous licence GPL-3.0.",
        "footer_github": "ko-toolbox sur GitHub",
        "footer_issues": "Signaler un problème",
        "updated": "Catalogue mis à jour le {d}.",
    },
}

esc = html.escape


def release_zip(dir_name: str) -> str:
    return f"https://github.com/{ORG}/{dir_name}/releases/latest/download/{dir_name}.zip"


def load():
    manifest = json.loads((SRC / "manifest.json").read_text(encoding="utf-8"))
    cats = json.loads((SRC / ".github/scripts/categories.json").read_text(encoding="utf-8"))
    return manifest, cats


def build_screens() -> list[tuple[str, str]]:
    out = ROOT / "assets" / "screens"
    out.mkdir(parents=True, exist_ok=True)
    magick = shutil.which("magick")
    done = []
    for pid, name in SCREENS.items():
        src = SRC / "images" / name
        if not src.exists():
            print(f"WARN: missing screenshot {src}", file=sys.stderr)
            continue
        if magick:
            dest = out / f"{pid}.webp"
            if not dest.exists() or dest.stat().st_mtime < src.stat().st_mtime:
                subprocess.run([magick, str(src), "-resize", "540x720", "-quality", "82", str(dest)], check=True)
        else:
            dest = out / f"{pid}.png"
            shutil.copy2(src, dest)
        done.append((pid, f"/assets/screens/{dest.name}"))
    return done


def page(lang: str, manifest: dict, cats: dict, screens: list[tuple[str, str]]) -> str:
    t = T[lang]
    plugins = sorted(manifest["plugins"], key=lambda p: p["fullname"].casefold())
    by_id = {p["id"]: p for p in plugins}
    n = len(plugins)
    tools = sum(1 for p in plugins if p.get("category") == "tools")
    games = n - tools
    order = cats["categories"]
    label = (lambda c: CATEGORY_FR[c]) if lang == "fr" else (lambda c: cats["labels"][c])
    used = [c for c in order if any(p.get("category") == c for p in plugins)]
    pm = release_zip("pluginmanager.koplugin")
    full = f"https://github.com/{INDEX_REPO}/raw/{INDEX_BRANCH}/dist/koreader-games-full.zip"
    updated = manifest.get("updated", date.today().isoformat())
    other = "fr" if lang == "en" else "en"

    def desc(p):
        if lang == "fr":
            return (p.get("description_i18n") or {}).get("fr") or p["description"]
        return p["description"]

    chips = [f'<button type="button" class="chip" data-filter="all" aria-pressed="true">{esc(t["filter_all"])} '
             f'<span class="chip-n">{n}</span></button>']
    for c in used:
        k = sum(1 for p in plugins if p.get("category") == c)
        chips.append(f'<button type="button" class="chip" data-filter="{c}" aria-pressed="false">'
                     f'{esc(label(c))} <span class="chip-n">{k}</span></button>')

    cards = []
    for p in plugins:
        c = p.get("category", "tools")
        d = desc(p)
        search = f"{p['fullname']} {p['id']} {d} {label(c)}".casefold()
        cards.append(
            f'<li class="card" id="{esc(p["id"])}" data-cat="{c}" data-search="{esc(search)}">'
            f'<div class="card-head"><h3>{esc(p["fullname"])}</h3>'
            f'<span class="ver">{esc(t["version"].format(v=p["version"]))}</span></div>'
            f'<p class="cat">{esc(label(c))}</p>'
            f'<p class="desc">{esc(d)}</p>'
            f'<p class="links"><a class="dl" href="{release_zip(p["dir"])}">{esc(t["download"])}</a>'
            f'<a href="https://github.com/{ORG}/{esc(p["dir"])}">{esc(t["source"])}</a></p>'
            f'</li>')

    shots = []
    for pid, src in screens:
        p = by_id.get(pid)
        if not p:
            continue
        shots.append(
            f'<figure class="shot"><a href="#{esc(pid)}" class="device">'
            f'<img src="{src}" width="540" height="720" loading="lazy" alt="{esc(p["fullname"])}"></a>'
            f'<figcaption>{esc(p["fullname"])}</figcaption></figure>')

    why = "".join(f"<li><h3>{esc(h)}</h3><p>{esc(b)}</p></li>" for h, b in t["why"])
    steps = "".join(f"<li><h3>{esc(h)}</h3><p>{b.format(pm=pm, full=full)}</p></li>" for h, b in t["install_steps"])
    upd = updated
    if lang == "fr":
        y, m, d = updated.split("-")
        mois = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
                "septembre", "octobre", "novembre", "décembre"][int(m) - 1]
        upd = f"{int(d)} {mois} {y}"

    ld = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": "ko-toolbox",
        "url": SITE + t["path"],
        "inLanguage": lang,
        "description": t["meta"].format(n=n),
        "publisher": {"@type": "Organization", "name": "ko-toolbox", "url": f"https://github.com/{ORG}",
                      "logo": f"{SITE}/assets/logo.png"},
    }

    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(t["title"])}</title>
<meta name="description" content="{esc(t["meta"].format(n=n))}">
<link rel="canonical" href="{SITE}{t["path"]}">
<link rel="alternate" hreflang="en" href="{SITE}/">
<link rel="alternate" hreflang="fr" href="{SITE}/fr/">
<link rel="alternate" hreflang="x-default" href="{SITE}/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="ko-toolbox">
<meta property="og:title" content="{esc(t["title"])}">
<meta property="og:description" content="{esc(t["meta"].format(n=n))}">
<meta property="og:url" content="{SITE}{t["path"]}">
<meta property="og:image" content="{SITE}/assets/og-{lang}.png">
<meta property="og:locale" content="{"fr_FR" if lang == "fr" else "en_US"}">
<meta name="twitter:card" content="summary_large_image">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#catalogue">{esc(t["skip"])}</a>
<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="{t["path"]}"><img src="/assets/logo.svg" width="28" height="28" alt=""> ko-toolbox</a>
    <nav aria-label="Main">
      <a href="#install">{esc(t["nav_install"])}</a>
      <a href="#catalogue">{esc(t["nav_catalogue"])}</a>
      <a href="https://github.com/{ORG}">GitHub</a>
      <a class="lang" href="{t["switch_href"]}" hreflang="{other}" lang="{other}">{esc(t["switch_label"])}</a>
    </nav>
  </div>
</header>

<main>
<section class="hero">
  <div class="wrap hero-in">
    <div class="hero-text">
      <p class="eyebrow">{esc(t["eyebrow"])}</p>
      <h1>{esc(t["h1"].format(games=games, tools=tools))}</h1>
      <p class="lede">{esc(t["lede"])}</p>
      <p class="ctas">
        <a class="btn btn-primary" href="{pm}">{esc(t["cta_primary"])}</a>
        <a class="btn" href="#catalogue">{esc(t["cta_secondary"])}</a>
      </p>
      <p class="cta-note">{esc(t["cta_note"])}</p>
    </div>
    <div class="hero-device" aria-hidden="true">
      <div class="device device-lg"><img src="{screens[0][1] if screens else ""}" width="540" height="720" alt=""></div>
    </div>
  </div>
  <div class="wrap">
    <dl class="stats">
      <div><dt>{esc(t["stat_plugins"])}</dt><dd>{n}</dd></div>
      <div><dt>{esc(t["stat_categories"])}</dt><dd>{len(used)}</dd></div>
      <div><dt>{esc(t["stat_languages"])}</dt><dd>4 <small>{esc(t["stat_languages_list"])}</small></dd></div>
    </dl>
  </div>
</section>

<section class="why" aria-labelledby="why-h">
  <div class="wrap">
    <h2 id="why-h">{esc(t["why_h"])}</h2>
    <ul class="why-list">{why}</ul>
  </div>
</section>

<section class="shots" aria-labelledby="shots-h">
  <div class="wrap">
    <h2 id="shots-h">{esc(t["shots_h"])}</h2>
    <p class="note">{esc(t["shots_note"])}</p>
  </div>
  <div class="shot-strip">{"".join(shots)}</div>
</section>

<section class="install" id="install" aria-labelledby="install-h">
  <div class="wrap">
    <h2 id="install-h">{esc(t["install_h"])}</h2>
    <ol class="steps">{steps}</ol>
    <p class="alt">{t["install_alt"].format(pm=pm, full=full)}</p>
    <p class="note">{esc(t["devices"])}</p>
  </div>
</section>

<section class="catalogue" id="catalogue" aria-labelledby="cat-h">
  <div class="wrap">
    <div class="cat-head">
      <h2 id="cat-h">{esc(t["catalogue_h"])}</h2>
      <p class="count" aria-live="polite" data-template="{esc(t["count"])}">{esc(t["count"].format(n=n))}</p>
    </div>
    <div class="tools">
      <label class="search"><span class="sr">{esc(t["search_label"])}</span>
        <input type="search" placeholder="{esc(t["search_placeholder"])}" autocomplete="off"></label>
      <div class="chips" role="group" aria-label="{esc(t["catalogue_h"])}">{"".join(chips)}</div>
    </div>
    <ul class="cards">{"".join(cards)}</ul>
    <p class="empty" hidden>{esc(t["empty"])}</p>
  </div>
</section>
</main>

<footer class="foot">
  <div class="wrap foot-in">
    <p>{t["footer_independent"]} {esc(t["footer_license"])}</p>
    <p><a href="https://github.com/{ORG}">{esc(t["footer_github"])}</a> ·
       <a href="https://github.com/{INDEX_REPO}/issues">{esc(t["footer_issues"])}</a> ·
       {esc(t["updated"].format(d=upd))}</p>
  </div>
</footer>
<script src="/assets/app.js" defer></script>
</body>
</html>
"""


def main() -> None:
    manifest, cats = load()
    screens = build_screens()
    for lang in ("en", "fr"):
        out = ROOT / ("index.html" if lang == "en" else "fr/index.html")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page(lang, manifest, cats, screens), encoding="utf-8")
    today = manifest.get("updated", date.today().isoformat())
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "".join(
            f'  <url><loc>{SITE}{p}</loc><lastmod>{today}</lastmod>'
            f'<xhtml:link rel="alternate" hreflang="en" href="{SITE}/"/>'
            f'<xhtml:link rel="alternate" hreflang="fr" href="{SITE}/fr/"/></url>\n'
            for p in ("/", "/fr/"))
        + "</urlset>\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"built: {len(manifest['plugins'])} plugins, {len(screens)} screenshots, en + fr")


if __name__ == "__main__":
    main()
