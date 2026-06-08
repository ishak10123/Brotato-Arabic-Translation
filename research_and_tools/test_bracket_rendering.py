import sys

def simulate_ltr_draw(text, out):
    out.write(f"Logical string: {text}\n")
    # To show how it looks, we can also print it character by character
    chars = []
    for c in text:
        chars.append(c)
    out.write(f"Chars list:     {chars}\n\n")

# Values
val_range_name = "ﺡﻭﺍﺮﺘﻳ" # يتراوح reversed
val_range_val = "400"
val_range_type = "ﺖﺣﻭﺍﺮﺗ" # تراوحت reversed

with open('research_and_tools/stats_translation_debug.txt', 'w', encoding='utf-8') as out:
    # Template 1: The one currently in CSV
    template_csv = "){2} ({1}: {0}"
    formatted_csv = template_csv.replace("{0}", val_range_name).replace("{1}", val_range_val).replace("{2}", val_range_type)
    out.write("--- Using CSV Template: ){2} ({1}: {0} ---\n")
    simulate_ltr_draw(formatted_csv, out)

    # Template 2: English Template
    template_en = "{0}: {1} ({2})"
    formatted_en = template_en.replace("{0}", val_range_name).replace("{1}", val_range_val).replace("{2}", val_range_type)
    out.write("--- Using English Template: {0}: {1} ({2}) ---\n")
    simulate_ltr_draw(formatted_en, out)
