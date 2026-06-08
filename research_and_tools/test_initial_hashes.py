import csv

def godot_hash_custom(d, p_str):
    for char in p_str.encode('utf-8'):
        d = ((d * 0x1000193) & 0xFFFFFFFF) ^ char
    return d

def fnv1a_hash(d, p_str):
    for char in p_str.encode('utf-8'):
        d = ((d ^ char) * 0x1000193) & 0xFFFFFFFF
    return d

target = 1154012702 # 0x44C8D61E

print(f"Searching for keys that hash to {target} with custom/standard FNV...")

seeds = [
    0x811C9DC5,  # Standard FNV offset basis
    0,
    0x1000193,
    5381,        # DJB2 seed
]

with open("github_csvs/translations_main.csv", "r", encoding="utf-8") as f:
    reader = csv.reader(f)
    header = next(reader)
    for r_idx, row in enumerate(reader):
        col = row[0]
        # Test godot hash with different seeds
        for seed in seeds:
            if godot_hash_custom(seed, col) == target:
                print(f"MATCH (Godot, seed 0x{seed:X}): Key='{col}'")
            if fnv1a_hash(seed, col) == target:
                print(f"MATCH (FNV-1a, seed 0x{seed:X}): Key='{col}'")
