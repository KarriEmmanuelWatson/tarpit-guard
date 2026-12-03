"""Compare tarpit-guard with obfuscation-detector on the JavaScript files built by run.sh.

obfuscation-detector names obfuscation types instead of giving a yes/no
verdict, so any detection counts as "flagged". It only reads JavaScript.
"""
import collections
import json
import os
import shutil
import subprocess
import sys

from tarpit_guard.detector import analyze_file

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = {"bla": "BLA", "jso": "javascript-obfuscator", "jsconfuser": "js-confuser"}


WORK = os.path.join(HERE, "work")


def od_flags(path):
    # Node resolves imports next to the script, so run a copy inside work/
    # where run.sh installed obfuscation-detector.
    out = subprocess.run(
        ["node", os.path.join(WORK, "od_detect.mjs"), os.path.abspath(path)],
        capture_output=True, text=True, timeout=300, check=True,
    ).stdout
    return bool(json.loads(out))


def main(root):
    shutil.copy(os.path.join(HERE, "od_detect.mjs"), WORK)
    caught = collections.defaultdict(lambda: [0, 0, 0])  # tarpit-guard, od, total
    normal = [0, 0, 0]
    for group in sorted(os.listdir(root)):
        for name in sorted(os.listdir(os.path.join(root, group))):
            if name.endswith(".py"):
                continue
            path = os.path.join(root, group, name)
            tg = analyze_file(path)["score"] >= 55
            od = od_flags(path)
            row = caught[name.split("-")[0]] if group == "obfuscated" else normal
            row[0] += tg
            row[1] += od
            row[2] += 1
    print("| | tarpit-guard | obfuscation-detector |")
    print("|---|---:|---:|")
    allc = [0, 0, 0]
    for key, label in TOOLS.items():
        t, o, n = caught[key]
        allc = [allc[0] + t, allc[1] + o, allc[2] + n]
        print(f"| {label} caught | {t}/{n} | {o}/{n} |")
    print(f"| **All obfuscated caught** | **{allc[0]}/{allc[2]}** | **{allc[1]}/{allc[2]}** |")
    print(f"| **Normal files wrongly flagged** | **{normal[0]}/{normal[2]}** | **{normal[1]}/{normal[2]}** |")


if __name__ == "__main__":
    main(sys.argv[1])
