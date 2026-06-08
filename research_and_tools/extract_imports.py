import os, struct

def extract_file(pck_path, target_path, dest_path):
    magic = bytes.fromhex('47 44 50 43')
    if not os.path.exists(pck_path):
        return False
    with open(pck_path, 'rb') as f:
        magic_bytes = f.read(4)
        if magic_bytes != magic:
            return False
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
            offset = file_info[1]
            size = file_info[2]
            
            if path == target_path:
                os.makedirs(os.path.dirname(dest_path), exist_ok=True)
                f.seek(offset)
                data = f.read(size)
                with open(dest_path, 'wb') as out_f:
                    out_f.write(data)
                print(f"Extracted {target_path} -> {dest_path}")
                return True
    return False

if __name__ == '__main__':
    base_output = r"c:\dev\Brotato arabic_translation\extracted"
    extract_file(
        r"C:\GOG Games\Brotato\Brotato.pck",
        "res://resources/translations/translations.csv.import",
        os.path.join(base_output, "Brotato", "resources", "translations", "translations.csv.import")
    )
    extract_file(
        r"C:\GOG Games\Brotato\BrotatoAbyssalTerrors.pck",
        "res://dlcs/dlc_1/translations/translations.csv.import",
        os.path.join(base_output, "BrotatoAbyssalTerrors", "dlcs", "dlc_1", "translations", "translations.csv.import")
    )
