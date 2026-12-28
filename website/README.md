# Qeltrion OS website

Static, bilingual project website for Qeltrion OS. The site is intentionally kept in `website/` so it does not mix with the operating-system build source.

## Local preview

Open `index.html` in a browser, or run a local static server from this directory:

```bash
python3 -m http.server 8000
```

Then visit `http://localhost:8000`.

## Deployment

The workflow at `.github/workflows/pages.yml` publishes this directory with GitHub Pages when changes are pushed to `website/qeltrion-official-v1`.

In repository Settings → Pages, select **GitHub Actions** as the build and deployment source if Pages has not been enabled yet.

Expected project-site URL:

`https://dea78799-dotcom.github.io/Qeltrion-OS/`

## Content policy

The site distinguishes validated prototype milestones from work in progress and future plans. Do not describe planned features as released capabilities.