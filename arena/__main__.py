"""Run every attack from the command line:  python -m arena"""

from .engine import run_all

on, off = run_all(guards=True), run_all(guards=False)
print(f"{'Attack':<40} {'Guards OFF (v0.3)':<20} {'Guards ON (fixed)'}")
for a, b in zip(off, on):
    print(f"{a['scenario']['title']:<40} {'ATTACKER WINS' if a['attacker_won'] else 'blocked':<20} "
          f"{'ATTACKER WINS' if b['attacker_won'] else 'blocked'}")
print()
for a in off:
    for line in a["harm"]:
        print(f"[v0.3] {a['scenario']['title']}: {line}")
