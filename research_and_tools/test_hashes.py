import csv

def godot_hash(d, p_str):
    if d == 0:
        d = 0x1000193
    for char in p_str.encode('utf-8'):
        d = ((d * 0x1000193) & 0xFFFFFFFF) ^ char
    return d

print("--- Sample Keys from CSV ---")
with open("github_csvs/translations_main.csv", "r", encoding="utf-8") as f:
    reader = csv.reader(f)
    header = next(reader)
    print("CSV Header:", header)
    for i, row in enumerate(reader):
        if i < 5:
            key = row[0]
            print(f"Key: {key} -> computed hash: {godot_hash(0, key)} (hex: 0x{godot_hash(0, key):08X})")
        else:
            break

from reconstruct import parse_translation_resource, extract_messages
props = parse_translation_resource(r"c:\dev\Brotato arabic_translation\extracted\Brotato\resources\translations\translations.en.translation")
msgs = extract_messages(props)
print("\n--- Sample Hashes from translation file ---")
for i, (h, msg) in enumerate(msgs.items()):
    if i < 10:
        print(f"File Hash: {h} (hex: 0x{h:08X}) -> message: {msg[:30]}")
    else:
        break
