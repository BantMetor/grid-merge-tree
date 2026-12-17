"""Run from a checkout with a C++17 compiler. Never overwrite the recorded data."""
import argparse
import csv
import os
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
os.chdir(root)
out = Path("build")
out.mkdir(exist_ok=True)
args = argparse.ArgumentParser()
args.add_argument("--benchmark",action="store_true",help="also build and compare fresh traces")
opts = args.parse_args()


def build(path, name, *flags):
    exe = (out/(name+(".exe" if os.name=="nt" else ""))).resolve()
    subprocess.run([os.environ.get("CXX","g++"),"-std=c++17","-Iinclude","-Wall","-Wextra",
                    "-Wpedantic",*flags,path,"-o",str(exe)],check=True)
    return str(exe)


def command(*argv):
    return subprocess.check_output(argv,text=True).strip()


def load(path):
    with Path(path).open(encoding="utf-8-sig") as f:
        records = list(csv.DictReader(f))
    for row in records:
        del row["build_ms"], row["us_per_op"]
    return records


if command(build("example.cpp","example","-O2")) != "107":
    raise RuntimeError("example result")
print("Example OK",flush=True)
subprocess.run([build("tests/check.cpp","check","-O2","-D_GLIBCXX_ASSERTIONS")],check=True)
geometry = command(sys.executable,"tests/geometry.py")
print(geometry,flush=True)
if geometry != Path("tests/geometry.txt").read_text(encoding="utf8").strip():
    raise RuntimeError("geometry output differs")
subprocess.run([sys.executable,"experiments/summary.py"],check=True)
if opts.benchmark:
    exe = build("experiments/bench.cpp","bench","-O3","-DNDEBUG")
    dest = out/"results.csv"
    with dest.open("wb") as f:
        subprocess.run([exe],check=True,stdout=f)
    if load(dest) != load("experiments/results.csv"):
        raise RuntimeError("benchmark fields differ, inspect build/results.csv")
    print("All deterministic fields agree. Timings are in build/results.csv.")
print("Checks passed.")
