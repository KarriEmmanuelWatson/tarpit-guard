"""Score the benchmark set built by run.sh and print a summary table."""
import collections
import os
import sys

from tarpit_guard.detector import analyze_file

THRESHOLD = 55.0
BENIGN = {
    "libraries": "Popular JS libraries (minified and full builds)",
    "bundled": "Bundler output (esbuild, terser)",
    "readable": "Readable library source",
    "crypto": "Crypto / compression libraries",
    "python": "Python standard library modules",
}
TOOLS = {
    "bla": "BLA 3.7.0 (stealth, balanced, maximum, bankrupt)",
    "jso": "javascript-obfuscator 4.1.1 (4 presets)",
    "jsconfuser": "js-confuser 2.0.0 (low, medium, high)",
    "pyarmor": "PyArmor 9.3.1",
}


def main(root):
    wrong = []
    print("| Benign files (should not flag) | Files | False alarms |")
    print("|---|---:|---:|")
    for group, label in BENIGN.items():
        d = os.path.join(root, group)
        files = sorted(os.listdir(d))
        bad = [f for f in files if analyze_file(os.path.join(d, f))["score"] >= THRESHOLD]
        wrong += [f"false alarm: {group}/{f}" for f in bad]
        print(f"| {label} | {len(files)} | {len(bad)} |")
    print()
    print("| Obfuscated files (should flag) | Files | Caught |")
    print("|---|---:|---:|")
    by_tool = collections.defaultdict(list)
    d = os.path.join(root, "obfuscated")
    for f in sorted(os.listdir(d)):
        by_tool[f.split("-")[0]].append(f)
    for tool, label in TOOLS.items():
        files = by_tool.get(tool, [])
        miss = [f for f in files if analyze_file(os.path.join(d, f))["score"] < THRESHOLD]
        wrong += [f"missed: {f}" for f in miss]
        print(f"| {label} | {len(files)} | {len(files) - len(miss)} |")
    print()
    print("\n".join(wrong) if wrong else "No mistakes.")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
