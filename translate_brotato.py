import os
import sys
import re
import csv
import json
import time
import urllib.request
import urllib.parse
import arabic_reshaper
from bidi.algorithm import get_display

# Initialize Arabic Reshaper (Factorio-compatible TrueType font shaping)
reshaper = arabic_reshaper.ArabicReshaper(
    arabic_reshaper.config_for_true_type_font(
        "C:\\Windows\\Fonts\\arial.ttf",
        arabic_reshaper.ENABLE_ALL_LIGATURES
    )
)

# Global cache for translations
cache = {}
cache_file = "brotato_translation_cache.json"

def load_cache():
    global cache
    if os.path.exists(cache_file):
        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                cache = json.load(f)
            print(f"[CACHE] Loaded {len(cache)} translations from cache.")
        except Exception as e:
            print(f"[CACHE WARN] Could not load cache: {e}. Starting fresh.")
    else:
        print("[CACHE] No cache file found. Starting fresh.")

def save_cache():
    temp_path = cache_file + ".tmp"
    try:
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(cache, f, ensure_ascii=False, indent=4)
        if os.path.exists(temp_path):
            os.replace(temp_path, cache_file)
    except Exception as e:
        print(f"[CACHE ERROR] Failed to save cache: {e}")

def contains_arabic(text):
    return bool(re.search(r'[\u0600-\u06FF]', text))

def translate_text(text, from_lang='en', to_lang='ar'):
    stripped = text.strip()
    if not stripped:
        return text
    
    # Check cache first
    if stripped in cache:
        return cache[stripped]
    
    # If the text has no alphabetical characters, don't translate
    if not re.search(r'[a-zA-Z]', stripped):
        cache[stripped] = stripped
        return stripped

    url = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=" + from_lang + "&tl=" + to_lang + "&dt=t&q=" + urllib.parse.quote(stripped)
    
    max_retries = 3
    sleep_time = 2.0
    for attempt in range(1, max_retries + 1):
        try:
            req = urllib.request.Request(
                url, 
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            )
            with urllib.request.urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode('utf-8'))
                translated = "".join([segment[0] for segment in data[0] if segment[0]])
                
                # Save to cache
                cache[stripped] = translated
                return translated
        except Exception as e:
            print(f"\n[WARN] Translation attempt {attempt}/{max_retries} failed: {e}")
            if attempt < max_retries:
                time.sleep(sleep_time)
                sleep_time *= 2
            else:
                return None

def process_value(value):
    if not value or not value.strip():
        return value
        
    # If the value already contains Arabic, it's already translated
    if contains_arabic(value):
        return value

    # Tag regex for Brotato:
    # 1. Placeholders like {0}, {1}, {2}...
    # 2. Percentage indicators like %HP
    # 3. BBCode/HTML style formatting tags like [h2], [/h2], [list], [/list], [*]
    # 4. Newline codes like \n
    tag_regex = re.compile(
        r'(\{\d+\}|\%HP|\[[^\]]+\]|\\n)'
    )
    
    # Tokenize the sentence by splitting on tags
    parts = tag_regex.split(value)
    
    original_tags = {}
    placeholders_parts = []
    
    # Replace tags with safe placeholders for translation
    placeholder_count = 0
    for part in parts:
        if tag_regex.match(part):
            placeholder = f"XYZT_{placeholder_count}"
            original_tags[placeholder_count] = part
            placeholders_parts.append(placeholder)
            placeholder_count += 1
        else:
            placeholders_parts.append(part)
            
    # Reassemble the string with placeholders to translate as a whole
    text_to_translate = "".join(placeholders_parts)
    
    # Translate the sentence
    translated_text = translate_text(text_to_translate)
    if not translated_text:
        print(f"\n[ERROR] Failed to translate: '{text_to_translate[:40]}...'")
        return value # Fallback
        
    # Standardize translation output placeholder spaces (sometimes engines add spaces)
    translated_text = re.sub(r'[xX][yY][zZ][tT]\s*_\s*(\d+)', r'XYZT_\1', translated_text)
    
    # Replace the placeholders back with their original tags
    for placeholder_idx, original_tag in original_tags.items():
        translated_text = translated_text.replace(f"XYZT_{placeholder_idx}", original_tag)
        
    # Shape and apply BiDi on the entire string if it contains Arabic
    if contains_arabic(translated_text):
        # Split by \\n to process line-by-line, keeping structural line breaks correct
        lines = translated_text.split('\\n')
        processed_lines = []
        for line in lines:
            if contains_arabic(line):
                reshaped = reshaper.reshape(line)
                processed_lines.append(get_display(reshaped, base_dir='R'))
            else:
                processed_lines.append(line)
        return '\\n'.join(processed_lines)
    else:
        return translated_text

