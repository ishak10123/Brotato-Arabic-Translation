import struct
import os

def extract_file(pck_path, target_pck_path, out_local_path):
    if not os.path.exists(pck_path):
        print("PCK not found.")
        return
        
    with open(pck_path, 'rb') as f:
        magic = f.read(4)
        if magic != b'GDPC':
            print("Not GDPC")
            return
        header_bytes = f.read(84)
        package_headers = struct.unpack("<IIII16II", header_bytes)
        file_count = package_headers[-1]
        
        for i in range(file_count):
            filepath_len_bytes = f.read(4)
            if not filepath_len_bytes:
                break
            filepath_length = int.from_bytes(filepath_len_bytes, byteorder="little")
            meta_bytes = f.read(filepath_length + 8 + 8 + 16)
            file_info = struct.unpack(f"<{filepath_length}sQQ16s", meta_bytes)
            path = file_info[0].decode('utf-8', errors='replace').rstrip('\x00')
            
            if path == target_pck_path:
                offset = file_info[1]
                size = file_info[2]
                print(f"Extracting {path} (size={size} bytes) to {out_local_path}")
                f.seek(offset)
                data = f.read(size)
                
                dirname = os.path.dirname(out_local_path)
                if dirname:
                    os.makedirs(dirname, exist_ok=True)
                with open(out_local_path, 'wb') as out_f:
                    out_f.write(data)
                return True
    print(f"File {target_pck_path} not found in PCK")
    return False

if __name__ == '__main__':
    extract_file(r"C:\GOG Games\Brotato\Brotato.pck", "res://resources/fonts/actual/base/font_button.tres", "extracted_font_button.tres")
