import struct
import os
from reconstruct import parse_translation_resource, godot_hash

def check():
    file_path = r"c:\dev\Brotato arabic_translation\extracted\Brotato\resources\translations\translations.en.translation"
    print(f"Loading {file_path}")
    props = parse_translation_resource(file_path)
    if not props:
        print("Failed to load translation resource")
        return
    
    hash_table = props.get('hash_table', [])
    bucket_table = props.get('bucket_table', [])
    
    target_hash = 1154012702 # 0x44C8D61E
    
    # Let's search bucket_table for target_hash
    print(f"Searching for target hash {target_hash} in bucket_table...")
    found_bucket_offset = None
    found_elem_idx = None
    
    for i in range(len(hash_table)):
        offset = hash_table[i]
        if offset == 0xFFFFFFFF or offset < 0 or offset >= len(bucket_table):
            continue
        
        b_size = bucket_table[offset]
        d = bucket_table[offset + 1]
        
        for j in range(b_size):
            elem_offset = offset + 2 + j * 4
            key = bucket_table[elem_offset]
            if key == target_hash:
                found_bucket_offset = offset
                found_elem_idx = j
                print(f"Found target hash in bucket at offset {offset}:")
                print(f"  Bucket index in hash_table: {i}")
                print(f"  Bucket size: {b_size}")
                print(f"  Bucket d (seed): {d}")
                print(f"  Element index: {j}")
                break
        if found_bucket_offset is not None:
            break
            
    if found_bucket_offset is None:
        print("Target hash not found in bucket_table!")
        return

    # Let's test the hash with ITEM_BLOOD_DONATION
    test_keys = ["ITEM_BLOOD_DONATION", "item_blood_donation", "Blood Donation"]
    d = bucket_table[found_bucket_offset + 1]
    
    for key in test_keys:
        # Check step 1: hash(0, key) % len(hash_table)
        h0 = godot_hash(0, key)
        bucket_idx = h0 % len(hash_table)
        print(f"\nTesting key: '{key}'")
        print(f"  hash(0, key) = {h0} (hex: 0x{h0:08X})")
        print(f"  hash(0, key) % len(hash_table) = {bucket_idx}")
        
        # Check step 2: hash(d, key)
        hd = godot_hash(d, key)
        print(f"  hash(d={d}, key) = {hd} (hex: 0x{hd:08X})")
        if hd == target_hash:
            print("  SUCCESS: MATCH FOUND!")
        else:
            print(f"  MISMATCH: expected {target_hash}, got {hd}")

if __name__ == '__main__':
    check()
