import struct
import os

def list_fonts(pck_path):
    print(f"Reading {pck_path}...")
    if not os.path.exists(pck_path):
        print("Not found.")
        return
        
    with open(pck_path, 'rb') as f:
        magic = f.read(4)
        if magic != b'GDPC':
            print("Not a Godot PCK file.")
            return
            
        header_bytes = f.read(84)
        package_headers = struct.unpack("<IIII16II", header_bytes)
        file_count = package_headers[-1]
        
        print(f"Total files: {file_count}")
        for i in range(file_count):
            filepath_len_bytes = f.read(4)
            if not filepath_len_bytes:
                break
            filepath_length = int.from_bytes(filepath_len_bytes, byteorder="little")
            
            meta_bytes = f.read(filepath_length + 8 + 8 + 16)
            file_info = struct.unpack(f"<{filepath_length}sQQ16s", meta_bytes)
            path = file_info[0].decode('utf-8', errors='replace').rstrip('\x00')
            
            path_lower = path.lower()
            # Look for TTF, OTF, or font/Font in path/filename
            if any(ext in path_lower for ext in ['.ttf', '.otf', '.woff', '.font']) or ('font' in path_lower and not path_lower.endswith('.tres') and not 'zone' in path_lower and not 'unit' in path_lower):
                print(path)
            elif 'font' in path_lower and path_lower.endswith('.tres'):
                print(f"[tres font]: {path}")

if __name__ == '__main__':
    list_fonts(r"C:\GOG Games\Brotato\Brotato.pck")
