import os

file_path = r"c:\dev\Brotato arabic_translation\extracted\Brotato\resources\translations\translations.en.translation"
if not os.path.exists(file_path):
    print("File not found:", file_path)
else:
    with open(file_path, "rb") as f:
        data = f.read(500)
        print("Header length:", len(data))
        print("Hex:", data[:200].hex())
        print("ASCII:", ''.join(chr(b) if 32 <= b < 127 else '.' for b in data[:200]))
