import struct
import os

def read_unicode_string(f):
    len_bytes = f.read(4)
    if not len_bytes:
        return ""
    length = struct.unpack("<I", len_bytes)[0]
    if length == 0:
        return ""
    string_bytes = f.read(length)
    val = string_bytes.decode('utf-8', errors='replace')
    return val

def parse_translation_data(data):
    # We will read from bytes in-memory
    class ByteReader:
        def __init__(self, data):
            self.data = data
            self.pos = 0
        def read(self, n):
            res = self.data[self.pos : self.pos + n]
            self.pos += n
            return res
        def seek(self, pos):
            self.pos = pos
        def tell(self):
            return self.pos
            
    f = ByteReader(data)
    magic = f.read(4)
    if magic != b'RSRC':
        return "Invalid magic"
        
    big_endian = struct.unpack("<I", f.read(4))[0]
    use_real64 = struct.unpack("<I", f.read(4))[0]
    ver_major = struct.unpack("<I", f.read(4))[0]
    ver_minor = struct.unpack("<I", f.read(4))[0]
    ver_format = struct.unpack("<I", f.read(4))[0]
    res_type = read_unicode_string(f)
    importmd_ofs = struct.unpack("<Q", f.read(8))[0]
    f.read(56) # reserved
    
    string_table_size = struct.unpack("<I", f.read(4))[0]
    string_map = []
    for _ in range(string_table_size):
        string_map.append(read_unicode_string(f))
        
    ext_res_size = struct.unpack("<I", f.read(4))[0]
    for _ in range(ext_res_size):
        read_unicode_string(f)
        read_unicode_string(f)
        
    int_res_size = struct.unpack("<I", f.read(4))[0]
    internal_resources = []
    for _ in range(int_res_size):
        int_path = read_unicode_string(f)
        int_offset = struct.unpack("<Q", f.read(8))[0]
        internal_resources.append((int_path, int_offset))
        
    info = {
        'ver_major': ver_major,
        'ver_minor': ver_minor,
        'ver_format': ver_format,
        'res_type': res_type,
        'string_map': string_map,
        'int_resources': internal_resources,
    }
    
    if internal_resources:
        f.seek(internal_resources[0][1])
        res_class = read_unicode_string(f)
        prop_count = struct.unpack("<I", f.read(4))[0]
        
        info['res_class'] = res_class
        info['prop_count'] = prop_count
        info['properties'] = []
        
        def get_string():
            idx = struct.unpack("<I", f.read(4))[0]
            if idx & 0x80000000:
                length = idx & 0x7FFFFFFF
                s = f.read(length).decode('utf-8', errors='replace')
                return s
            else:
                return string_map[idx]
                
        for _ in range(prop_count):
            prop_name = get_string()
            type_val = struct.unpack("<I", f.read(4))[0]
            prop_info = {'name': prop_name, 'type': type_val}
            
            if type_val == 2: # BOOL
                prop_info['val'] = struct.unpack("<I", f.read(4))[0] != 0
            elif type_val == 3: # INT
                prop_info['val'] = struct.unpack("<i", f.read(4))[0]
            elif type_val == 5: # STRING
                prop_info['val'] = read_unicode_string(f)
            elif type_val == 31: # PoolByteArray
                length = struct.unpack("<I", f.read(4))[0]
                prop_info['len'] = length
                f.read(length)
                extra = 4 - (length % 4)
                if extra < 4:
                    f.read(extra)
            elif type_val == 32: # PoolIntArray
                length = struct.unpack("<I", f.read(4))[0]
                prop_info['len'] = length
                f.read(length * 4)
                
            info['properties'].append(prop_info)
            
    return info

def compare():
    backup_pck = r"c:\dev\Brotato arabic_translation\backup\Brotato.pck"
    compiled_tr = r"c:\dev\Brotato arabic_translation\extracted\Brotato\resources\translations\translations.tr.translation"
    
    # 1. Read original Turkish translation from backup PCK
    orig_tr_data = None
    with open(backup_pck, 'rb') as f:
        f.read(4) # GDPC
        package_headers = struct.unpack("<IIII16II", f.read(84))
        file_count = package_headers[-1]
        for _ in range(file_count):
            filepath_length = int.from_bytes(f.read(4), byteorder="little")
            meta_bytes = f.read(filepath_length + 32)
            file_info = struct.unpack(f"<{filepath_length}sQQ16s", meta_bytes)
            path = file_info[0].decode('utf-8', errors='replace').rstrip('\x00')
            offset = file_info[1]
            size = file_info[2]
            
            if path == "res://resources/translations/translations.tr.translation":
                # Seek to data and read
                curr_pos = f.tell()
                f.seek(offset)
                orig_tr_data = f.read(size)
                f.seek(curr_pos)
                break
                
    if not orig_tr_data:
        print("[ERROR] Could not find translations.tr.translation in backup PCK!")
        return
        
    # 2. Read compiled translation
    with open(compiled_tr, 'rb') as f:
        comp_tr_data = f.read()
        
    print("Parsing Original:")
    orig_info = parse_translation_data(orig_tr_data)
    print("  Header Type:", repr(orig_info.get('res_type')))
    print("  String Map:", orig_info.get('string_map'))
    print("  Int Resources:", orig_info.get('int_resources'))
    print("  Res Class:", repr(orig_info.get('res_class')))
    print("  Prop Count:", orig_info.get('prop_count'))
    for p in orig_info.get('properties', []):
        print(f"    Prop {p['name']}: type {p['type']}, len {p.get('len')}, val {p.get('val')}")
        
    print("\nParsing Compiled:")
    comp_info = parse_translation_data(comp_tr_data)
    print("  Header Type:", repr(comp_info.get('res_type')))
    print("  String Map:", comp_info.get('string_map'))
    print("  Int Resources:", comp_info.get('int_resources'))
    print("  Res Class:", repr(comp_info.get('res_class')))
    print("  Prop Count:", comp_info.get('prop_count'))
    for p in comp_info.get('properties', []):
        print(f"    Prop {p['name']}: type {p['type']}, len {p.get('len')}, val {p.get('val')}")

if __name__ == '__main__':
    compare()
