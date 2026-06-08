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
    # Strip null terminator if present
    val = string_bytes.decode('utf-8', errors='replace')
    if val.endswith('\x00'):
        val = val[:-1]
    return val

def parse_res(file_path):
    print(f"\nParsing: {file_path}")
    with open(file_path, 'rb') as f:
        magic = f.read(4)
        if magic != b'RSRC':
            print("Not a standard Godot binary resource file (RSRC)")
            return
        
        big_endian = struct.unpack("<I", f.read(4))[0]
        use_real64 = struct.unpack("<I", f.read(4))[0]
        ver_major = struct.unpack("<I", f.read(4))[0]
        ver_minor = struct.unpack("<I", f.read(4))[0]
        ver_format = struct.unpack("<I", f.read(4))[0]
        
        print(f"Format: {ver_format}, Engine: {ver_major}.{ver_minor}, Big Endian: {big_endian}, Real64: {use_real64}")
        
        resource_type = read_unicode_string(f)
        print(f"Resource Type: {resource_type}")
        
        importmd_ofs = struct.unpack("<Q", f.read(8))[0]
        # Skip 14 reserved fields (56 bytes)
        f.read(56)
        
        string_table_size = struct.unpack("<I", f.read(4))[0]
        string_map = []
        for _ in range(string_table_size):
            string_map.append(read_unicode_string(f))
        print(f"String Table Size: {string_table_size}")
        print("String Map:", string_map)
        
        ext_resources_size = struct.unpack("<I", f.read(4))[0]
        print(f"External Resources Count: {ext_resources_size}")
        for _ in range(ext_resources_size):
            ext_type = read_unicode_string(f)
            ext_path = read_unicode_string(f)
            print(f" - Ext Resource: {ext_type} at {ext_path}")
            
        int_resources_size = struct.unpack("<I", f.read(4))[0]
        print(f"Internal Resources Count: {int_resources_size}")
        internal_resources = []
        for _ in range(int_resources_size):
            int_path = read_unicode_string(f)
            int_offset = struct.unpack("<Q", f.read(8))[0]
            print(f" - Int Resource: {int_path} at offset {int_offset}")
            internal_resources.append((int_path, int_offset))
            
        def get_string():
            idx_bytes = f.read(4)
            if not idx_bytes:
                return ""
            idx = struct.unpack("<I", idx_bytes)[0]
            if idx & 0x80000000:
                length = idx & 0x7FFFFFFF
                s_bytes = f.read(length)
                s = s_bytes.decode('utf-8', errors='replace')
                if s.endswith('\x00'):
                    s = s[:-1]
                return s
            else:
                return string_map[idx]
                
        def parse_variant():
            type_val = struct.unpack("<I", f.read(4))[0]
            # VARIANT_BOOL = 2
            # VARIANT_INT = 3
            # VARIANT_INT64 = 40
            # VARIANT_REAL = 4
            # VARIANT_DOUBLE = 41
            # VARIANT_STRING = 5
            # VARIANT_DICTIONARY = 26
            # VARIANT_ARRAY = 30
            # VARIANT_RAW_ARRAY = 31 (PoolByteArray)
            # VARIANT_INT_ARRAY = 32
            
            if type_val == 2:  # VARIANT_BOOL
                val = struct.unpack("<I", f.read(4))[0] != 0
                return val
            elif type_val == 3:  # VARIANT_INT
                val = struct.unpack("<i", f.read(4))[0]
                return val
            elif type_val == 5:  # VARIANT_STRING
                return read_unicode_string(f)
            elif type_val == 31:  # VARIANT_RAW_ARRAY
                length = struct.unpack("<I", f.read(4))[0]
                data = f.read(length)
                # advance padding
                extra = 4 - (length % 4)
                if extra < 4:
                    f.read(extra)
                return data
            elif type_val == 32:  # VARIANT_INT_ARRAY
                length = struct.unpack("<I", f.read(4))[0]
                data = struct.unpack(f"<{length}i", f.read(length * 4))
                return list(data)
            else:
                print(f"Unknown variant type: {type_val}")
                return None
        
        # Seek to the first internal resource
        if internal_resources:
            f.seek(internal_resources[0][1])
            res_class = read_unicode_string(f)
            print(f"Resource Class at Offset: {res_class}")
            prop_count = struct.unpack("<I", f.read(4))[0]
            print(f"Property Count: {prop_count}")
            
            for _ in range(prop_count):
                prop_name = get_string()
                prop_val = parse_variant()
                if isinstance(prop_val, list) and len(prop_val) > 10:
                    print(f" - Property '{prop_name}': list of len {len(prop_val)}")
                elif isinstance(prop_val, bytes) and len(prop_val) > 10:
                    print(f" - Property '{prop_name}': bytes of len {len(prop_val)}")
                else:
                    print(f" - Property '{prop_name}': {prop_val}")

if __name__ == '__main__':
    parse_res(r"c:\dev\Brotato arabic_translation\extracted\Brotato\resources\translations\translations.de.translation")
