import os
import struct
import csv

# Smaz decompression codebook
smaz_rcb = [
    " ", "the", "e", "t", "a", "of", "o", "and", "i", "n", "s", "e ", "r", " th",
    " t", "in", "he", "th", "h", "he ", "to", "\r\n", "l", "s ", "d", " a", "an",
    "er", "c", " o", "d ", "on", " of", "re", "of ", "t ", ", ", "is", "u", "at",
    "   ", "n ", "or", "which", "f", "m", "as", "it", "that", "\n", "was", "en",
    "  ", " w", "es", " an", " i", "\r", "f ", "g", "p", "nd", " s", "nd ", "ed ",
    "w", "ed", "http://", "for", "te", "ing", "y ", "The", " c", "ti", "r ", "his",
    "st", " in", "ar", "nt", ",", " to", "y", "ng", " h", "with", "le", "al", "to ",
    "b", "ou", "be", "were", " b", "se", "o ", "ent", "ha", "ng ", "their", "\"",
    "hi", "from", " f", "in ", "de", "ion", "me", "v", ".", "ve", "all", "re ",
    "ri", "ro", "is ", "co", "f t", "are", "ea", ". ", "her", " m", "er ", " p",
    "es ", "by", "they", "di", "ra", "ic", "not", "s, ", "d t", "at ", "ce", "la",
    "h ", "ne", "as ", "tio", "on ", "n t", "io", "we", " a ", "om", ", a", "s o",
    "ur", "li", "ll", "ch", "had", "this", "e t", "g ", "e\r\n", " wh", "ere",
    " co", "e o", "a ", "us", " d", "ss", "\n\r\n", "\r\n\r", "=\"", " be", " e",
    "s a", "ma", "one", "t t", "or ", "but", "el", "so", "l ", "e s", "s,", "no",
    "ter", " wa", "iv", "ho", "e a", " r", "hat", "s t", "ns", "ch ", "wh", "tr",
    "ut", "/", "have", "ly ", "ta", " ha", " on", "tha", "-", " l", "ati", "en ",
    "pe", " re", "there", "ass", "si", " fo", "wa", "ec", "our", "who", "its", "z",
    "fo", "rs", ">", "ot", "un", "<", "im", "th ", "nc", "ate", "><", "ver", "ad",
    " we", "ly", "ee", " n", "id", " cl", "ac", "il", "</", "rt", " wi", "div",
    "e, ", " it", "whi", " ma", "ge", "x", "e c", "men", ".com"
]

def smaz_decompress(data: bytes) -> bytes:
    out = bytearray()
    i = 0
    while i < len(data):
        val = data[i]
        if val == 254:
            if i + 1 < len(data):
                out.append(data[i+1])
            i += 2
        elif val == 255:
            if i + 1 < len(data):
                length = data[i+1] + 1
                out.extend(data[i+2 : i+2+length])
                i += 2 + length
            else:
                i += 2
        else:
            if val < len(smaz_rcb):
                out.extend(smaz_rcb[val].encode('ascii'))
            i += 1
    return bytes(out)

def godot_hash(d, p_str):
    if d == 0:
        d = 0x1000193
    for char in p_str.encode('utf-8'):
        d = ((d * 0x1000193) & 0xFFFFFFFF) ^ char
    return d

def read_unicode_string(f):
    len_bytes = f.read(4)
    if not len_bytes:
        return ""
    length = struct.unpack("<I", len_bytes)[0]
    if length == 0:
        return ""
    string_bytes = f.read(length)
    val = string_bytes.decode('utf-8', errors='replace')
    if val.endswith('\x00'):
        val = val[:-1]
    return val

