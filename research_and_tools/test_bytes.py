with open(r"C:\GOG Games\Brotato\Brotato.pck", "rb") as f:
    header = f.read(120)
    print("Header bytes (hex):", header.hex())
    print("Header bytes (ASCII):", ''.join(chr(b) if 32 <= b < 127 else '.' for b in header))
