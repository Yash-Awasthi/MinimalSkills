#!/usr/bin/env python3
"""Audit a rendered page in Chromium: overflow, console errors, layout shift, images, labels,
contrast, tap targets and keyboard focus visibility, at several widths.

usage: python page_audit.py <url-or-html-file> [--widths 390,768,1024] [--shots DIR]
exit status: 0 no issues, 1 issues found. Needs: pip install playwright && playwright install chromium"""
import argparse, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

INIT = """window.__cls = 0;
new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; })
  .observe({type: 'layout-shift', buffered: true});"""

CHECKS = r"""() => {
  const out = {};
  const de = document.documentElement, vw = de.clientWidth;
  const label = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className ? '.' + e.className.split(' ')[0] : '');
  out.overflow = de.scrollWidth - vw;
  out.offenders = [...document.querySelectorAll('body *')].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.right > vw + 1; }).slice(0, 4).map(label);
  out.doc = { lang: !!de.getAttribute('lang'), title: !!document.title.trim(), viewport: !!document.querySelector('meta[name=viewport]') };

  const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d', {willReadFrequently: true});
  const rgba = c => { cx.clearRect(0,0,1,1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0,0,1,1); const d = cx.getImageData(0,0,1,1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const over = (top, bot) => { const a = top[3] + bot[3] * (1 - top[3]); return a === 0 ? [0,0,0,0] : [0,1,2].map(i => (top[i] * top[3] + bot[i] * bot[3] * (1 - top[3])) / a).concat([a]); };
  const lum = ([r,g,b]) => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
  const bgOf = e => { let layers = [], n = e; let unknown = false;
    while (n && n.nodeType === 1) { const s = getComputedStyle(n); if (s.backgroundImage !== 'none') unknown = true; const c = rgba(s.backgroundColor); layers.push(c); if (c[3] >= 0.99) break; n = n.parentElement; }
    let base = [255,255,255,1]; for (let i = layers.length - 1; i >= 0; i--) base = over(layers[i], base); return {rgba: base, unknown}; };
  const contrast = [], seen = new Set();
  for (const e of document.querySelectorAll('body *')) {
    const own = [...e.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim()).length; if (!own) continue;
    const s = getComputedStyle(e), r = e.getBoundingClientRect(); if (r.width === 0 || s.visibility === 'hidden' || s.display === 'none') continue;
    const bg = bgOf(e); if (bg.unknown) continue;
    const fg = over(rgba(s.color), bg.rgba); const px = parseFloat(s.fontSize), bold = parseInt(s.fontWeight) >= 700;
    const need = (px >= 24 || (px >= 18.66 && bold)) ? 3 : 4.5, got = ratio(fg, bg.rgba);
    const key = label(e) + s.color + s.backgroundColor;
    if (got < need && !seen.has(key)) { seen.add(key); contrast.push(`${label(e)} "${e.textContent.trim().slice(0, 24)}" ${got.toFixed(2)}:1 (needs ${need})`); }
  }
  out.contrast = contrast.slice(0, 6);

  const sel = 'a[href], button, input:not([type=hidden]), select, textarea, [role=button], summary';
  out.small = [...document.querySelectorAll(sel)].filter(e => { const r = e.getBoundingClientRect(); if (!r.width) return false;
    if (e.tagName === 'A' && getComputedStyle(e).display === 'inline' && e.parentElement.textContent.trim().length > e.textContent.trim().length + 20) return false;
    return r.width < 24 || r.height < 24; }).slice(0, 5).map(e => `${label(e)} ${Math.round(e.getBoundingClientRect().width)}x${Math.round(e.getBoundingClientRect().height)}`);

  const isControl = e => ['INPUT', 'SELECT', 'TEXTAREA'].includes(e.tagName);        // option text is not a label
  const hasName = e => !!((e.getAttribute('aria-label') || '').trim() || e.getAttribute('aria-labelledby') || (e.getAttribute('title') || '').trim()
      || (e.labels && e.labels.length) || (!isControl(e) && ((e.textContent || '').trim() || e.querySelector('img[alt]:not([alt=""])'))));
  out.unnamed = [...document.querySelectorAll('input:not([type=hidden]):not([type=submit]):not([type=button]), select, textarea, button, a[href], [role=button]')]
      .filter(e => !hasName(e)).slice(0, 5).map(label);
  out.imgs = { noAlt: [...document.images].filter(i => !i.hasAttribute('alt')).length,
               noSpace: [...document.images].filter(i => !i.hasAttribute('width') && !i.hasAttribute('height') && getComputedStyle(i).aspectRatio === 'auto').length };
  return out;
}"""

