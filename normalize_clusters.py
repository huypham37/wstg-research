#!/usr/bin/env python3
"""Normalize cluster names using semantic similarity via LLM."""

import json
import re
import time
import pandas as pd
import lmstudio as lms

# Config
CLUSTER_FILE = 'test_llm_scenarios/experiment_4/cluster_details_20260203_080622.json'
OUTPUT_FILE = 'test_llm_scenarios/experiment_4/cluster_normalized.json'
SUMMARY_FILE = 'test_llm_scenarios/experiment_4/cluster_summary_normalized.csv'

MODEL = 'openai/gpt-oss-20b'
TEMPERATURE = 0.1
CONTEXT_LENGTH = 32_000

# Load clusters
with open(CLUSTER_FILE, 'r') as f:
    clusters = json.load(f)

df = pd.DataFrame(clusters)
unique_clusters = sorted(df['cluster'].unique())

print(f"Loaded {len(clusters)} scenarios with {len(unique_clusters)} unique cluster names")

# Build normalization prompt
NORMALIZE_PROMPT = f'''
You are a security analyst normalizing attack pattern names.

## Cluster Names to Normalize

Here are {len(unique_clusters)} cluster names from security scenario analysis:

{chr(10).join(f"- {c}" for c in unique_clusters)}

## Task

Group these into 10-15 CANONICAL attack pattern categories based on semantic similarity.

Use these canonical names:
- dos_resource_exhaustion
- session_hijacking
- credential_theft
- license_server_attack
- dicom_tampering
- dicom_exfiltration
- privilege_escalation
- log_tampering
- data_exfiltration
- mitm_interception
- xss_csrf_attack
- sql_injection
- unauthorized_access
- config_tampering

## Output Format

Return a JSON object mapping each original cluster name to its canonical name:

```json
{{
  "original_cluster_name": "canonical_name",
  "license_server_hijacking": "license_server_attack",
  "license_spoofing": "license_server_attack",
  ...
}}
```

Output ONLY valid JSON, no explanation.
'''

# Call LLM
print(f"\nLoading model: {MODEL}")
model = lms.llm(MODEL, config={'contextLength': CONTEXT_LENGTH})

print("Sending normalization request...")
t0 = time.time()
resp = model.respond(NORMALIZE_PROMPT, config={'temperature': TEMPERATURE, 'maxTokens': 4000})
elapsed = round(time.time() - t0, 2)
print(f"Completed in {elapsed}s")

model.unload()

# Parse response
resp_text = str(resp)

# Extract JSON
json_match = re.search(r'```json\s*([\s\S]*?)\s*```', resp_text)
if json_match:
    json_str = json_match.group(1)
else:
    json_match = re.search(r'\{[\s\S]*\}', resp_text)
    if json_match:
        json_str = json_match.group(0)
    else:
        print("ERROR: Could not parse JSON")
        print(resp_text[:1000])
        exit(1)

try:
    mapping = json.loads(json_str)
except json.JSONDecodeError as e:
    print(f"JSON parse error: {e}")
    print(json_str[:500])
    exit(1)

print(f"\nGot mapping for {len(mapping)} clusters")

# Apply normalization
df['cluster_normalized'] = df['cluster'].map(lambda c: mapping.get(c, c))

# Save normalized clusters
normalized = df.to_dict('records')
with open(OUTPUT_FILE, 'w') as f:
    json.dump(normalized, f, indent=2)
print(f"Saved normalized clusters: {OUTPUT_FILE}")

# Generate summary
cluster_runs = df.groupby('cluster_normalized')['run'].apply(lambda x: sorted(set(x))).reset_index()
cluster_runs['num_runs'] = cluster_runs['run'].apply(len)
cluster_runs['runs_list'] = cluster_runs['run'].apply(lambda x: ', '.join(map(str, x)))
cluster_runs = cluster_runs.drop(columns=['run'])

cluster_counts = df.groupby('cluster_normalized').size().reset_index(name='total_scenarios')
summary = cluster_runs.merge(cluster_counts, on='cluster_normalized')
summary = summary.sort_values('num_runs', ascending=False)

# Classify
def classify(n):
    if n >= 6:
        return 'MAJORITY'
    elif n <= 2:
        return 'OUTLIER'
    return 'MEDIUM'

summary['category'] = summary['num_runs'].apply(classify)

summary.to_csv(SUMMARY_FILE, index=False)
print(f"Saved summary: {SUMMARY_FILE}")

# Print results
print("\n" + "=" * 60)
print("NORMALIZED CLUSTER SUMMARY")
print("=" * 60)

print(f"\nReduced from {len(unique_clusters)} to {df['cluster_normalized'].nunique()} clusters")

print("\n--- MAJORITY (6+ runs) ---")
majority = summary[summary['category'] == 'MAJORITY']
for _, row in majority.iterrows():
    print(f"  ✓ {row['cluster_normalized']}: {row['num_runs']}/10 runs, {row['total_scenarios']} scenarios")

print("\n--- MEDIUM (3-5 runs) ---")
medium = summary[summary['category'] == 'MEDIUM']
for _, row in medium.iterrows():
    print(f"  ~ {row['cluster_normalized']}: {row['num_runs']}/10 runs, {row['total_scenarios']} scenarios")

print("\n--- OUTLIER (1-2 runs) ---")
outliers = summary[summary['category'] == 'OUTLIER']
for _, row in outliers.iterrows():
    print(f"  ? {row['cluster_normalized']}: {row['num_runs']}/10 runs, {row['total_scenarios']} scenarios")
