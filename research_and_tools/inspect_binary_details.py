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

def inspect():
    file_path = r"c:\dev\Brotato arabic_translation\extracted\Brotato\resources\translations\translations.en.translation"
    print(f"Inspecting {file_path}...")
    with open(file_path, 'rb') as f:
        print("Header:")
        print("  Magic:", f.read(4))
        print("  Big Endian:", struct.unpack("<I", f.read(4))[0])
        print("  Use Real64:", struct.unpack("<I", f.read(4))[0])
        print("  Ver Major:", struct.unpack("<I", f.read(4))[0])
        print("  Ver Minor:", struct.unpack("<I", f.read(4))[0])
        print("  Ver Format:", struct.unpack("<I", f.read(4))[0])
        
        res_type = read_unicode_string(f)
        print("  Resource Type:", repr(res_type))
        print("  Import MD Offset:", struct.unpack("<Q", f.read(8))[0])
        print("  Reserved fields:", f.read(56).hex())
        
        string_table_size = struct.unpack("<I", f.read(4))[0]
        print("  String Table Size:", string_table_size)
        string_map = []
        for i in range(string_table_size):
            s = read_unicode_string(f)
            string_map.append(s)
            print(f"    {i}: {repr(s)}")
            
        ext_res_size = struct.unpack("<I", f.read(4))[0]
        print("  Ext Resources Count:", ext_res_size)
        for i in range(ext_res_size):
            ext_type = read_unicode_string(f)
            ext_path = read_unicode_string(f)
            print(f"    {i}: {repr(ext_type)} -> {repr(ext_path)}")
            
        int_res_size = struct.unpack("<I", f.read(4))[0]
        print("  Int Resources Count:", int_res_size)
        internal_resources = []
        for i in range(int_res_size):
            int_path = read_unicode_string(f)
            int_offset = struct.unpack("<Q", f.read(8))[0]
            print(f"    {i}: {repr(int_path)} at offset {int_offset}")
            internal_resources.append((int_path, int_offset))
            
        # Let's check the current offset
        print(f"  Current Offset after header: {f.tell()}")
        
        # Seek to internal resource
        if internal_resources:
            f.seek(internal_resources[0][1])
            print(f"\nInternal Resource at {f.tell()}:")
            res_class = read_unicode_string(f)
            print("  Class Name:", repr(res_class))
            prop_count = struct.unpack("<I", f.read(4))[0]
            print("  Property Count:", prop_count)
            
            def get_string():
                idx = struct.unpack("<I", f.read(4))[0]
                if idx & 0x80000000:
                    length = idx & 0x7FFFFFFF
                    s = f.read(length).decode('utf-8', errors='replace')
                    return s, f"Inline({length})"
                else:
                    return string_map[idx], f"MapIndex({idx})"
                    
            for i in range(prop_count):
                prop_name, source = get_string()
                print(f"    Prop {i}: {repr(prop_name)} (from {source})")
                type_val = struct.unpack("<I", f.read(4))[0]
                print(f"      Type ID: {type_val}")
                if type_val == 2: # BOOL
                    val = struct.unpack("<I", f.read(4))[0] != 0
                    print(f"      Value: {val}")
                elif type_val == 3: # INT
                    val = struct.unpack("<i", f.read(4))[0]
                    print(f"      Value: {val}")
                elif type_val == 5: # STRING
                    val = read_unicode_string(f)
                    print(f"      Value: {repr(val)}")
                elif type_val == 31: # PoolByteArray
                    length = struct.unpack("<I", f.read(4))[0]
                    print(f"      PoolByteArray Length: {length}")
                    data = f.read(length)
                    extra = 4 - (length % 4)
                    if extra < 4:
                        f.read(extra)
                    print(f"      Data sample: {data[:20].hex()}...")
                elif type_val == 32: # PoolIntArray
                    length = struct.unpack("<I", f.read(4))[0]
                    print(f"      PoolIntArray Length: {length}")
                    data = struct.unpack(f"<{length}i", f.read(length * 4))
                    print(f"      Data sample: {data[:10]}...")

if __name__ == '__main__':
    inspect()
