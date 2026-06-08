import csv

def godot_hash(d, p_str):
    if d == 0:
        d = 0x1000193
    for char in p_str.encode('utf-8'):
        d = ((d * 0x1000193) & 0xFFFFFFFF) ^ char
    return d

target_hash = 1154012702 # 0x44C8D61E

print(f"Searching for string that hashes to {target_hash} (hex: 0x{target_hash:08X})...")

def search_target(path):
    print(f"Searching in {path}...")
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        for r_idx, row in enumerate(reader):
            for c_idx, col in enumerate(row):
                # Test original
                if godot_hash(0, col) == target_hash:
                    print(f"MATCH FOUND (original): Row {r_idx}, Col {c_idx} ('{header[c_idx]}') -> '{col}'")
                    return True
                # Test lowercase
                if godot_hash(0, col.lower()) == target_hash:
                    print(f"MATCH FOUND (lowercase): Row {r_idx}, Col {c_idx} ('{header[c_idx]}') -> '{col}'")
                    return True
                # Test uppercase
                if godot_hash(0, col.upper()) == target_hash:
                    print(f"MATCH FOUND (uppercase): Row {r_idx}, Col {c_idx} ('{header[c_idx]}') -> '{col}'")
                    return True
    return False

found = search_target("github_csvs/translations_main.csv")
if not found:
    found = search_target("github_csvs/translations_dlc.csv")
if not found:
    print("No match found in any CSV file with any case variation")
