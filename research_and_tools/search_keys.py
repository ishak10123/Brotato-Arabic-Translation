import os, struct

def search_pck(pck_path):
    magic = bytes.fromhex('47 44 50 43')
    if not os.path.exists(pck_path):
        return
    with open(pck_path, 'rb') as f:
        magic_bytes = f.read(4)
        if magic_bytes != magic:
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
            
            if 'csv' in path.lower() or 'translations' in path.lower():
                print(path)

if __name__ == '__main__':
    print("--- Brotato.pck ---")
    search_pck(r"C:\GOG Games\Brotato\Brotato.pck")
    print("--- BrotatoAbyssalTerrors.pck ---")
    search_pck(r"C:\GOG Games\Brotato\BrotatoAbyssalTerrors.pck")
