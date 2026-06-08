import os
import sys
import struct
import shutil
import hashlib
from compile_translation import compile_csv_to_translation

def calculate_md5(data):
    return hashlib.md5(data).digest()

def repack_pck(original_pck_path, extracted_dir, backup_dir, target_lang_code='tr'):
    print(f"\n=== Repacking: {original_pck_path} ===")
    if not os.path.exists(original_pck_path):
        print(f"[ERROR] Original PCK not found: {original_pck_path}")
        return False
        
    pck_filename = os.path.basename(original_pck_path)
    
    # 1. Back up original PCK if backup doesn't exist
    os.makedirs(backup_dir, exist_ok=True)
    backup_path = os.path.join(backup_dir, pck_filename)
    if not os.path.exists(backup_path):
        print(f"[BACKUP] Backing up original PCK to {backup_path}...")
        shutil.copy2(original_pck_path, backup_path)
    else:
        print(f"[BACKUP] Backup already exists at {backup_path}")
        
    # We will read file index from the backup PCK (original vanilla state)
    source_pck = backup_path
    
    magic = b'GDPC'
    files_list = []
    
    with open(source_pck, 'rb') as f:
        magic_bytes = f.read(4)
        if magic_bytes != magic:
            print("[ERROR] Not a standard Godot PCK file")
            return False
            
        header_bytes = f.read(84)
        package_headers = struct.unpack("<IIII16II", header_bytes)
        file_count = package_headers[-1]
        
        # Read directory index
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
            md5 = file_info[3]
            
            files_list.append({
                'path': path,
                'orig_offset': offset,
                'orig_size': size,
                'orig_md5': md5
            })
            
    print(f"Loaded {len(files_list)} file entries from original PCK index.")
    
    # 2. Find any files in the extracted directory that are NOT in files_list but are present locally
    # (such as new font files we added, e.g., NotoSansArabic-Medium.ttf)
    existing_pck_paths = {entry['path'] for entry in files_list}
    
    for root, dirs, files in os.walk(extracted_dir):
        for file in files:
            local_file_path = os.path.join(root, file)
            # Map local path back to PCK path res://
            rel_path = os.path.relpath(local_file_path, extracted_dir)
            pck_path = "res://" + rel_path.replace(os.sep, '/')
            
            # We only want to inject files that are translation files, achievements, or fonts
            if pck_path not in existing_pck_paths:
                filename = os.path.basename(local_file_path)
                if 'translations.' in filename or filename == 'achievementLocalizations.csv' or 'resources/fonts/' in pck_path:
                    print(f"Adding new file to PCK index: {pck_path}")
                    files_list.append({
                        'path': pck_path,
                        'orig_offset': 0,
                        'orig_size': 0,
                        'orig_md5': b'\x00' * 16,
                    })
                    existing_pck_paths.add(pck_path)

    # 3. Determine which files to override or inject
    override_count = 0
    for file_entry in files_list:
        pck_path = file_entry['path']
        clean_path = pck_path[6:] if pck_path.startswith("res://") else pck_path
        local_path = os.path.join(extracted_dir, clean_path.replace('/', os.sep))
        
        if os.path.exists(local_path) and os.path.isfile(local_path):
            filename = os.path.basename(local_path)
            if 'translations.' in filename or filename == 'achievementLocalizations.csv' or 'resources/fonts/' in pck_path:
                file_entry['override_local_path'] = local_path
                override_count += 1
                
    print(f"Found {override_count} files to override/inject.")
                    
    print(f"Found {override_count} files to override.")
    
    # 3. Calculate new offsets and sizes
    # Header size is 88 bytes.
    # Total directory index size = sum(4 + len(path) + 8 + 8 + 16) for all files
    total_index_size = 0
    for file_entry in files_list:
        path_bytes = file_entry['path'].encode('utf-8')
        if not path_bytes.endswith(b'\x00'):
            path_bytes += b'\x00'
        total_index_size += 4 + len(path_bytes) + 32
        
    start_of_data = 88 + total_index_size
    # PCK data offsets should be aligned to 64 bytes in Godot 3
    # Let's align start_of_data
    alignment = 64
    if start_of_data % alignment != 0:
        start_of_data += (alignment - (start_of_data % alignment))
        
    current_offset = start_of_data
    
    # Pre-calculate sizes and offsets for the new PCK directory
    for file_entry in files_list:
        # Align offset to 64 bytes
        if current_offset % alignment != 0:
            current_offset += (alignment - (current_offset % alignment))
            
        file_entry['new_offset'] = current_offset
        
        if 'override_local_path' in file_entry:
            # Use size of the local file
            file_entry['new_size'] = os.path.getsize(file_entry['override_local_path'])
        else:
            # Keep original size
            file_entry['new_size'] = file_entry['orig_size']
            
        current_offset += file_entry['new_size']
        
    # 4. Write new PCK file
    temp_new_pck = original_pck_path + ".tmp"
    print(f"Writing repack to temporary file: {temp_new_pck}...")
    
    with open(temp_new_pck, 'wb') as out_f, open(source_pck, 'rb') as orig_f:
        # Write magic
        out_f.write(magic)
        # Write headers
        out_f.write(struct.pack("<IIII16II", 
            package_headers[0], # format version (1)
            package_headers[1], # major (3)
            package_headers[2], # minor (7)
            package_headers[3], # rev
            *package_headers[4:20], # reserved
            len(files_list) # file count
        ))
        
        # Write directory index
        for file_entry in files_list:
            path_bytes = file_entry['path'].encode('utf-8')
            if not path_bytes.endswith(b'\x00'):
                path_bytes += b'\x00'
                
            out_f.write(struct.pack("<I", len(path_bytes)))
            out_f.write(path_bytes)
            out_f.write(struct.pack("<Q", file_entry['new_offset']))
            out_f.write(struct.pack("<Q", file_entry['new_size']))
            
            # MD5 hash
            if 'override_local_path' in file_entry:
                # Calculate MD5 of local file
                with open(file_entry['override_local_path'], 'rb') as lf:
                    lf_data = lf.read()
                file_entry['new_md5'] = calculate_md5(lf_data)
                out_f.write(file_entry['new_md5'])
            else:
                out_f.write(file_entry['orig_md5'])
                
        # Write padding/alignment to start_of_data
        pos = out_f.tell()
        if pos < start_of_data:
            out_f.write(b'\x00' * (start_of_data - pos))
            
        # Write files data
        for file_entry in files_list:
            # Write padding/alignment before writing file data
            pos = out_f.tell()
            if pos < file_entry['new_offset']:
                out_f.write(b'\x00' * (file_entry['new_offset'] - pos))
                
            if 'override_local_path' in file_entry:
                # Write local file data
                print(f" - Injecting override: {file_entry['path']} ({file_entry['new_size']} bytes)")
                with open(file_entry['override_local_path'], 'rb') as lf:
                    out_f.write(lf.read())
            else:
                # Copy from original PCK
                orig_f.seek(file_entry['orig_offset'])
                # Read and write in chunks if it's a large file
                size_to_read = file_entry['orig_size']
                chunk_read_size = 10 * 1024 * 1024
                while size_to_read > 0:
                    read_len = min(size_to_read, chunk_read_size)
                    out_f.write(orig_f.read(read_len))
                    size_to_read -= read_len
                    
    # Rename temp to original
    if os.path.exists(temp_new_pck):
        os.replace(temp_new_pck, original_pck_path)
    print(f"[SUCCESS] Repacked and saved PCK: {original_pck_path}")
    return True

