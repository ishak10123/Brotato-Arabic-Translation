import json

with open('brotato_translation_cache.json', encoding='utf-8') as f:
    cache = json.load(f)
    
    keys = [
        "XYZT_0: XYZT_1",
        "XYZT_0: XYZT_1 (XYZT_2)",
        "XYZT_0: XYZT_1 (-XYZT_2% damage)",
        "XYZT_0: XYZT_1 (XYZT_2% chance)"
    ]
    
    with open('research_and_tools/stats_translation_debug.txt', 'w', encoding='utf-8') as out:
        for k in keys:
            out.write(f"Cache Key: {k}\n")
            out.write(f"  Translation: {cache.get(k, 'Not Found')}\n\n")