SIG = """e => { const s = getComputedStyle(e); return [s.outlineStyle, s.outlineWidth, s.boxShadow, s.borderColor, s.backgroundColor, s.textDecorationLine].join('|'); }"""

def audit(target, widths, shots, dark=False):
    if os.path.exists(target): target = Path(target).resolve().as_uri()
    issues = {}                                   # message -> set of widths
    def add(msg, w): issues.setdefault(msg, set()).add(w)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w in widths:
            page = b.new_page(viewport={"width": w, "height": 800}, color_scheme="dark" if dark else "light"); page.add_init_script(INIT)
            errors = []
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(target, wait_until="load"); page.wait_for_timeout(900)
            r = page.evaluate(CHECKS); cls = page.evaluate("window.__cls")
            if r["overflow"] > 0: add(f"horizontal overflow {r['overflow']}px (offenders: {', '.join(r['offenders'])})", w)
            for e in errors: add(f"console error: {e[:70]}", w)
            if cls > 0.1: add(f"layout shift CLS {cls:.2f} (good is 0.1 or less)", w)
            for c in r["contrast"]: add(f"low contrast: {c}", w)
            for s in r["small"]: add(f"tap target under 24px: {s}", w)
            for u in r["unnamed"]: add(f"no accessible name: {u}", w)
            if r["imgs"]["noAlt"]: add(f"{r['imgs']['noAlt']} image(s) without alt attribute", w)
            if r["imgs"]["noSpace"]: add(f"{r['imgs']['noSpace']} image(s) without reserved space (width/height or aspect-ratio)", w)
            for k, msg in (("lang", "html has no lang attribute"), ("title", "page has no title"), ("viewport", "no viewport meta tag")):
                if not r["doc"][k]: add(msg, w)
            page.mouse.click(1, 1); page.evaluate("document.activeElement && document.activeElement.blur()")
            for _ in range(14):                                     # keyboard focus visibility
                page.keyboard.press("Tab")
                handle = page.evaluate_handle("document.activeElement")
                if page.evaluate("e => e === document.body", handle): break
                after = page.evaluate(SIG, handle); name = page.evaluate("e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + ' ' + (e.textContent||'').trim().slice(0,14)", handle)
                page.evaluate("e => e.blur()", handle); before = page.evaluate(SIG, handle)
                if before == after: add(f"no visible focus indicator: {name.strip()}", w)
                page.evaluate("e => e.focus()", handle)
            if shots:
                Path(shots).mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(Path(shots) / f"{Path(sys.argv[1]).stem}{'_dark' if dark else ''}_{w}.png"), full_page=True)
            page.close()
        b.close()
    return issues

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("target"); ap.add_argument("--widths", default="390,768,1024"); ap.add_argument("--shots"); ap.add_argument("--dark", action="store_true", help="render with prefers-color-scheme: dark")
    a = ap.parse_args(); widths = [int(x) for x in a.widths.split(",")]
    res = audit(a.target, widths, a.shots, a.dark)
    for msg, ws in sorted(res.items()): print(f"- [{','.join(str(x) for x in sorted(ws))}] {msg}")
    print(f"{a.target}: {len(res)} issue(s) across widths {a.widths}")
    sys.exit(1 if res else 0)
