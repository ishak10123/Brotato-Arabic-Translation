import csv

search_text = "Do nothing"
found = False

def search_in_csv(path):
    print(f"\nSearching in {path}...")
    found = False
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        for i, row in enumerate(reader):
            if any(search_text.lower() in str(col).lower() for col in row):
                # Print only key and english, converting to ascii-safe representation
                safe_key = row[0].encode('ascii', errors='replace').decode('ascii')
                safe_en = row[1].encode('ascii', errors='replace').decode('ascii') if len(row) > 1 else ""
                print(f"Row {i}: Key='{safe_key}', English='{safe_en}'")
                h = 0x1000193
                for char in row[0].encode('utf-8'):
                    h = ((h * 0x1000193) & 0xFFFFFFFF) ^ char
                print(f"Key: '{row[0]}' -> godot_hash: {h} (hex: 0x{h:08X})")
                found = True
    return found

search_text = "Blood Donation"
found_main = search_in_csv("github_csvs/translations_main.csv")
found_dlc = search_in_csv("github_csvs/translations_dlc.csv")
if not found_main and not found_dlc:
    print(f"Could not find '{search_text}' in any CSV")
