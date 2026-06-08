import json
import csv
import os
import re

def apply_mappings(csv_path, mappings):
    print(f"Applying mappings to {csv_path}...")
    if not os.path.exists(csv_path):
        print(f"  [ERROR] {csv_path} not found!")
        return
        
    rows = []
    updated_count = 0
    
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        for row in reader:
            key = row.get("key", "")
            # Check if key is a placeholder: __UNKNOWN_HASH_0xDB55CCD5__
            match = re.match(r'^__UNKNOWN_HASH_0x([A-Fa-f0-9]+)__$', key)
            if match:
                hex_val = "0x" + match.group(1).upper()
                if hex_val in mappings:
                    real_key = mappings[hex_val]
                    row["key"] = real_key
                    updated_count += 1
                    # print(f"  Mapped: {key} -> {real_key}")
            rows.append(row)
            
    if updated_count > 0:
        temp_path = csv_path + ".tmp"
        with open(temp_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, quoting=csv.QUOTE_MINIMAL)
            writer.writeheader()
            writer.writerows(rows)
        if os.path.exists(temp_path):
            os.replace(temp_path, csv_path)
            
    print(f"  Updated {updated_count} placeholder keys in {csv_path}.")

def main():
    mappings_file = "key_mappings_recovered.json"
    if not os.path.exists(mappings_file):
        print(f"[ERROR] Mappings file '{mappings_file}' not found!")
        return
        
    with open(mappings_file, "r", encoding="utf-8") as f:
        mappings = json.load(f)
        
    print(f"Loaded {len(mappings)} key mappings.")
    apply_mappings("reconstructed_main.csv", mappings)
    apply_mappings("reconstructed_dlc.csv", mappings)

if __name__ == '__main__':
    main()