def parse_translation_resource(file_path):
    if not os.path.exists(file_path):
        return None
    
    with open(file_path, 'rb') as f:
        magic = f.read(4)
        if magic != b'RSRC':
            return None
        
        # Header info
        big_endian = struct.unpack("<I", f.read(4))[0]
        use_real64 = struct.unpack("<I", f.read(4))[0]
        ver_major = struct.unpack("<I", f.read(4))[0]
        ver_minor = struct.unpack("<I", f.read(4))[0]
        ver_format = struct.unpack("<I", f.read(4))[0]
        
        resource_type = read_unicode_string(f)
        importmd_ofs = struct.unpack("<Q", f.read(8))[0]
        f.read(56) # skip 14 reserved fields
        
        string_table_size = struct.unpack("<I", f.read(4))[0]
        string_map = []
        for _ in range(string_table_size):
            string_map.append(read_unicode_string(f))
            
        ext_resources_size = struct.unpack("<I", f.read(4))[0]
        for _ in range(ext_resources_size):
            read_unicode_string(f)
            read_unicode_string(f)
            
        int_resources_size = struct.unpack("<I", f.read(4))[0]
        internal_resources = []
        for _ in range(int_resources_size):
            int_path = read_unicode_string(f)
            int_offset = struct.unpack("<Q", f.read(8))[0]
            internal_resources.append((int_path, int_offset))
            
        def get_string():
            idx = struct.unpack("<I", f.read(4))[0]
            if idx & 0x80000000:
                length = idx & 0x7FFFFFFF
                s = f.read(length).decode('utf-8', errors='replace')
                if s.endswith('\x00'):
                    s = s[:-1]
                return s
            else:
                return string_map[idx]
                
        def parse_variant():
            type_val = struct.unpack("<I", f.read(4))[0]
            if type_val == 2:  # VARIANT_BOOL
                return struct.unpack("<I", f.read(4))[0] != 0
            elif type_val == 3:  # VARIANT_INT
                return struct.unpack("<i", f.read(4))[0]
            elif type_val == 5:  # VARIANT_STRING
                return read_unicode_string(f)
            elif type_val == 31:  # VARIANT_RAW_ARRAY
                length = struct.unpack("<I", f.read(4))[0]
                data = f.read(length)
                extra = 4 - (length % 4)
                if extra < 4:
                    f.read(extra)
                return data
            elif type_val == 32:  # VARIANT_INT_ARRAY
                length = struct.unpack("<I", f.read(4))[0]
                data = struct.unpack(f"<{length}I", f.read(length * 4))
                return list(data)
            else:
                return None

        # Seek to internal resource data
        if not internal_resources:
            return None
            
        f.seek(internal_resources[0][1])
        res_class = read_unicode_string(f)
        prop_count = struct.unpack("<I", f.read(4))[0]
        
        properties = {}
        for _ in range(prop_count):
            prop_name = get_string()
            prop_val = parse_variant()
            properties[prop_name] = prop_val
            
        return properties

def extract_messages(properties):
    if not properties:
        return {}
    hash_table = properties.get('hash_table', [])
    bucket_table = properties.get('bucket_table', [])
    strings = properties.get('strings', b'')
    
    messages = {}
    for i in range(len(hash_table)):
        offset = hash_table[i]
        if offset == 0xFFFFFFFF or offset < 0 or offset >= len(bucket_table):
            continue
        
        b_size = bucket_table[offset]
        d = bucket_table[offset + 1]
        
        for j in range(b_size):
            elem_offset = offset + 2 + j * 4
            if elem_offset + 3 >= len(bucket_table):
                break
            key = bucket_table[elem_offset]
            str_offset = bucket_table[elem_offset + 1]
            comp_size = bucket_table[elem_offset + 2]
            uncomp_size = bucket_table[elem_offset + 3]
            
            if comp_size == uncomp_size:
                decompressed = strings[str_offset : str_offset + comp_size]
            else:
                compressed_data = strings[str_offset : str_offset + comp_size]
                decompressed = smaz_decompress(compressed_data)
            try:
                msg = decompressed.decode('utf-8')
            except Exception:
                msg = decompressed.decode('utf-8', errors='replace')
            if msg.endswith('\x00'):
                msg = msg[:-1]
            messages[key] = msg
            
    return messages

def load_keys_from_csv(csv_path):
    keys = []
    if not os.path.exists(csv_path):
        print("CSV path does not exist:", csv_path)
        return keys
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader, None)
        for row in reader:
            if row:
                keys.append(row[0])
    return keys

