"""Generate deterministic synthetic ADC data, not hardware measurement."""
import csv
import random
from pathlib import Path

def generate(path: Path):
    rng = random.Random(804)
    t = 0
    rows = []
    for n in range(160):
        level = 1700 if n < 35 or n >= 120 else (3200 if n < 85 else 2400)
        adc = level + rng.randint(-55, 55)
        if n in (16, 97): adc = 4095
        if n == 55: adc = -1
        if n == 104: t += 700
        if n == 110: rows.append((t, adc))  # duplicate timestamp
        rows.append((t, adc))
        t += 100
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["sample_ms", "adc"])
        w.writerows(rows)

if __name__ == "__main__":
    generate(Path("demo-input.csv"))
