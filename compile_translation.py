import os
import sys
import re
import csv
import struct

def godot_hash(d, p_str):
    if d == 0:
        d = 0x1000193
    for char in p_str.encode('utf-8'):
        d = ((d * 0x1000193) & 0xFFFFFFFF) ^ char
    return d

def write_unicode_string(val):
    if not val.endswith('\x00'):
        val += '\x00'
    utf8_bytes = val.encode('utf-8')
    length = len(utf8_bytes)
    return struct.pack("<I", length) + utf8_bytes

def generate_phash_tables(keys_and_messages):
    num_keys = len(keys_and_messages)
    primes = [5, 13, 23, 47, 97, 193, 389, 769, 1543, 3079, 6151, 12289, 24593, 49157, 98317, 196613, 393241, 786433, 1572869, 3145739, 6291469, 12582917, 25165843, 50331653, 100663319, 201326611, 402653189, 805306457, 1610612741]
    
    size = primes[0]
    for p in primes:
        if p >= num_keys:
            size = p
            break
            
    buckets = [[] for _ in range(size)]
    for idx, (key, msg) in enumerate(keys_and_messages):
        h = godot_hash(0, key)
        buckets[h % size].append((idx, key, msg))
        
    hash_table = [-1] * size
    bucket_table = []
    string_data = bytearray()
    
    def add_string(msg_str):
        nonlocal string_data
        offset = len(string_data)
        # Store as uncompressed UTF-8 + null terminator
        utf8_bytes = msg_str.encode('utf-8') + b'\x00'
        string_data.extend(utf8_bytes)
        size = len(utf8_bytes)
        return offset, size
        
    for i in range(size):
        b = buckets[i]
        if not b:
            continue
            
        d = 1
        while True:
            seen = set()
            collision = False
            for idx, key, msg in b:
                hd = godot_hash(d, key)
                if hd in seen:
                    collision = True
                    break
                seen.add(hd)
            if not collision:
                break
            d += 1
            
        hash_table[i] = len(bucket_table)
        bucket_table.append(len(b))
        bucket_table.append(d)
        
        bucket_elements = []
        for idx, key, msg in b:
            hd = godot_hash(d, key)
            offset, str_len = add_string(msg)
            # comp_size = uncomp_size = str_len (uncompressed)
            bucket_elements.append((hd, offset, str_len, str_len))
            
        bucket_elements.sort(key=lambda x: x[0])
        
        for hd, offset, comp_size, uncomp_size in bucket_elements:
            signed_hd = hd if hd <= 0x7FFFFFFF else hd - 0x100000000
            bucket_table.append(signed_hd)
            bucket_table.append(offset)
            bucket_table.append(comp_size)
            bucket_table.append(uncomp_size)
            
    return hash_table, bucket_table, bytes(string_data)

def compile_csv_to_translation(csv_path, output_path, locale='tr'):
    print(f"\nCompiling {csv_path} -> {output_path} (locale={locale})...")
    if not os.path.exists(csv_path):
        print(f"[ERROR] CSV '{csv_path}' not found!")
        return False
        
    # Read translation pairs
    keys_and_messages = []
    seen_keys = set()
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            key = row.get("key", "")
            # Skip placeholders and settings that we manage manually
            if key in ["loc_keys", "LANGUAGE"] or not key:
                continue
                
            if key in seen_keys:
                print(f"[WARN] Skipping duplicate key: {key}")
                continue
            seen_keys.add(key)
                
            ar_val = row.get("ar", "")
            en_val = row.get("en", "")
            
            # Fallback to English if Arabic is missing
            val = ar_val if ar_val and ar_val.strip() else en_val
            
            keys_and_messages.append((key, val))
            
    hash_table, bucket_table, strings = generate_phash_tables(keys_and_messages)
    
    # Write RSRC file
    header = b'RSRC'
    header += struct.pack("<I", 0) # Big Endian
    header += struct.pack("<I", 0) # Use Real64
    header += struct.pack("<I", 3) # Ver Major
    header += struct.pack("<I", 7) # Ver Minor
    header += struct.pack("<I", 3) # Ver Format
    
    header += write_unicode_string('PHashTranslation')
    header += struct.pack("<Q", 0) # Import MD Offset
    header += b'\x00' * 56 # Reserved
    
    header += struct.pack("<I", 8) # String Table Size
    header += write_unicode_string('resource_local_to_scene')
    header += write_unicode_string('resource_name')
    header += write_unicode_string('messages')
    header += write_unicode_string('locale')
    header += write_unicode_string('hash_table')
    header += write_unicode_string('bucket_table')
    header += write_unicode_string('strings')
    header += write_unicode_string('script')
    
    header += struct.pack("<I", 0) # Ext Resources Size
    header += struct.pack("<I", 1) # Int Resources Size
    header += write_unicode_string('local://1')
    header += struct.pack("<Q", 268) # Offset of internal resource
    
    # Internal Resource data
    res_data = write_unicode_string('PHashTranslation')
    res_data += struct.pack("<I", 4) # Property Count: 4
    
    # Prop 0: locale (index 3)
    res_data += struct.pack("<I", 3)
    res_data += struct.pack("<I", 5) # VARIANT_STRING
    res_data += write_unicode_string(locale)
    
    # Prop 1: hash_table (index 4)
    res_data += struct.pack("<I", 4)
    res_data += struct.pack("<I", 32) # VARIANT_INT_ARRAY
    res_data += struct.pack("<I", len(hash_table))
    res_data += struct.pack(f"<{len(hash_table)}i", *hash_table)
    
    # Prop 2: bucket_table (index 5)
    res_data += struct.pack("<I", 5)
    res_data += struct.pack("<I", 32) # VARIANT_INT_ARRAY
    res_data += struct.pack("<I", len(bucket_table))
    res_data += struct.pack(f"<{len(bucket_table)}i", *bucket_table)
    
    # Prop 3: strings (index 6)
    res_data += struct.pack("<I", 6)
    res_data += struct.pack("<I", 31) # VARIANT_RAW_ARRAY
    res_data += struct.pack("<I", len(strings))
    res_data += strings
    # pad strings
    extra = 4 - (len(strings) % 4)
    if extra < 4:
        res_data += b'\x00' * extra
        
    with open(output_path, "wb") as f:
        f.write(header + res_data)
        
    print(f"[SUCCESS] Compiled translation file saved to {output_path}")
    return True

if __name__ == '__main__':
    # Test compilation
    compile_csv_to_translation("reconstructed_main.csv", "translations.ar.translation")
