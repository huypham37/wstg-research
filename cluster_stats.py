#!/usr/bin/env python3
"""Analyze clustering results and show statistics."""

import json
import pandas as pd
from collections import Counter

# Load latest cluster details
CLUSTER_FILE = 'test_llm_scenarios/experiment_4/cluster_details_20260203_080622.json'

with open(CLUSTER_FILE, 'r') as f:
    clusters = json.load(f)

df = pd.DataFrame(clusters)

print("=" * 60)
print("CLUSTERING STATISTICS")
print("=" * 60)

# Basic stats
print(f"\nTotal scenarios clustered: {len(df)}")
print(f"Unique runs: {df['run'].nunique()}")
print(f"Unique cluster names: {df['cluster'].nunique()}")

# Scenarios per run
print("\n--- Scenarios per run ---")
for run in sorted(df['run'].unique()):
    count = len(df[df['run'] == run])
    print(f"  Run {run}: {count} scenarios")

# Cluster frequency distribution
print("\n--- Cluster frequency (how many runs each cluster appears in) ---")
cluster_runs = df.groupby('cluster')['run'].apply(lambda x: sorted(set(x)))
cluster_freq = cluster_runs.apply(len).sort_values(ascending=False)

freq_dist = Counter(cluster_freq.values)
print(f"  Appears in 10 runs: {freq_dist.get(10, 0)} clusters")
print(f"  Appears in 6-9 runs: {sum(freq_dist.get(i, 0) for i in range(6, 10))} clusters")
print(f"  Appears in 3-5 runs: {sum(freq_dist.get(i, 0) for i in range(3, 6))} clusters")
print(f"  Appears in 1-2 runs: {sum(freq_dist.get(i, 0) for i in range(1, 3))} clusters")

# Top clusters
print("\n--- Top clusters (appear in 3+ runs) ---")
for cluster, runs in cluster_runs.items():
    if len(runs) >= 3:
        print(f"  {cluster}: {len(runs)} runs {runs}")

# Find similar cluster names (potential duplicates)
print("\n--- Potential duplicate clusters (similar names) ---")
cluster_names = df['cluster'].unique()

# Group by common keywords
keywords = ['license', 'session', 'credential', 'dicom', 'dos', 'xss', 'csrf', 
            'mitm', 'tampering', 'injection', 'exfiltration', 'escalation', 'log']

for kw in keywords:
    matches = [c for c in cluster_names if kw in c.lower()]
    if len(matches) > 1:
        print(f"\n  '{kw}' appears in {len(matches)} clusters:")
        for m in sorted(matches):
            runs = list(df[df['cluster'] == m]['run'].unique())
            print(f"    - {m} (runs: {runs})")

# Data flow analysis
print("\n--- Most common data flows ---")
if 'data_flow' in df.columns:
    flow_counts = df['data_flow'].value_counts().head(10)
    for flow, count in flow_counts.items():
        print(f"  {count}x: {flow[:60]}...")
