#!/usr/bin/env python3
"""Download Medium-hosted images in Hugo page bundles and point the markdown at local copies.

Usage (from the Hugo project root):
    python3 localize_medium_images.py            # dry run: shows what would change
    python3 localize_medium_images.py --apply    # download + rewrite

For every content/**/index.md (a page bundle), each image hosted on medium.com /
miro.medium.com is saved to <bundle>/images/imageN.<ext> (N = order of first
appearance) and the link is rewritten to images/imageN.<ext>. Same URL twice ->
one file. Existing files are not re-downloaded, so it is safe to re-run.
Plain .md files that are not bundles are reported and left alone.
"""
import re, sys, pathlib, urllib.request

APPLY = "--apply" in sys.argv
URL_RE = re.compile(r'https?://(?:[\w-]+\.)*medium\.com/[^\s)"\'<>]+')
EXT_BY_TYPE = {"image/webp": "webp", "image/png": "png", "image/jpeg": "jpg", "image/gif": "gif", "image/svg+xml": "svg"}

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) hugo-image-localizer"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read(), r.headers.get_content_type()

def guess_ext(url):
    if "format:webp" in url: return "webp"
    m = re.search(r"\.(png|jpe?g|gif|webp|svg)(?:$|\?)", url, re.I)
    return (m.group(1).lower().replace("jpeg", "jpg")) if m else None

root = pathlib.Path("content")
if not root.is_dir():
    sys.exit("Run this from the Hugo project root (the folder that contains content/).")

total = 0
for md in sorted(root.rglob("*.md")):
    text = md.read_text(encoding="utf-8")
    urls = list(dict.fromkeys(URL_RE.findall(text)))
    if not urls:
        continue
    if md.name != "index.md":
        print(f"SKIP (not a page bundle, {len(urls)} Medium links): {md}")
        continue
    imgdir = md.parent / "images"
    print(f"\n{md}  ({len(urls)} images)")
    new = text
    for n, url in enumerate(urls, 1):
        ext = guess_ext(url) or "webp"
        existing = sorted(imgdir.glob(f"image{n}.*")) if imgdir.exists() else []
        dest = existing[0] if existing else imgdir / f"image{n}.{ext}"
        if APPLY and not existing:
            data, ctype = fetch(url)
            ext = EXT_BY_TYPE.get(ctype, ext)
            dest = imgdir / f"image{n}.{ext}"
            imgdir.mkdir(exist_ok=True)
            dest.write_bytes(data)
        rel = f"images/{dest.name}"
        print(f"  {'saved ' if APPLY else 'would save'} {rel}  <-  {url[:90]}")
        new = new.replace(url, rel)
        total += 1
    if APPLY and new != text:
        md.write_text(new, encoding="utf-8")
print(f"\n{'Done' if APPLY else 'Dry run'}: {total} images. {'' if APPLY else 'Re-run with --apply to download and rewrite.'}")
