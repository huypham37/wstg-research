#!/usr/bin/env python3
import os
import re
from pathlib import Path

def convert_file(file_path):
    """Convert a single markdown file to use YAML front matter."""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.split('\n')

    # Find the ID from the table (should be around line 3-5)
    test_id = None
    id_line_index = None
    for i, line in enumerate(lines[:10]):  # Check first 10 lines
        if line.startswith('|WSTG-'):
            test_id = line.strip('|').strip()
            id_line_index = i
            break

    if not test_id:
        print(f"⚠️  Could not find ID in {file_path}")
        return False

    # Find the tag line (should be after the table)
    tag_line_index = None
    tag = None
    technologies = None

    for i in range(id_line_index, min(id_line_index + 5, len(lines))):
        line = lines[i].strip()
        if line == 'TA':
            tag = 'TA'
            tag_line_index = i
            break
        elif line.startswith('TD:') or line.startswith('TD -'):
            tag = 'TD'
            # Extract technologies
            if line.startswith('TD:'):
                technologies = line[3:].strip()
            else:  # TD -
                technologies = line[4:].strip()
            tag_line_index = i
            break

    if not tag:
        print(f"⚠️  Could not find tag (TA/TD) in {file_path}")
        return False

    # Find the table start (should be before ID)
    table_start_index = None
    for i in range(max(0, id_line_index - 3), id_line_index + 1):
        if lines[i].strip().startswith('|ID'):
            table_start_index = i
            break

    if table_start_index is None:
        print(f"⚠️  Could not find table start in {file_path}")
        return False

    # Create YAML front matter
    yaml_lines = ['---', f'id: {test_id}', f'tag: {tag}']
    if technologies:
        yaml_lines.append(f'technologies: {technologies}')
    yaml_lines.append('---')

    # Reconstruct the file
    # Keep everything before the table
    new_lines = lines[:table_start_index]
    # Add YAML front matter
    new_lines.extend(yaml_lines)
    # Add everything after the tag line
    new_lines.extend(lines[tag_line_index + 1:])

    # Write back
    new_content = '\n'.join(new_lines)
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)

    return True

def main():
    """Convert all markdown files in wstg-tests directory."""
    base_dir = Path('/home/huypham/project/wstg-research/wstg-tests')

    # Find all .md files
    md_files = list(base_dir.rglob('*.md'))

    print(f"Found {len(md_files)} markdown files")
    print("=" * 60)

    success_count = 0
    failed_files = []

    for md_file in sorted(md_files):
        try:
            if convert_file(md_file):
                success_count += 1
                print(f"✓ {md_file.name}")
            else:
                failed_files.append(md_file)
        except Exception as e:
            print(f"✗ {md_file.name}: {e}")
            failed_files.append(md_file)

    print("=" * 60)
    print(f"\nConversion complete!")
    print(f"✓ Success: {success_count}/{len(md_files)}")

    if failed_files:
        print(f"✗ Failed: {len(failed_files)}")
        print("\nFailed files:")
        for f in failed_files:
            print(f"  - {f}")

if __name__ == '__main__':
    main()
