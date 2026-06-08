import arabic_reshaper
from bidi.algorithm import get_display

reshaper = arabic_reshaper.ArabicReshaper(
    arabic_reshaper.config_for_true_type_font(
        "C:\\Windows\\Fonts\\arial.ttf",
        arabic_reshaper.ENABLE_ALL_LIGATURES
    )
)

def test_bidi(text, base_dir=None):
    reshaped = reshaper.reshape(text)
    if base_dir:
        visual = get_display(reshaped, base_dir=base_dir)
    else:
        visual = get_display(reshaped)
    return visual

with open('research_and_tools/stats_translation_debug.txt', 'w', encoding='utf-8') as out:
    test_cases = [
        ("الضرر: {0} ({1})", "الضرر: {0} ({1})"),
        ("أسلحة {0}", "{0} weapons"),
        ("يلحق [color=red]{0}[/color] ضرر", "Deals [color=red]{0}[/color] damage"),
        ("المستوى {0}", "Level {0}"),
        ("ضربة حرجة: {0} (احتمال {1}%)", "Critical: {0} ({1}% chance)")
    ]
    
    for ar, en in test_cases:
        out.write(f"Original EN: {en}\n")
        out.write(f"Original AR: {ar}\n")
        out.write(f"  Default Bidi: {test_bidi(ar)}\n")
        out.write(f"  RTL Bidi (R): {test_bidi(ar, 'R')}\n")
        out.write(f"  LTR Bidi (L): {test_bidi(ar, 'L')}\n\n")
