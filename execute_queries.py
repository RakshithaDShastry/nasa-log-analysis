#!/usr/bin/env python3
import os
import sys
import time
import subprocess
import csv

HIVE_META_DIR = "/home/rakshitha/hive_meta"
QUERIES_DIR = "/home/rakshitha/project/queries"
RESULTS_DIR = "/home/rakshitha/project/results"

os.makedirs(RESULTS_DIR, exist_ok=True)

for i in range(1, 9):
    hql_file = os.path.join(QUERIES_DIR, f"q{i}.hql")
    csv_file = os.path.join(RESULTS_DIR, f"q{i}.csv")
    
    print(f"[{time.strftime('%X')}] Running q{i} ({hql_file})...", flush=True)
    t0 = time.time()
    
    cmd = ["hive", "-S", "-f", hql_file]
    proc = subprocess.Popen(
        cmd,
        cwd=HIVE_META_DIR,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    stdout, stderr = proc.communicate()
    
    if proc.returncode != 0:
        print(f"Error executing q{i} (exit code {proc.returncode}):\n{stderr}", flush=True)
        sys.exit(proc.returncode)
        
    lines = [l for l in stdout.splitlines() if l.strip()]
    with open(csv_file, "w", newline="", encoding="utf-8") as f_out:
        writer = csv.writer(f_out)
        for line in lines:
            writer.writerow(line.split("\t"))
            
    elapsed = time.time() - t0
    print(f"[{time.strftime('%X')}] Done q{i} in {elapsed:.1f}s -> {len(lines)} lines written to {csv_file}", flush=True)

print("All queries completed successfully!")

