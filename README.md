# ko-toolbox.github.io

Site of the [ko-toolbox](https://github.com/ko-toolbox) organisation: English at `/`, French at
`/fr/`, generated from the plugin manifest of `koreader-plugins`.

## Build

```bash
python3 build.py [../koreader-plugins]   # index.html, fr/index.html, sitemap.xml, robots.txt, screenshots
python3 brand/make_og.py                 # assets/og-en.png, assets/og-fr.png (needs rsvg-convert)
```

`build.py` needs only Python 3; screenshots are converted to WebP when ImageMagick is present.
Rebuild after each catalogue release. Generated files are committed: GitHub Pages serves the
repo root of `main` as is (`.nojekyll`).

Download links point to each plugin's latest release in `ko-toolbox/<plugin>`.

## Brand

- `brand/avatar.png` (500×500): organisation profile picture. Source: `brand/avatar.svg`.
- `assets/logo.svg`, `assets/logo.png`: favicon and structured-data logo.
- `assets/og-*.png` (1200×630): link previews.

## Visibility checklist

Status on 2026-12-14: none done.

On GitHub (by hand, organisation settings):

- [ ] Profile picture: `brand/avatar.png`.
- [ ] Display name `ko-toolbox`, description "Games and tools for KOReader e-readers",
      URL `https://ko-toolbox.github.io`.
- [ ] Organisation profile README: push `../ko-toolbox-dotgithub` as `ko-toolbox/.github`
      (`profile/README.md`).
- [ ] Pin 6 repos: `pluginmanager.koplugin`, `koreader-plugins`, `dashboard.koplugin`,
      `sudoku.koplugin`, `chess.koplugin`, `bookdrop.koplugin`.
- [ ] Social preview of `koreader-plugins` (Settings → Social preview): `assets/og-en.png`.

Publishing (each needs its own GO):

- [ ] Create `ko-toolbox/ko-toolbox.github.io` (public), push, Pages from `main` / root.
- [ ] Repo descriptions, homepage (`#<id>` anchor) and topics on the 128 plugin repos:
      `python3 tools/repo_metadata.py` (dry run). The `koreader-plugin` topic is what KOReader's
      plugin browsers search for.
- [ ] Google Search Console: add the property, submit `sitemap.xml`.

Outside GitHub (drafts to write, each post needs its own GO):

- [ ] KOReader wiki, "User contributed plugins" page: one line per highlight, link to the site.
- [ ] MobileRead forum, KOReader section: announcement thread.
- [ ] Reddit r/koreader and r/kobo: one post with screenshots.