def find_game_directory():
    # 1. Check local directories (in case the scripts are placed inside the game folder)
    local_paths = [
        os.getcwd(),
        os.path.dirname(os.path.abspath(__file__)),
    ]
    for p in local_paths:
        if os.path.exists(os.path.join(p, "Brotato.pck")):
            print(f"[FOUND] Found Brotato.pck in local directory: {p}")
            return p

    # 2. Check registry for Steam installation path on Windows
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam")
        steam_path, _ = winreg.QueryValueEx(key, "InstallPath")
        if steam_path:
            steam_brotato = os.path.join(steam_path, "steamapps", "common", "Brotato")
            if os.path.exists(os.path.join(steam_brotato, "Brotato.pck")):
                print(f"[FOUND] Found Brotato.pck via Steam registry: {steam_brotato}")
                return steam_brotato
    except Exception:
        pass

    # 3. Check common installation directories
    common_paths = [
        r"C:\GOG Games\Brotato",
        r"C:\Program Files (x86)\Steam\steamapps\common\Brotato",
        r"C:\Program Files\Steam\steamapps\common\Brotato",
    ]
    for p in common_paths:
        if os.path.exists(os.path.join(p, "Brotato.pck")):
            print(f"[FOUND] Found Brotato.pck in common path: {p}")
            return p

    # 4. Prompt user if in an interactive terminal
    print("\n[WARN] Brotato installation directory could not be detected automatically.")
    if sys.stdin.isatty():
        try:
            while True:
                user_path = input("Please enter the path to your Brotato game directory (containing Brotato.pck):\n> ").strip()
                # Remove quotes if user dragged and dropped the folder
                user_path = user_path.strip('"\'')
                if os.path.exists(os.path.join(user_path, "Brotato.pck")):
                    print(f"[SUCCESS] Using custom path: {user_path}")
                    return user_path
                print(f"[ERROR] Brotato.pck not found in '{user_path}'. Please try again.")
        except (KeyboardInterrupt, EOFError):
            print("\n[ERROR] Input interrupted.")
    
    # Fallback to default GOG path if everything fails and we cannot prompt
    fallback = r"C:\GOG Games\Brotato"
    print(f"[INFO] Running in non-interactive environment. Falling back to default path: {fallback}")
    return fallback

