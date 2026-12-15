# ko-toolbox.github.io

Site of the [ko-toolbox](https://github.com/ko-toolbox) organisation: English at `/`, French at
`/fr/`, generated from the plugin manifest of `koreader-plugins`.

## Build

```bash
python3 build.py [../koreader-plugins]   # index.html, fr/index.html, sitemap.xml, robots.txt, screenshots
python3 brand/make_og.py                 # assets/og-en.png, assets/og-fr.png (needs rsvg-convert)
```

`build.py` needs Python 3 and ImageMagick (`magick`). Rebuild after each catalogue release.

Screenshots come from each plugin's `images/<name>.png` (English) and `<name>_fr.png`
(French). To regenerate them all, in `koreader-plugins`:
`scripts/dev/render_screenshots.sh` (preview), then `--write` (see `scripts/dev/README.md`).
The French page also uses each plugin's French name, read from its `i18n_fr.lua`. Generated files are committed: GitHub Pages serves the
repo root of `main` as is (`.nojekyll`).

Download links point to each plugin's latest release in `ko-toolbox/<plugin>`.

## Brand

- `brand/avatar.png` (500×500): organisation profile picture. Source: `brand/avatar.svg`.
- `assets/logo.svg`, `assets/logo.png`: favicon and structured-data logo.
- `assets/og-*.png` (1200×630): link previews.

## Visibility checklist

Done on 2026-12-15:

- [x] Organisation name, description and URL (`gh api -X PATCH orgs/ko-toolbox`).
- [x] Organisation profile README: repo `ko-toolbox/.github`, `profile/README.md`.
- [x] This site, served by GitHub Pages from `main` / root.
- [x] Description, homepage (`#<id>` anchor) and topics on the 128 plugin repos:
      `python3 tools/repo_metadata.py` (dry run), `--apply` to write. The `koreader-plugin`
      topic is what KOReader's plugin browsers search for. GitHub search leaves out forks, so
      `checkers.koplugin` does not show up there.

By hand (no API):

- [ ] Profile picture: `brand/avatar.png` (Settings → Profile).
- [ ] Pin 6 repos: `pluginmanager.koplugin`, `koreader-plugins`, `dashboard.koplugin`,
      `sudoku.koplugin`, `chess.koplugin`, `bookdrop.koplugin`.
- [ ] Social preview of `koreader-plugins` (Settings → Social preview): `assets/og-en.png`.
- [ ] Google Search Console: add the property, submit `sitemap.xml`.

Outside GitHub (drafts to write, each post needs its own GO):

- [ ] KOReader wiki, "User contributed plugins" page: one line per highlight, link to the site.
- [ ] MobileRead forum, KOReader section: announcement thread.
- [ ] Reddit r/koreader and r/kobo: one post with screenshots.
