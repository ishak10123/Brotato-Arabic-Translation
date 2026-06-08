import csv
import re

def check():
    path = "reconstructed_main.csv"
    print(f"Reading {path}...")
    placeholders = set()
    tag_patterns = [
        r'\{\d+\}',             # e.g., {0}, {1}
        r'\[[a-zA-Z0-9_=#]+\]', # e.g., [h2], [b], [/list]
        r'\[/[a-zA-Z0-9_]+\]',
        r'\%[a-zA-Z0-9_]+',     # e.g., %s, %d
        r'\%s|\%d',
    ]
    
    combined_regex = re.compile('|'.join(tag_patterns))
    
    tag_counts = {}
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            en = row.get("en", "")
            matches = combined_regex.findall(en)
            for m in matches:
                tag_counts[m] = tag_counts.get(m, 0) + 1
                
    print(f"Found {len(tag_counts)} unique formatting/placeholder tags:")
    # Print the top 30 most common tags
    for tag, count in sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)[:30]:
        print(f"  {tag}: {count} occurrences")

if __name__ == '__main__':
    check()