def main():
    print("=" * 60)
    print("Brotato Game PCK Repacker & Injector")
    print("=" * 60)
    
    # Determine base directory dynamically (supports normal execution and PyInstaller single-file)
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        
    extracted_root = os.path.join(base_dir, "extracted")
    backup_dir = os.path.join(base_dir, "backup")
    
    # 0. Find the game directory dynamically
    game_dir = find_game_directory()
    
    # 1. Copy achievementLocalizations.csv from root to extracted if it exists
    ach_root = "achievementLocalizations.csv"
    ach_dest = os.path.join(extracted_root, "Brotato", "tools", "output", "achievementLocalizations.csv")
    if os.path.exists(ach_root):
        print(f"Copying {ach_root} to extracted directory...")
        os.makedirs(os.path.dirname(ach_dest), exist_ok=True)
        shutil.copy2(ach_root, ach_dest)
        
    # 2. Compile CSVs to .translation files in their respective extracted folders
    # Overwrite the Turkish 'tr' translation in the extracted folder if CSVs exist
    # Main game translation
    main_csv = "reconstructed_main.csv"
    main_trans_path = os.path.join(extracted_root, "Brotato", "resources", "translations", "translations.tr.translation")
    if os.path.exists(main_csv):
        compile_csv_to_translation(main_csv, main_trans_path)
    else:
        print(f"[INFO] {main_csv} not found. Using pre-compiled translation: {main_trans_path}")
        
    # DLC translation
    dlc_csv = "reconstructed_dlc.csv"
    dlc_trans_path = os.path.join(extracted_root, "BrotatoAbyssalTerrors", "dlcs", "dlc_1", "translations", "translations.tr.translation")
    if os.path.exists(dlc_csv):
        compile_csv_to_translation(dlc_csv, dlc_trans_path)
    else:
        print(f"[INFO] {dlc_csv} not found. Using pre-compiled translation: {dlc_trans_path}")
    
    # 3. Repack Brotato.pck
    main_pck_path = os.path.join(game_dir, "Brotato.pck")
    repack_pck(
        main_pck_path,
        os.path.join(extracted_root, "Brotato"),
        backup_dir,
        target_lang_code='tr'
    )
    
    # 4. Repack BrotatoAbyssalTerrors.pck (if DLC is present)
    dlc_pck_path = os.path.join(game_dir, "BrotatoAbyssalTerrors.pck")
    if os.path.exists(dlc_pck_path):
        repack_pck(
            dlc_pck_path,
            os.path.join(extracted_root, "BrotatoAbyssalTerrors"),
            backup_dir,
            target_lang_code='tr'
        )
    else:
        print("\n[INFO] BrotatoAbyssalTerrors.pck (DLC) not found in the game directory. Skipping DLC injection.")
    
    print("\n[COMPLETE] PCK files successfully updated and injected!")

if __name__ == '__main__':
    main()
