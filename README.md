# faizghifari.github.io

Personal website built with [Astro](https://astro.build) and [Tailwind CSS](https://tailwindcss.com).
**Every push to `master` deploys the live site.**

```bash
npm install --legacy-peer-deps
npm run dev       # http://localhost:4321
npm run build     # static site in dist/
```

## Updating information

Facts live in one place and are read by both the pages and the CVs:

| File | Contents |
| --- | --- |
| `src/data/profile.json` | name, role, links, summary, education, skills, languages |
| `src/data/publications.json` | papers, preprints, theses (newest first within each type) |
| `src/data/research.json` | ongoing research (`home: true` also shows it on the home page) |
| `src/data/experience.json` | jobs and projects (`bullets` are used by the CV) |

In `publications.json`, `type` is `conference`, `journal`, `workshop`, `preprint` or `thesis`,
and `selected: true` puts a paper on the one-page CV.

The About page's introduction and research-interest cards are written directly in
`src/pages/about/index.astro`.

After changing data, rebuild the CVs and commit the PDFs:

```bash
pip install reportlab
python scripts/generate_cv.py
```

## Writing a blog post

**In the browser:** sign in at <https://app.pagescms.org> with GitHub and open this repository.
It reads `.pages.yml`. Saving commits to the repository, so a save on `master` goes live.
Untick *Draft* to publish.

**Locally:** `npm run new-post -- "My title"`, then edit the new file in `src/content/blog/`.
Put images in `public/images/blog/<post-name>/` and link them as `/images/blog/<post-name>/photo.jpg`.

Posts are Markdown. For the formatting Markdown lacks, use HTML:

```html
<div class="center">Centred line</div>
<div class="small">Small text</div>
<div class="large">Large text</div>
<div class="hidden-ink">Hidden until the reader selects it</div>
```