def translate_column_csv(path, dry_run=False, limit=5):
    print(f"\n[PROCESSING] Column CSV: {path}")
    if not os.path.exists(path):
        print(f"[ERROR] File '{path}' not found!")
        return
        
    # Load all rows
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        for row in reader:
            rows.append(row)
            
    if 'ar' not in fieldnames:
        fieldnames.append('ar')
        
    total_rows = len(rows)
    translated_count = 0
    
    for idx, row in enumerate(rows):
        key = row.get('key', '')
        en_val = row.get('en', '')
        ar_val = row.get('ar', '')
        
        # Skip translation headers or loc_keys settings
        if key in ['loc_keys', 'LANGUAGE']:
            if key == 'loc_keys':
                row['ar'] = 'arabic'
            elif key == 'LANGUAGE':
                # Arabic name reshaped and reversed
                row['ar'] = get_display(reshaper.reshape('العربية'))
            continue
            
        if dry_run and translated_count >= limit:
            break
            
        # Translate if Arabic is missing
        if not ar_val or not ar_val.strip():
            print(f"\rTranslating row {translated_count + 1}/{total_rows if not dry_run else limit}...", end="", flush=True)
            translated_val = process_value(en_val)
            row['ar'] = translated_val
            translated_count += 1
            
            if translated_count % 10 == 0:
                save_cache()
                
    print(f"\n[DONE] Translated {translated_count} new keys.")
    save_cache()
    
    # Save back to CSV
    temp_path = path + ".tmp"
    with open(temp_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, quoting=csv.QUOTE_MINIMAL)
        writer.writeheader()
        writer.writerows(rows)
    if os.path.exists(temp_path):
        os.replace(temp_path, path)
    print(f"[SUCCESS] Updated {path}")

def translate_row_csv(path, dry_run=False, limit=5):
    print(f"\n[PROCESSING] Row CSV: {path}")
    if not os.path.exists(path):
        print(f"[ERROR] File '{path}' not found!")
        return
        
    # Load all rows
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        for row in reader:
            rows.append(row)
            
    # Group rows by name
    name_to_locales = {}
    for row in rows:
        name = row.get('name', '')
        locale = row.get('locale', '')
        if name not in name_to_locales:
            name_to_locales[name] = {}
        name_to_locales[name][locale] = row
        
    new_rows = []
    translated_count = 0
    
    # Process group by group
    for name, locales in name_to_locales.items():
        # Add all existing rows
        for locale, row in locales.items():
            new_rows.append(row)
            
        # Check if Arabic 'ar' already exists in this group
        if 'ar' in locales:
            continue
            
        # Try to find the English 'default' row to translate from
        default_row = locales.get('default')
        if not default_row:
            continue
            
        if dry_run and translated_count >= limit:
            continue
            
        print(f"\rTranslating achievement {translated_count + 1}...", end="", flush=True)
        
        # Create a new copy for 'ar'
        ar_row = default_row.copy()
        ar_row['locale'] = 'ar'
        
        # Translate each text field
        for field in ['lockedTitle', 'lockedDescription', 'unlockedTitle', 'unlockedDescription', 'flavorText']:
            val = default_row.get(field, '')
            if val:
                ar_row[field] = process_value(val)
                
        new_rows.append(ar_row)
        translated_count += 1
        
        if translated_count % 5 == 0:
            save_cache()
            
    print(f"\n[DONE] Added {translated_count} new Arabic achievements.")
    save_cache()
    
    # Save back to CSV, sorted by name and locale
    new_rows.sort(key=lambda x: (x.get('name', ''), x.get('locale', '')))
    
    temp_path = path + ".tmp"
    with open(temp_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, quoting=csv.QUOTE_MINIMAL)
        writer.writeheader()
        writer.writerows(new_rows)
    if os.path.exists(temp_path):
        os.replace(temp_path, path)
    print(f"[SUCCESS] Updated {path}")

def main():
    if sys.platform.startswith('win'):
        import codecs
        try:
            sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'replace')
            sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'replace')
        except AttributeError:
            pass

    print("=" * 60)
    print("Brotato Arabic Translation Automation Tool")
    print("=" * 60)
    
    load_cache()
    
    while True:
        print("\nSelect Mode:")
        print("1. Dry-Run (Translate first 5 rows of reconstructed_main.csv)")
        print("2. Translate reconstructed_main.csv (Main Game)")
        print("3. Translate reconstructed_dlc.csv (DLC)")
        print("4. Translate achievementLocalizations.csv (Achievements)")
        print("5. Exit")
        
        try:
            choice = input("\nEnter choice (1-5): ").strip()
        except KeyboardInterrupt:
            print("\nExiting.")
            break
            
        if choice == '1':
            translate_column_csv("reconstructed_main.csv", dry_run=True, limit=5)
        elif choice == '2':
            translate_column_csv("reconstructed_main.csv", dry_run=False)
        elif choice == '3':
            translate_column_csv("reconstructed_dlc.csv", dry_run=False)
        elif choice == '4':
            translate_row_csv("achievementLocalizations.csv", dry_run=False)
        elif choice == '5':
            print("Goodbye!")
            break
        else:
            print("Invalid choice!")

if __name__ == '__main__':
    main()
