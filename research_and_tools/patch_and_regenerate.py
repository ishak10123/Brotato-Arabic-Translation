import json
import csv
import os
import shutil
import sys

# Add root folder to sys.path to resolve root imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def patch_cache():
    cache_file = "brotato_translation_cache.json"
    if not os.path.exists(cache_file):
        print("Cache file not found!")
        return False
        
    with open(cache_file, "r", encoding="utf-8") as f:
        cache = json.load(f)
        
    print(f"Loaded cache with {len(cache)} entries.")
    
    # Custom professional gaming translations
    stats_patches = {
        "Cooldown": "فترة التهدئة",
        "Critical": "ضربة حرجة",
        "Ranged": "بعيد المدى",
        "Range": "المدى",
        "Piercing": "الاختراق",
        "% Crit Chance": "احتمال الضربات الحرجة %",
        "Damage": "الضرر",
        "Melee Damage": "ضرر الاشتباك",
        "Elemental Damage": "ضرر العناصر",
        "Ranged Damage": "ضرر بعيد المدى",
        "Bounce": "الارتداد",
        "Pierce": "اختراق",
        "Critical hit": "ضربة حرجة",
        "Critical hits": "الضربات الحرجة",
        "Critical Hit": "ضربة حرجة",
        "Critical Hits": "الضربات الحرجة",
        "Crit": "حرجة",
        "cooldown": "فترة التهدئة",
        "range": "المدى",
        "piercing": "الاختراق",
        "critical": "ضربة حرجة"
    }
    
    for en_text, ar_text in stats_patches.items():
        cache[en_text] = ar_text
        
    # Replace all occurrences of brawl/melee Arabic terms in all translation values
    for en_text, ar_text in cache.items():
        if isinstance(ar_text, str):
            modified = ar_text.replace("المشاجرة", "الاشتباك")
            modified = modified.replace("المشاجره", "الاشتباك")
            modified = modified.replace("مشاجرة", "اشتباك")
            modified = modified.replace("مشاجره", "اشتباك")
            cache[en_text] = modified
        
    with open(cache_file, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=4)
        
    print(f"Patched translation cache with professional gaming terms (including 'الاشتباك').")
    return True

def clear_csv_arabic():
    # 1. Clear reconstructed_main.csv
    main_path = "reconstructed_main.csv"
    if os.path.exists(main_path):
        rows = []
        with open(main_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            for row in reader:
                if row.get('key') not in ['loc_keys', 'LANGUAGE']:
                    row['ar'] = '' # Clear translation
                rows.append(row)
        with open(main_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        print("Cleared Arabic column in reconstructed_main.csv.")

    # 2. Clear reconstructed_dlc.csv
    dlc_path = "reconstructed_dlc.csv"
    if os.path.exists(dlc_path):
        rows = []
        with open(dlc_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            for row in reader:
                if row.get('key') not in ['loc_keys', 'LANGUAGE']:
                    row['ar'] = '' # Clear translation
                rows.append(row)
        with open(dlc_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        print("Cleared Arabic column in reconstructed_dlc.csv.")

    # 3. Clear achievementLocalizations.csv
    ach_path = "achievementLocalizations.csv"
    if os.path.exists(ach_path):
        rows = []
        with open(ach_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            for row in reader:
                if row.get('locale') != 'ar':
                    rows.append(row)
        with open(ach_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        print("Removed Arabic rows in achievementLocalizations.csv.")

def run_translation_and_repack():
    import translate_brotato
    import repack_pck
    
    # Reload cache in translate_brotato
    translate_brotato.load_cache()
    
    print("\nStarting Translation column regeneration...")
    translate_brotato.translate_column_csv("reconstructed_main.csv", dry_run=False)
    translate_brotato.translate_column_csv("reconstructed_dlc.csv", dry_run=False)
    translate_brotato.translate_row_csv("achievementLocalizations.csv", dry_run=False)
    
    print("\nStarting PCK repacking and injection...")
    repack_pck.main()

if __name__ == '__main__':
    if patch_cache():
        clear_csv_arabic()
        run_translation_and_repack()
