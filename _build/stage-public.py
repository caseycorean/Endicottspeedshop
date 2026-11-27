"""Build the unlisted public development site (staging) from the current website checkout.

Owner authorisation 26 Nov 2026: an unlisted, publicly reachable development website; not linked from production,
excluded from search indexing and the sitemap, clearly marked as a development version with its exact source.

Usage (from the website repo root, after `python3 -B _build/build.py`):
    python3 -B _build/stage-public.py OUT_DIR [--label "text"] [--source-note "text"]

What it does:
  * copies only the files a visitor needs (no _build/, .git, Markdown, tests, CNAME, sitemap.xml);
  * removes Google Analytics from every page (staging traffic must not mix with production statistics);
  * marks every page noindex,nofollow, writes robots.txt "Disallow: /" and no sitemap;
  * adds a fixed banner to every page: development preview, exact website commit, build time, link to the live site;
  * writes VERSION.json (commit, branch, build time) and .nojekyll;
  * leaves out unapproved or unreferenced Palouse imagery.
Nothing here changes the production build.
"""
from pathlib import Path
import argparse, datetime, json, os, re, shutil, subprocess, sys, tempfile

ROOT = Path(__file__).resolve().parent.parent
SKIP_TOP = {'.git', 'CNAME', 'sitemap.xml', 'robots.txt'}
SKIP_FILES = {'palouse-run.webp', 'palouse-pony.webp'}

def git(*args):
    try:
        return subprocess.check_output(['git', '-C', str(ROOT), *args], text=True).strip()
    except Exception:
        return ''

def copy_site(root, out):
    for src in root.iterdir():
        if src.name.startswith(('_', '.')) or src.name in SKIP_TOP:
            continue
        if src.is_dir():
            shutil.copytree(src, out / src.name, ignore=shutil.ignore_patterns(
                '*.md', '*.test.mjs', 'test', '.git', '__pycache__', *SKIP_FILES))
        elif src.suffix != '.md':
            shutil.copyfile(src, out / src.name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out', type=Path)
    ap.add_argument('--label', default='')
    ap.add_argument('--source-note', default='')
    ap.add_argument('--keep', action='append', default=[], help='top-level entries in OUT_DIR to keep (e.g. separate previews)')
    ap.add_argument('--editorial-review', action='store_true', help='Include review drafts from a separate build copy')
    a = ap.parse_args()
    out = a.out.resolve()
    keep = {'.git', 'README.md', *a.keep}
    if out.exists() and any(p.name not in keep for p in out.iterdir()):
        # keep the staging repository's own .git; replace everything else
        for p in out.iterdir():
            if p.name in keep:
                continue
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    out.mkdir(parents=True, exist_ok=True)
    sha = git('rev-parse', 'HEAD') or 'unknown'
    short = sha[:7]
    branch = git('rev-parse', '--abbrev-ref', 'HEAD')
    dirty = bool(git('status', '--porcelain', '--untracked-files=no'))
    built = datetime.datetime.now(datetime.timezone.utc).astimezone().strftime('%Y-%m-%d %H:%M %Z')

    if a.editorial_review:
        with tempfile.TemporaryDirectory(prefix='ess-editorial-') as temporary:
            preview = Path(temporary) / 'site'
            shutil.copytree(ROOT, preview, ignore=shutil.ignore_patterns('.git', '__pycache__'))
            subprocess.run([sys.executable, '-B', '_build/build.py'], cwd=preview,
                           env={**os.environ, 'ESS_EDITORIAL_PREVIEW': '1'}, check=True, stdout=sys.stderr)
            copy_site(preview, out)
    else:
        copy_site(ROOT, out)

    label = a.label or f'Development preview · version {short}{"+local" if dirty else ""} · built {built}'
    banner = ('<div class="ess-staging-banner" role="note" style="position:relative;z-index:9999;'
              'background:#8a1c1c;color:#fff;font:600 13px/1.35 -apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Arial,sans-serif;'
              'padding:6px 12px;text-align:center">'
              f'{label} · Not the live site, results still being checked · '
              '<a href="https://endicottspeedshop.com/" style="color:#fff;text-decoration:underline">endicottspeedshop.com</a></div>')
    pages = 0
    for page in (q for q in out.rglob('*.html') if q.relative_to(out).parts[0] not in keep):
        s = page.read_text(encoding='utf-8')
        s = re.sub(r'<script\b[^>]*src="https://www\.googletagmanager\.com/[^"]+"[^>]*>\s*</script>', '', s)
        s = re.sub(r'<script>\s*window\.dataLayer.*?</script>', '', s, flags=re.S)
        s = re.sub(r'<meta name="robots"[^>]*>\s*', '', s)
        s = s.replace('</head>', '<meta name="robots" content="noindex,nofollow">\n</head>', 1)
        s = re.sub(r'(<body\b[^>]*>)', lambda m: m.group(1) + banner, s, count=1)
        page.write_text(s, encoding='utf-8')
        pages += 1
    (out / 'robots.txt').write_text('User-agent: *\nDisallow: /\n')
    (out / '.nojekyll').write_text('')
    version = {'website_commit': sha, 'branch': branch, 'local_changes': dirty, 'built': built,
               'source_note': a.source_note, 'pages': pages, 'editorial_review': a.editorial_review,
               'notes': 'Unlisted development site. noindex on every page, robots.txt disallows all, no sitemap, no analytics.'}
    (out / 'VERSION.json').write_text(json.dumps(version, indent=2) + '\n')
    print(json.dumps(version))

if __name__ == '__main__':
    main()