def get_message_for_key(key, properties, messages):
    if not properties or not messages:
        return "", None
    hash_table = properties.get('hash_table', [])
    bucket_table = properties.get('bucket_table', [])
    if not hash_table or not bucket_table:
        return "", None
    
    h0 = godot_hash(0, key)
    bucket_idx = h0 % len(hash_table)
    p = hash_table[bucket_idx]
    if p == 0xFFFFFFFF or p < 0 or p >= len(bucket_table):
        return "", None
    
    d = bucket_table[p + 1]
    hd = godot_hash(d, key)
    return messages.get(hd, ""), hd

def reconstruct_catalog(keys, translations_dir, prefix):
    languages = ['en', 'de', 'es', 'fr', 'it', 'ja', 'ko', 'pl', 'pt', 'ru', 'tr', 'zh', 'zh_TW']
    extracted_data = {} # lang -> { hash -> message }
    extracted_properties = {} # lang -> properties
    
    for lang in languages:
        file_path = os.path.join(translations_dir, f"{prefix}.{lang}.translation")
        if os.path.exists(file_path):
            print(f"Parsing {lang} translation from {file_path}...")
            props = parse_translation_resource(file_path)
            msgs = extract_messages(props)
            extracted_data[lang] = msgs
            extracted_properties[lang] = props
            print(f" - Loaded {len(msgs)} messages.")
        else:
            print(f"Warning: {lang} translation file not found: {file_path}")
            extracted_data[lang] = {}
            extracted_properties[lang] = {}

    # Gather all hashes by lang
    all_hashes = set() # set of (lang, hd)
    for lang in languages:
        for hd in extracted_data[lang].keys():
            all_hashes.add((lang, hd))
        
    print(f"Total unique language-hash pairs found: {len(all_hashes)}")
    print(f"Total keys loaded from GitHub CSV: {len(keys)}")
    
    reconstructed_rows = []
    mapped_count = 0
    
    # First write the keys we know about, in their original order
    for key in keys:
        row = {'key': key}
        has_val = False
        for lang in languages:
            props = extracted_properties[lang]
            msgs = extracted_data[lang]
            val, hd = get_message_for_key(key, props, msgs)
            row[lang] = val
            if val != "":
                has_val = True
                if hd is not None:
                    all_hashes.discard((lang, hd))
        
        # Only write if it actually has at least one translation in the game
        if has_val:
            reconstructed_rows.append(row)
            mapped_count += 1
            
    # Now group the remaining hashes we couldn't resolve
    remaining_by_hd = {} # hd -> {lang: val}
    for lang, hd in all_hashes:
        if hd not in remaining_by_hd:
            remaining_by_hd[hd] = {}
        remaining_by_hd[hd][lang] = extracted_data[lang].get(hd, "")
        
    unmapped_count = 0
    for hd, lang_vals in sorted(remaining_by_hd.items()):
        key = f"__UNKNOWN_HASH_0x{hd:08X}__"
        row = {'key': key}
        for lang in languages:
            row[lang] = lang_vals.get(lang, "")
        reconstructed_rows.append(row)
        unmapped_count += 1

    print(f"Reconstructed: {mapped_count} keys mapped, {unmapped_count} keys unmapped.")
    return reconstructed_rows, languages

def write_reconstructed_csv(output_path, rows, languages):
    fieldnames = ['key'] + languages
    with open(output_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, quoting=csv.QUOTE_MINIMAL)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    print(f"Wrote reconstructed CSV to {output_path} ({len(rows)} rows).")

if __name__ == '__main__':
    # 1. Reconstruct Main Game
    print("\n--- Reconstructing Main Game ---")
    main_keys = load_keys_from_csv("github_csvs/translations_main.csv")
    main_rows, main_langs = reconstruct_catalog(
        main_keys, 
        r"c:\dev\Brotato arabic_translation\extracted\Brotato\resources\translations",
        "translations"
    )
    write_reconstructed_csv("reconstructed_main.csv", main_rows, main_langs)
    
    # 2. Reconstruct DLC Game
    print("\n--- Reconstructing DLC Game ---")
    dlc_keys = load_keys_from_csv("github_csvs/translations_dlc.csv")
    dlc_rows, dlc_langs = reconstruct_catalog(
        dlc_keys, 
        r"c:\dev\Brotato arabic_translation\extracted\BrotatoAbyssalTerrors\dlcs\dlc_1\translations",
        "translations"
    )
    write_reconstructed_csv("reconstructed_dlc.csv", dlc_rows, dlc_langs)
