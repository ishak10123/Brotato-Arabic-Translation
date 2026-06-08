import sys, os, struct

def list_pck(pck_path):
    magic = bytes.fromhex('47 44 50 43') # GDPC
    if not os.path.exists(pck_path):
        print(f"File not found: {pck_path}")
        return
    print(f"\nScanning: {pck_path}")
    with open(pck_path, 'rb') as f:
        magic_bytes = f.read(4)
        if magic_bytes != magic:
            print("Not a standard PCK file")
            return
        
        header_bytes = f.read(84)
        package_headers = struct.unpack("<IIII16II", header_bytes)
        print("Package Headers:", package_headers)
        file_count = package_headers[-1]
        print(f"Format version: {package_headers[0]}")
        print(f"Engine version: {package_headers[1]}.{package_headers[2]}.{package_headers[3]}")
        print(f"File count: {file_count}")
        
        found_count = 0
        for i in range(file_count):
            filepath_len_bytes = f.read(4)
            if not filepath_len_bytes:
                break
            filepath_length = int.from_bytes(filepath_len_bytes, byteorder="little")
            
            meta_bytes = f.read(filepath_length + 8 + 8 + 16)
            file_info = struct.unpack(f"<{filepath_length}sQQ16s", meta_bytes)
            path = file_info[0].decode('utf-8', errors='replace').rstrip('\x00')
            offset = file_info[1]
            size = file_info[2]
            
            ext = os.path.splitext(path.lower())[1]
            if ext in ['.translation', '.csv', '.po', '.pot']:
                print(f" - {path} (size: {size} bytes, offset: {offset})")
                found_count += 1
        print(f"Total translation/csv/po files found: {found_count}")

if __name__ == '__main__':
    list_pck(r"C:\GOG Games\Brotato\Brotato.pck")
    list_pck(r"C:\GOG Games\Brotato\BrotatoAbyssalTerrors.pck")
