
import csv
import os
import sys

path, max_avg_ms, max_err_pct = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])

with open(path, newline="") as f:
    rows = list(csv.DictReader(f))

if not rows:
    sys.exit("No samples recorded: the load test did not reach the site.")

elapsed = sorted(int(r["elapsed"]) for r in rows)
errors = sum(1 for r in rows if r["success"].lower() != "true")
count = len(rows)
avg = sum(elapsed) / count
p95 = elapsed[min(count - 1, int(count * 0.95))]
err_pct = errors * 100 / count

checks = [
    ("Average response time", f"{avg:.0f} ms", f"<= {max_avg_ms:.0f} ms", avg <= max_avg_ms),
    ("Error rate", f"{err_pct:.2f} %", f"<= {max_err_pct:g} %", err_pct <= max_err_pct),
]

lines = [
    "## Load test results",
    "",
    f"Requests: **{count}** · 95th percentile: **{p95} ms** · Max: **{elapsed[-1]} ms**",
    "",
    "| Check | Result | Limit | Status |",
    "|---|---|---|---|",
]
for name, value, limit, ok in checks:
    lines.append(f"| {name} | {value} | {limit} | {'✅ pass' if ok else '❌ fail'} |")
report = "\n".join(lines)
print(report)

summary = os.environ.get("GITHUB_STEP_SUMMARY")
if summary:
    with open(summary, "a") as f:
        f.write(report + "\n")

if not all(ok for *_, ok in checks):
    sys.exit("Load test failed: a limit was missed.")
