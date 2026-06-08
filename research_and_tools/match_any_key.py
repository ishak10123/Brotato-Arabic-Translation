import csv
from reconstruct import parse_translation_resource, extract_messages

def godot_hash(d, p_str):
    if d == 0:
        d = 0x1000193
    for char in p_str.encode('utf-8'):
        d = ((d * 0x1000193) & 0xFFFFFFFF) ^ char
    return d

print("Loading hashes from translation file...")
props = parse_translation_resource(r"c:\dev\Brotato arabic_translation\extracted\Brotato\resources\translations\translations.en.translation")
msgs = extract_messages(props)
file_hashes = set(msgs.keys())
print(f"Loaded {len(file_hashes)} hashes.")

print("Loading keys from CSV...")
csv_keys = []
with open("github_csvs/translations_main.csv", "r", encoding="utf-8") as f:
    reader = csv.reader(f)
    next(reader) # skip header
    for row in reader:
        if row:
            csv_keys.append(row[0])
print(f"Loaded {len(csv_keys)} keys.")

print("Checking matches...")
matched = []
for key in csv_keys:
    h = godot_hash(0, key)
    if h in file_hashes:
        matched.append((key, h))

print(f"Total matches: {len(matched)}")
if matched:
    print("Sample matches:")
    for k, h in matched[:10]:
        print(f" - Key: '{k}' -> Hash: {h} (hex: 0x{h:08X}) -> msg: '{msgs[h][:30]}'")
else:
    print("No matches! Let's print 5 hashes from file and 5 computed hashes:")
    print("File hashes:")
    for h in list(file_hashes)[:5]:
        print(f"  {h} (hex: 0x{h:08X})")
    print("Computed hashes:")
    for k in csv_keys[:5]:
        ch = godot_hash(0, k)
        print(f"  '{k}' -> {ch} (hex: 0x{ch:08X})")
