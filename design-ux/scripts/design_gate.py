#!/usr/bin/env python3
"""Mechanical design gates for a token file: WCAG contrast per theme, type-scale consistency, spacing grid.
usage: python design_gate.py tokens.json     exit 0 all pass, 1 any failure"""
import json, statistics, sys

def lin(c):
    c /= 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
def lum(h):
    h = h.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)
def ratio(a, b):
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)

def main(path):
    t = json.load(open(path)); fails = 0
    print(f"== {t['name']}")
    for theme, colors in t["themes"].items():
        for fg, bg, need, why in t["pairs"]:
            r = ratio(colors[fg], colors[bg]); ok = r >= need; fails += not ok
            print(f"  [{'PASS' if ok else 'FAIL'}] {theme:5s} {fg:10s} on {bg:7s} {r:5.2f}:1 (needs {need}) {why}")
    s = t["type_scale"]; ratios = [b / a for a, b in zip(s, s[1:])]; med = statistics.median(ratios)
    odd = [f"{a}->{b}" for a, b, r in zip(s, s[1:], ratios) if abs(r - med) / med > 0.12]
    print(f"  [{'PASS' if not odd else 'FAIL'}] type scale {s}: step ratios {[round(r, 2) for r in ratios]}, median {med:.2f}" + (f", irregular steps {odd}" if odd else ""))
    fails += bool(odd)
    base = t["spacing_base"]; off = [x for x in t["spacing"] if x % base]
    print(f"  [{'PASS' if not off else 'FAIL'}] spacing {t['spacing']} on a {base}px grid" + (f", off-grid {off}" if off else ""))
    fails += bool(off)
    print(f"  -> {fails} failure(s)")
    return 1 if fails else 0

if __name__ == "__main__": sys.exit(main(sys.argv[1]))
