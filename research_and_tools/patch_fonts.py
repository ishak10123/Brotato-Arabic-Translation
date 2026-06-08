import struct
import os
import re

def patch_tres_content(content):
    lines = content.splitlines()
    
    # 1. Find load_steps and increment it
    first_line = lines[0]
    m_load_steps = re.search(r'load_steps=(\d+)', first_line)
    if m_load_steps:
        load_steps = int(m_load_steps.group(1))
        new_first_line = first_line.replace(f'load_steps={load_steps}', f'load_steps={load_steps+1}')
        lines[0] = new_first_line
        
    # 2. Find all ext_resource ids
    ext_ids = []
    last_ext_index = -1
    for i, line in enumerate(lines):
        if line.startswith('[ext_resource'):
            m_id = re.search(r'id=(\d+)', line)
            if m_id:
                ext_ids.append(int(m_id.group(1)))
            last_ext_index = i
            
    if not ext_ids:
        return content
        
    new_id = max(ext_ids) + 1
    
    # Insert new ext_resource line
    arabic_ext = f'[ext_resource path="res://resources/fonts/raw/NotoSansArabic-Medium.ttf" type="DynamicFontData" id={new_id}]'
    lines.insert(last_ext_index + 1, arabic_ext)
    
    # 3. Find fallbacks
    fallback_indices = []
    fallback_lines = []
    for i, line in enumerate(lines):
        m_fb = re.search(r'fallback/(\d+)\s*=', line)
        if m_fb:
            fallback_indices.append(int(m_fb.group(1)))
            fallback_lines.append(i)
            
    if fallback_indices:
        new_fb_idx = max(fallback_indices) + 1
        last_fb_line_idx = max(fallback_lines)
        # We need to account for the fact that we inserted a line above!
        # Since we inserted arabic_ext at last_ext_index + 1, any index after that shifted by 1.
        # Let's re-scan lines to avoid index mismatch.
        # We will do that below.
        pass
    
    # Let's do a cleaner lines insertion by re-scanning
    ext_ids = []
    last_ext_index = -1
    for i, line in enumerate(lines):
        if line.startswith('[ext_resource'):
            m_id = re.search(r'id=(\d+)', line)
            if m_id:
                ext_ids.append(int(m_id.group(1)))
            last_ext_index = i
            
    # Re-scan for fallbacks in the updated lines list
    fallback_indices = []
    fallback_lines = []
    for i, line in enumerate(lines):
        m_fb = re.search(r'fallback/(\d+)\s*=', line)
        if m_fb:
            fallback_indices.append(int(m_fb.group(1)))
            fallback_lines.append(i)
            
    if fallback_indices:
        new_fb_idx = max(fallback_indices) + 1
        last_fb_line_idx = max(fallback_lines)
        lines.insert(last_fb_line_idx + 1, f'fallback/{new_fb_idx} = ExtResource( {new_id} )')
    else:
        resource_idx = -1
        font_data_idx = -1
        for i, line in enumerate(lines):
            if line.strip() == '[resource]':
                resource_idx = i
            elif 'font_data' in line:
                font_data_idx = i
                
        insert_idx = font_data_idx if font_data_idx != -1 else resource_idx
        if insert_idx != -1:
            lines.insert(insert_idx + 1, f'fallback/0 = ExtResource( {new_id} )')
            
    return '\n'.join(lines)

def patch_all_fonts():
    backup_pck = r"c:\dev\Brotato arabic_translation\backup\Brotato.pck"
    extracted_root = r"c:\dev\Brotato arabic_translation\extracted"
    
    if not os.path.exists(backup_pck):
        print(f"Error: Backup PCK not found at {backup_pck}")
        return
        
    font_files = [
        "res://resources/fonts/actual/base/font_100_outline.tres",
        "res://resources/fonts/actual/base/font_22.tres",
        "res://resources/fonts/actual/base/font_26.tres",
        "res://resources/fonts/actual/base/font_26_outline.tres",
        "res://resources/fonts/actual/base/font_26_outline_thick.tres",
        "res://resources/fonts/actual/base/font_32_outline.tres",
        "res://resources/fonts/actual/base/font_35_outline.tres",
        "res://resources/fonts/actual/base/font_40_outline.tres",
        "res://resources/fonts/actual/base/font_40_outline_thick.tres",
        "res://resources/fonts/actual/base/font_60_outline.tres",
        "res://resources/fonts/actual/base/font_button.tres",
        "res://resources/fonts/actual/base/font_menus.tres",
        "res://resources/fonts/actual/base/font_smallest_text.tres",
        "res://resources/fonts/actual/base/font_very_smallest_text.tres"
    ]
    
    with open(backup_pck, 'rb') as f:
        magic = f.read(4)
        header_bytes = f.read(84)
        package_headers = struct.unpack("<IIII16II", header_bytes)
        file_count = package_headers[-1]
        
        extracted_fonts = 0
        for i in range(file_count):
            filepath_len_bytes = f.read(4)
            if not filepath_len_bytes:
                break
            filepath_length = int.from_bytes(filepath_len_bytes, byteorder="little")
            meta_bytes = f.read(filepath_length + 8 + 8 + 16)
            file_info = struct.unpack(f"<{filepath_length}sQQ16s", meta_bytes)
            path = file_info[0].decode('utf-8', errors='replace').rstrip('\x00')
            
            if path in font_files:
                offset = file_info[1]
                size = file_info[2]
                
                # Save original offset position to restore later
                current_pos = f.tell()
                
                # Seek and read file data
                f.seek(offset)
                data = f.read(size)
                
                # Seek back to original position
                f.seek(current_pos)
                
                try:
                    content = data.decode('utf-8')
                    patched = patch_tres_content(content)
                    
                    clean_path = path[6:] if path.startswith("res://") else path
                    local_path = os.path.join(extracted_root, "Brotato", clean_path.replace('/', os.sep))
                    
                    os.makedirs(os.path.dirname(local_path), exist_ok=True)
                    with open(local_path, 'w', encoding='utf-8') as out_f:
                        out_f.write(patched)
                    print(f"Patched and saved: {path}")
                    extracted_fonts += 1
                except Exception as e:
                    print(f"Failed to patch {path}: {e}")
                    
        print(f"Successfully processed {extracted_fonts} font config files.")

if __name__ == '__main__':
    patch_all_fonts()
