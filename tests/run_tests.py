"""Run the validation cases, save real logs and write the validation record."""
import csv
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(source, output):
    command = ["src/sensor_interface.py", source, output]
    done = subprocess.run([sys.executable, *command], cwd=ROOT,
                          capture_output=True, text=True)
    log = f"$ python {' '.join(command)}\n{done.stdout}{done.stderr}exit={done.returncode}\n"
    return log, done.stdout.strip().replace("\n", " | ") + f" | exit={done.returncode}"


IN = "tests/inputs/synthetic_"
# id, name, [(input, output)], expected result for each run
CASES = [
    ("T01", "Normal input", [("data/practice-data.csv", "output/processed-data.csv")],
     ["accepted=24 rejected=0 alarms=13 | exit=0"]),
    ("T02", "Missing or empty input",
     [(IN + "empty.csv", "output/t02a.csv"), (IN + "missing_value.csv", "output/t02b.csv")],
     ["ERROR: input is empty | exit=2",
      "REJECTED record 1 (SAMPLE-9001): missing value | accepted=0 rejected=1 alarms=0 | exit=1"]),
    ("T03", "Constraint violation", [(IN + "violation.csv", "output/t03.csv")],
     ["REJECTED record 1 (SAMPLE-9002): value outside 0..100 V | "
      "REJECTED record 2 (SAMPLE-9003): unknown sensor | accepted=0 rejected=2 alarms=0 | exit=1"]),
    ("T04", "Value equal to threshold", [(IN + "boundary.csv", "output/t04.csv")],
     ["accepted=1 rejected=0 alarms=0 | exit=0"]),
    ("T05", "JSON input", [("data/mock-input.json", "output/t05.csv")],
     ["accepted=24 rejected=0 alarms=13 | exit=0"]),
]

rows = []
for test_id, name, runs, expected in CASES:
    results = [run(*r) for r in runs]
    evidence = f"evidence/{test_id}.log"
    (ROOT / evidence).write_text("".join(log for log, _ in results), encoding="utf-8")
    observed = [summary for _, summary in results]
    passed = observed == expected
    if test_id == "T05" and passed:
        passed = ((ROOT / "output/t05.csv").read_bytes()
                  == (ROOT / "output/processed-data.csv").read_bytes())
    rows.append([test_id, name, " ;; ".join(expected), " ;; ".join(observed),
                 "PASS" if passed else "FAIL", evidence])

with (ROOT / "evidence/validation-results.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
    writer.writerows(rows)

for temp in (ROOT / "output").glob("t0*.csv"):
    temp.unlink()

for row in rows:
    print(row[0], row[1], row[4])
sys.exit(any(row[4] != "PASS" for row in rows))
