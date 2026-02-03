#!/usr/bin/env python3
"""
Count tokens in WSTG thin version files.
Uses tiktoken to count tokens for various models (GPT-4, Claude, etc.)
"""

import os
from pathlib import Path
import tiktoken


def count_tokens_in_file(file_path, encoding):
    """Count tokens in a single file."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        return len(encoding.encode(content))
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return 0


def count_tokens_in_directory(directory, encoding_name="cl100k_base"):
    """
    Count tokens in all markdown files in a directory.

    encoding_name options:
    - 'cl100k_base': GPT-4, GPT-3.5-turbo, text-embedding-ada-002
    - 'p50k_base': Codex models, text-davinci-002, text-davinci-003
    - 'r50k_base': GPT-3 models like davinci
    """
    encoding = tiktoken.get_encoding(encoding_name)

    directory = Path(directory)
    if not directory.exists():
        print(f"Error: Directory {directory} does not exist")
        return

    # Find all markdown files
    md_files = list(directory.glob("**/*.md"))

    total_tokens = 0
    file_stats = []
    category_stats = {}

    for md_file in sorted(md_files):
        tokens = count_tokens_in_file(md_file, encoding)
        total_tokens += tokens

        rel_path = md_file.relative_to(directory)
        category = rel_path.parts[0] if len(rel_path.parts) > 1 else "root"

        file_stats.append(
            {"path": str(rel_path), "tokens": tokens, "category": category}
        )

        # Track by category
        if category not in category_stats:
            category_stats[category] = {"count": 0, "tokens": 0}
        category_stats[category]["count"] += 1
        category_stats[category]["tokens"] += tokens

    return {
        "total_files": len(md_files),
        "total_tokens": total_tokens,
        "file_stats": file_stats,
        "category_stats": category_stats,
        "encoding": encoding_name,
    }


def format_number(n):
    """Format number with commas."""
    return f"{n:,}"


def main():
    base_dir = Path(__file__).parent
    thin_dir = base_dir / "wstg-tests-thin"

    print("=" * 70)
    print("TOKEN COUNT ANALYSIS - WSTG Thin Version")
    print("=" * 70)
    print()

    # Count with cl100k_base (GPT-4, Claude)
    results = count_tokens_in_directory(thin_dir, "cl100k_base")

    if not results:
        return

    print(f"Encoding: {results['encoding']} (GPT-4, GPT-3.5-turbo, Claude)")
    print(f"Total Files: {results['total_files']}")
    print(f"Total Tokens: {format_number(results['total_tokens'])}")
    print()

    # Category breakdown
    print("=" * 70)
    print("TOKENS BY CATEGORY")
    print("=" * 70)
    print(f"{'Category':<15} {'Files':>8} {'Tokens':>12} {'Avg/File':>12}")
    print("-" * 70)

    for category in sorted(results["category_stats"].keys()):
        stats = results["category_stats"][category]
        avg = stats["tokens"] // stats["count"] if stats["count"] > 0 else 0
        print(
            f"{category:<15} {stats['count']:>8} {format_number(stats['tokens']):>12} {format_number(avg):>12}"
        )

    print("-" * 70)
    avg_per_file = (
        results["total_tokens"] // results["total_files"]
        if results["total_files"] > 0
        else 0
    )
    print(
        f"{'TOTAL':<15} {results['total_files']:>8} {format_number(results['total_tokens']):>12} {format_number(avg_per_file):>12}"
    )
    print()

    # Top 10 largest files
    print("=" * 70)
    print("TOP 10 LARGEST FILES (by token count)")
    print("=" * 70)
    sorted_files = sorted(
        results["file_stats"], key=lambda x: x["tokens"], reverse=True
    )[:10]

    for i, file_stat in enumerate(sorted_files, 1):
        print(
            f"{i:2}. {file_stat['path']:<50} {format_number(file_stat['tokens']):>8} tokens"
        )

    print()

    # Cost estimation (example rates)
    print("=" * 70)
    print("ESTIMATED COSTS (using sample API rates)")
    print("=" * 70)
    print("GPT-4 Turbo (input):  $0.01 / 1K tokens")
    gpt4_cost = (results["total_tokens"] / 1000) * 0.01
    print(f"  → ${gpt4_cost:.4f} to process entire thin corpus")
    print()
    print("GPT-3.5 Turbo (input): $0.0005 / 1K tokens")
    gpt35_cost = (results["total_tokens"] / 1000) * 0.0005
    print(f"  → ${gpt35_cost:.4f} to process entire thin corpus")
    print()
    print("Claude 3.5 Sonnet (input): $0.003 / 1K tokens")
    claude_cost = (results["total_tokens"] / 1000) * 0.003
    print(f"  → ${claude_cost:.4f} to process entire thin corpus")
    print()

    # Export to CSV
    csv_path = base_dir / "token_stats.csv"
    with open(csv_path, "w", encoding="utf-8") as f:
        f.write("Category,File,Tokens\n")
        for stat in sorted(
            results["file_stats"], key=lambda x: (x["category"], x["path"])
        ):
            f.write(f"{stat['category']},{stat['path']},{stat['tokens']}\n")

    print(f"Detailed stats exported to: {csv_path}")
    print()


if __name__ == "__main__":
    main()
