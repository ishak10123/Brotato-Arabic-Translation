import sys, os, struct

def extract_translation_files(pck_path, output_dir):
    magic = bytes.fromhex('47 44 50 43') # GDPC
    if not os.path.exists(pck_path):
        print(f"File not found: {pck_path}")
        return
    print(f"\nProcessing: {pck_path}")
    
    with open(pck_path, 'rb') as f:
        magic_bytes = f.read(4)
        if magic_bytes != magic:
            print("Not a standard PCK file")
            return
        
        header_bytes = f.read(84)
        package_headers = struct.unpack("<IIII16II", header_bytes)
        file_count = package_headers[-1]
        print(f"File count: {file_count}")
        
        # We need to collect the metadata first, because reading files requires seeking
        # and we don't want to lose our place in the directory listing.
        files_to_extract = []
        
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
                files_to_extract.append((path, offset, size))
        
        print(f"Found {len(files_to_extract)} translation-related files to extract.")
        
        # Now extract them
        for path, offset, size in files_to_extract:
            # Clean up the path (remove res:// prefix)
            clean_path = path
            if clean_path.startswith("res://"):
                clean_path = clean_path[6:]
            
            # Construct destination path
            dest_path = os.path.join(output_dir, clean_path.replace('/', os.sep))
            dest_dir = os.path.dirname(dest_path)
            os.makedirs(dest_dir, exist_ok=True)
            
            # Read from PCK and write to dest
            f.seek(offset)
            data = f.read(size)
            with open(dest_path, 'wb') as out_f:
                out_f.write(data)
            print(f" - Extracted: {path} -> {dest_path} ({size} bytes)")

if __name__ == '__main__':
    base_output = r"c:\dev\Brotato arabic_translation\extracted"
    extract_translation_files(
        r"C:\GOG Games\Brotato\Brotato.pck", 
        os.path.join(base_output, "Brotato")
    )
    extract_translation_files(
        r"C:\GOG Games\Brotato\BrotatoAbyssalTerrors.pck", 
        os.path.join(base_output, "BrotatoAbyssalTerrors")
    )
