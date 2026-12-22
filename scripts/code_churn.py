import json
import subprocess
import sys
from collections import defaultdict

days = int(sys.argv[1]) if len(sys.argv) > 1 else 30
cmd = ["git", "log", f"--since={days}.days", "--numstat", "--pretty=format:%H"]
out = subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT)

stats = defaultdict(lambda: {"added": 0, "deleted": 0, "commits": 0})
for line in out.splitlines():
    parts = line.split("\t")
    if len(parts) == 3:
        add_s, del_s, path = parts
        added = int(add_s) if add_s.isdigit() else 0
        deleted = int(del_s) if del_s.isdigit() else 0
        stats[path]["added"] += added
        stats[path]["deleted"] += deleted
        stats[path]["commits"] += 1

ranked = sorted(
    (
        {
            "file": path,
            "churn": d["added"] + d["deleted"],
            "added": d["added"],
            "deleted": d["deleted"],
            "commits": d["commits"],
        }
        for path, d in stats.items()
    ),
    key=lambda x: x["churn"],
    reverse=True,
)

report = {"window_days": days, "total_files": len(ranked), "files": ranked[:15]}
print(json.dumps(report, indent=2, ensure_ascii=False))
