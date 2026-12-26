# HMDN BOOKS GDRIVE

A free, static OPDS 1.2 catalogue built hourly from a publicly shared Google Drive folder and hosted on GitHub Pages.

## Setup
1. Create a **public** GitHub repository named `hmdn-books-gdrive`.
2. Upload the contents of this starter package to the repository root, preserving `.github/workflows/pages.yml` and `scripts/build_opds.py`.
3. In **Settings > Secrets and variables > Actions > New repository secret**, create `TANGTHU_GOOGLE_API_KEY` with your existing Google Drive API key. The key should be restricted to Google Drive API.
4. In **Settings > Pages**, choose **GitHub Actions** as the build source.
5. In **Actions**, choose **Build and deploy OPDS to GitHub Pages** and **Run workflow** (branch `main`).
6. After success, open `https://YOUR-USERNAME.github.io/hmdn-books-gdrive/opds/index.xml`.
7. Add that URL as an OPDS server on CrossPoint or KOReader. Test one EPUB download before adding more books.

## What it does
- Recursively lists Google Drive folders and EPUB, PDF, TXT files using the Drive API.
- Generates an OPDS 1.2 navigation feed per folder, with Google Drive public download links.
- Rebuilds approximately hourly (GitHub scheduled workflows may be delayed).
- Runs on GitHub-hosted infrastructure; no computer needs to remain on.

## Important limitations
- **Public catalogue and public books:** anyone with the URL can inspect titles, file IDs and download links. Only publish files you have the right to distribute.
- **Download compatibility is not guaranteed:** Google's `uc?export=download&id=` links may return HTML confirmation/interstitial pages, especially for larger files. CrossPoint and KOReader may reject those. Test with one small EPUB in a private browser and on-device.
- A Google Drive API key does not grant access to private files. The root folder and its contents must be accessible publicly. If the workflow gets 403/404, check sharing and API access.
- No reading-progress sync; Supernote still uses its own Google Drive folder sync, not OPDS.
- Free tiers have quotas and policies. The build is intended for modest personal collections, not high-volume redistribution.
- If Google Drive's API returns an error for publicly shared folders, this method may need a different authentication or catalogue architecture.

## Troubleshooting
- No workflow: check that `.github/workflows/pages.yml` is on `main` and Actions is enabled.
- 403/404 from Drive: verify public sharing on the root and nested content, key restriction, and Drive API enablement.
- Catalogue works, book doesn't: test the acquisition URL in a private browser. An HTML download page is not an EPUB.
- No books: verify the root folder ID in `.github/workflows/pages.yml` and that it contains `.epub`, `.pdf`, or `.txt` files.
