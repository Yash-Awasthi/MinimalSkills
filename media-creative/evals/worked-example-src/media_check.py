#!/usr/bin/env python3
"""Probe a media file against a delivery spec. Facts come from ffprobe and ffmpeg's ebur128 meter, not from assumptions.
usage: python media_check.py file.mp4 spec.json      exit 0 all pass, 1 any failure
spec: {"width","height","video_codec","pix_fmt","color":"bt709","fps","cfr":true,"duration":[min,max],"faststart":true,
       "audio":{"codec","sample_rate"},"loudness":{"target","tolerance","true_peak_max"},"max_size_mb"}"""
import json, os, re, struct, subprocess, sys

def sh(cmd): return subprocess.run(cmd, capture_output=True, text=True)
def probe(path):
    r = sh(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path]); return json.loads(r.stdout)
def frac(s):
    n, _, d = s.partition("/"); return float(n) / float(d or 1) if float(d or 1) else 0.0
def top_level_boxes(data):
    out, i = [], 0
    while i + 8 <= len(data):
        size, typ = struct.unpack(">I4s", data[i:i + 8])
        if size == 1 and i + 16 <= len(data): size = struct.unpack(">Q", data[i + 8:i + 16])[0]
        out.append(typ.decode("latin1"))
        i += size if size >= 8 else len(data)
    return out
def moov_before_mdat(data):
    b = top_level_boxes(data); return ("moov" in b and "mdat" in b) and b.index("moov") < b.index("mdat")
def loudness(path):
    r = sh(["ffmpeg", "-nostats", "-hide_banner", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]); t = r.stderr
    s = t[t.rfind("Summary:"):]
    I = re.search(r"\n\s*I:\s+(-?[\d.]+) LUFS", s); P = re.search(r"Peak:\s+(-?[\d.]+) dBFS", s)
    return (float(I.group(1)) if I else None, float(P.group(1)) if P else None)

def check(path, spec):
    p = probe(path); v = next((s for s in p["streams"] if s["codec_type"] == "video"), {}); a = next((s for s in p["streams"] if s["codec_type"] == "audio"), None)
    rows = []
    def add(name, ok, got, want): rows.append((name, ok, got, want))
    if "width" in spec: add("size", (v.get("width"), v.get("height")) == (spec["width"], spec["height"]), f"{v.get('width')}x{v.get('height')}", f"{spec['width']}x{spec['height']}")
    if "video_codec" in spec: add("video codec", v.get("codec_name") == spec["video_codec"], v.get("codec_name"), spec["video_codec"])
    if "pix_fmt" in spec: add("pixel format", v.get("pix_fmt") == spec["pix_fmt"], f"{v.get('pix_fmt')} ({v.get('profile')})", spec["pix_fmt"])
    if "color" in spec:
        got = (v.get("color_space"), v.get("color_primaries"), v.get("color_transfer")); add("color tags", all(x == spec["color"] for x in got), "/".join(str(x) for x in got), spec["color"])
    if "fps" in spec:
        r, avg = frac(v.get("r_frame_rate", "0/1")), frac(v.get("avg_frame_rate", "0/1"))
        add("frame rate", abs(avg - spec["fps"]) < 0.05 * spec["fps"], f"avg {avg:.2f}", f"{spec['fps']}")
        if spec.get("cfr"): add("constant frame rate", r > 0 and abs(r - avg) / r < 0.005, f"r_frame_rate {r:.2f} vs avg {avg:.2f}", "equal")
    if "duration" in spec:
        d = float(p["format"].get("duration", 0)); add("duration", spec["duration"][0] <= d <= spec["duration"][1], f"{d:.2f}s", f"{spec['duration']}")
    if spec.get("faststart"): add("moov before mdat", moov_before_mdat(open(path, "rb").read()), "see box order", "moov first")
    if "max_size_mb" in spec: mb = os.path.getsize(path) / 1e6; add("file size", mb <= spec["max_size_mb"], f"{mb:.2f} MB", f"<= {spec['max_size_mb']}")
    if "audio" in spec:
        ok = a is not None; add("audio present", ok, "yes" if ok else "no", "yes")
        if ok:
            add("audio codec", a["codec_name"] == spec["audio"]["codec"], a["codec_name"], spec["audio"]["codec"])
            add("sample rate", int(a["sample_rate"]) == spec["audio"]["sample_rate"], a["sample_rate"], spec["audio"]["sample_rate"])
    if "loudness" in spec and a is not None:
        I, P = loudness(path); L = spec["loudness"]
        add("integrated loudness", I is not None and abs(I - L["target"]) <= L["tolerance"], f"{I} LUFS", f"{L['target']} +/- {L['tolerance']}")
        add("true peak", P is not None and P <= L["true_peak_max"], f"{P} dBFS", f"<= {L['true_peak_max']}")
    return rows

if __name__ == "__main__":
    rows = check(sys.argv[1], json.load(open(sys.argv[2]))); fails = 0
    for name, ok, got, want in rows:
        fails += not ok; print(f"  [{'PASS' if ok else 'FAIL'}] {name:20s} got {str(got):42s} want {want}")
    print(f"{sys.argv[1]}: {fails} failure(s)"); sys.exit(1 if fails else 0)
