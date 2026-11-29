"""Quest-check v1 (29 nov 2026) — runs before every render of a Short of 60 s or longer.
Reads the story config (vo lines + quest markers) and the real line timings (out/tl.json),
and checks the script against PRODUCTIESTANDAARD.md §Hook v3 and §Quest-structuur.

    python3 questcheck.py s9            # config gen/cfg_s9.py, timings /home/claude/s9/out/tl.json

Quest markers in the config:  quests={line_index: "P" | "L" | "C"}
    P = payoff  (new number, new consequence, or the answer to an earlier question)
    L = open loop   (combine: "PL" = payoff that also opens a loop) (a question that is only answered at the end)
    C = the clou (the final reveal)
Exit code 0 = pass, 1 = at least one hard rule broken."""
import sys, json, re, importlib
sys.path.insert(0, "/home/claude/gen")
name = sys.argv[1]
cfg = importlib.import_module("cfg_" + name).CFG
tl = json.load(open(f"/home/claude/{name}/out/tl.json")); vd = json.load(open(f"/home/claude/{name}/out/vo.json"))
VS = {int(k): v for k, v in tl["VSTART"].items()}; DUR = tl["DUR"] + 2.8          # + PINGED end card (outro_v2)
lines = cfg["vo"]; Q = {int(k): v for k, v in cfg.get("quests", {}).items()}
MONTHS = r"(january|february|march|april|may|june|july|august|september|october|november|december|monday|tuesday|wednesday|thursday|friday|saturday|sunday)"
hard, soft, ok = [], [], []

# --- Hook v3
w0 = len(lines[0].split()); d0 = vd[0]
if re.match(MONTHS, lines[0].strip().lower()): hard.append(f"Hook: eerste zin is een datum/context-zin ('{lines[0]}'). Hook v3: open vraag of tegenstrijdigheid.")
if w0 > 8: hard.append(f"Hook: eerste zin heeft {w0} woorden (max 8).")
if d0 > 2.5: hard.append(f"Hook: eerste zin duurt {d0:.1f} s (max 2,5 s).")
if not any(h for h in hard if h.startswith("Hook")): ok.append(f"Hook: '{lines[0]}' ({w0} woorden, {d0:.1f} s)")

# --- quest rhythm
if not Q: hard.append("Geen quest-markering in de config (quests={...}).")
else:
    pay = sorted([VS[i] + vd[i] for i, t in Q.items() if "P" in t or "C" in t])          # a payoff lands when its line ends
    vis = [v for k, v in tl["T"].items() if k in ("A", "B", "C1", "C2", "C3", "D", "E", "F") and v > 1] + tl.get("X", [])   # new notification cards = visual beats
    marks = sorted([VS[0] + vd[0]] + pay + vis)
    gaps = [b - a for a, b in zip(marks, marks[1:])]
    n_p = sum(1 for t in Q.values() if "P" in t)
    if n_p < 4: hard.append(f"Quests: {n_p} beloningen vóór de clou (min 4).")
    else: ok.append(f"Quests: {n_p} beloningen vóór de clou")
    if gaps and max(gaps) > 12.5: hard.append(f"Ritme: langste stuk zonder beloning {max(gaps):.1f} s (max 12 s, gesproken beloningen + nieuwe meldingen samen).")
    elif gaps: ok.append(f"Ritme: langste stuk zonder beloning {max(gaps):.1f} s (gemiddeld {sum(gaps) / len(gaps):.1f} s)")
    loops = [(VS[i] + vd[i]) / DUR for i, t in Q.items() if "L" in t]   # the loop sentence closes its line
    if not loops: soft.append("Open lus: geen open vraag tussen 40 en 60 % — overweeg er één ('the strangest part hasn't happened yet').")
    elif not any(.35 <= l <= .65 for l in loops): soft.append(f"Open lus staat op {', '.join(f'{l:.0%}' for l in loops)} (doel 40–60 %).")
    else: ok.append(f"Open lus op {', '.join(f'{l:.0%}' for l in loops)}")
    c = [VS[i] / DUR for i, t in Q.items() if "C" in t]
    if not c: hard.append("Clou: niet gemarkeerd.")
    elif c[0] < .70: hard.append(f"Clou valt op {c[0]:.0%} (moet in het laatste 30 %: onthulling + uitleg + eindkaart).")
    else: ok.append(f"Clou op {c[0]:.0%} van de video")
# --- length (TikTok Creator Rewards needs ≥ 60 s; YouTube Shorts ≤ 180 s)
if DUR < 60: hard.append(f"Lengte: {DUR:.1f} s inclusief eindkaart (min 60 s voor TikTok-beloning).")
elif DUR > 180: hard.append(f"Lengte: {DUR:.1f} s (YouTube Short max 180 s).")
else: ok.append(f"Lengte: {DUR:.1f} s inclusief eindkaart")

print(f"QUEST-CHECK {name}")
for s in ok: print("  OK    ", s)
for s in soft: print("  LET OP", s)
for s in hard: print("  FOUT  ", s)
print("  RESULTAAT:", "GOED" if not hard else f"AFGEKEURD ({len(hard)} fout)")
sys.exit(1 if hard else 0)
