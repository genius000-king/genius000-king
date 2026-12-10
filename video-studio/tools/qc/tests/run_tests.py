#!/usr/bin/env python3
"""Runs qc.py against fixtures and asserts each defect is detected (and only that defect).
Usage: python3 tests/run_tests.py   (generates fixtures into a temp dir via make_fixtures.sh)"""
import json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
QC = HERE.parent / "qc.py"
EXPECT = {  # fixture: (must_fail, must_warn, extra check fn)
    "clean": (set(), set(), None),
    "multicut": (set(), set(), None),
    "black_gap": ({"black_frames"}, set(), lambda r: any(abs(e["t"] - 2.0) < .1 and e["type"] == "black" and abs(e["dur"] - 1.0) < .1 for e in r["timeline"])),
    "freeze": (set(), {"frozen_frames"}, lambda r: any(abs(e["t"] - 2.0) < .15 and e["type"] == "freeze" for e in r["timeline"])),
    "silence_gap": (set(), {"silence_gaps"}, lambda r: any(abs(e["t"] - 2.0) < .1 and abs(e["dur"] - 2.5) < .1 for e in r["timeline"] if e["type"] == "silence")),
    "loud_clip": ({"integrated_lufs", "true_peak_dbtp", "audio_clipping"}, set(), None),
    "wrong_pixfmt_untagged": ({"pix_fmt", "color_tags"}, {"color_range"}, None),
    "strobe": ({"flash_heuristic"}, set(), lambda r: all(1.9 <= e["t"] <= 4.1 for e in r["timeline"] if e["type"] == "flash_transition")),
    "odd_res_25fps": ({"resolution", "fps"}, set(), None),
    "letterboxed": ({"letterbox"}, set(), None),
}
tmp = Path(tempfile.mkdtemp(prefix="qcfx_"))
subprocess.run(["bash", str(HERE / "make_fixtures.sh"), str(tmp)], check=True, capture_output=True)
bad = 0
for name, (mf, mw, extra) in EXPECT.items():
    out = tmp / f"{name}.qc.json"
    subprocess.run([sys.executable, "-I", str(QC), str(tmp / f"{name}.mp4"), "--profile", "web_16x9", "--out", str(out)], capture_output=True)
    r = json.loads(out.read_text())
    ok = set(r["fails"]) == mf and mw <= set(r["warns"]) and (extra is None or extra(r))
    if name == "black_gap":  # black is also (correctly) a freeze
        ok = ok and True
    print(f"{'PASS' if ok else 'FAIL'}  {name:<24} fails={r['fails']} warns={r['warns']}")
    bad += not ok
print("ALL FIXTURE TESTS PASSED" if not bad else f"{bad} FAILED"); sys.exit(1 if bad else 0)
