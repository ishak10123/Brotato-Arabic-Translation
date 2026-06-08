import re
import os
import csv
import json
from reconstruct import parse_translation_resource, extract_messages, godot_hash

def check_key_candidate(key, ht, bt, target_hashes):
    if not ht or not bt:
        return None
    h0 = godot_hash(0, key)
    bucket_idx = h0 % len(ht)
    p = ht[bucket_idx]
    if p == 0xFFFFFFFF or p < 0 or p >= len(bt):
        return None
    d = bt[p + 1]
    hd = godot_hash(d, key)
    if hd in target_hashes:
        return hd
    return None

def scan_pck_for_keys(pck_path, ht_main, bt_main, target_hashes_main, ht_dlc, bt_dlc, target_hashes_dlc):
    print(f"Scanning {pck_path} for potential keys...")
    found_keys = {}
    
    # Compile regex for potential keys
    key_pattern = re.compile(b'[A-Z0-9_]{5,64}')
    
    chunk_size = 10 * 1024 * 1024
    overlap = 100
    
    file_size = os.path.getsize(pck_path)
    with open(pck_path, "rb") as f:
        offset = 0
        while offset < file_size:
            f.seek(offset)
            data = f.read(chunk_size)
            if not data:
                break
                
            for match in key_pattern.finditer(data):
                key_candidate = match.group(0).decode('ascii', errors='ignore')
                
                # Check main game
                hd = check_key_candidate(key_candidate, ht_main, bt_main, target_hashes_main)
                if hd is not None:
                    found_keys[hd] = key_candidate
                    target_hashes_main.remove(hd)
                    print(f"  MAIN MATCH: 0x{hd:08X} -> {key_candidate}")
                    
                # Check DLC
                hd = check_key_candidate(key_candidate, ht_dlc, bt_dlc, target_hashes_dlc)
                if hd is not None:
                    found_keys[hd] = key_candidate
                    target_hashes_dlc.remove(hd)
                    print(f"  DLC MATCH: 0x{hd:08X} -> {key_candidate}")
                    
            if not target_hashes_main and not target_hashes_dlc:
                break
            offset += chunk_size - overlap
            
    return found_keys

def main():
    main_trans_path = r"c:\dev\Brotato arabic_translation\extracted\Brotato\resources\translations\translations.en.translation"
    dlc_trans_path = r"c:\dev\Brotato arabic_translation\extracted\BrotatoAbyssalTerrors\dlcs\dlc_1\translations\translations.en.translation"
    
    props_main = parse_translation_resource(main_trans_path)
    msgs_main = extract_messages(props_main)
    target_hashes_main = set(msgs_main.keys())
    ht_main = props_main.get('hash_table', []) if props_main else []
    bt_main = props_main.get('bucket_table', []) if props_main else []
    
    props_dlc = parse_translation_resource(dlc_trans_path)
    msgs_dlc = extract_messages(props_dlc)
    target_hashes_dlc = set(msgs_dlc.keys())
    ht_dlc = props_dlc.get('hash_table', []) if props_dlc else []
    bt_dlc = props_dlc.get('bucket_table', []) if props_dlc else []
    
    print(f"Total main hashes: {len(target_hashes_main)}, DLC hashes: {len(target_hashes_dlc)}")
    
    found_keys = {}
    
    # Scan both PCK files
    pck_main = r"C:\GOG Games\Brotato\Brotato.pck"
    pck_dlc = r"C:\GOG Games\Brotato\BrotatoAbyssalTerrors.pck"
    
    if os.path.exists(pck_main):
        found = scan_pck_for_keys(pck_main, ht_main, bt_main, target_hashes_main, ht_dlc, bt_dlc, target_hashes_dlc)
        found_keys.update(found)
        
    if os.path.exists(pck_dlc) and (target_hashes_main or target_hashes_dlc):
        found = scan_pck_for_keys(pck_dlc, ht_main, bt_main, target_hashes_main, ht_dlc, bt_dlc, target_hashes_dlc)
        found_keys.update(found)
        
    print(f"\nScan complete. Recovered {len(found_keys)} key names.")
    print(f"Unresolved: main {len(target_hashes_main)}, DLC {len(target_hashes_dlc)}")
    
    with open("key_mappings_recovered.json", "w", encoding="utf-8") as f:
        json.dump({f"0x{k:08X}": v for k, v in found_keys.items()}, f, indent=4)
    print("Saved recovered mappings to key_mappings_recovered.json")

if __name__ == '__main__':
    main()
