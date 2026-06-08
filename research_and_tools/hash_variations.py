def godot_hash(d, p_str):
    if d == 0:
        d = 0x1000193
    for char in p_str.encode('utf-8'):
        d = ((d * 0x1000193) & 0xFFFFFFFF) ^ char
    return d

variations = [
    "ITEM_BLOOD_DONATION",
    "item_blood_donation",
    "Blood Donation",
    "blood donation",
    "Blood_Donation",
    "blood_donation",
    "BloodDonation",
    "blooddonation",
    "Loc_keys",
    "loc_keys"
]

target = 1154012702 # 0x44C8D61E

for var in variations:
    h = godot_hash(0, var)
    print(f"'{var}' -> {h} (hex: 0x{h:08X})")
    if h == target:
        print("MATCH!")
