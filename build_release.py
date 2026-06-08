import os
import sys
import shutil
import subprocess
import zipfile

def main():
    print("=" * 60)
    print("Brotato Arabic Patch Release Builder")
    print("=" * 60)
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 1. Compile the latest CSVs to translation files first
    print("\n[1/5] Compiling latest CSV translations to extracted/ folder...")
    try:
        import repack_pck
        repack_pck.main()
    except Exception as e:
        print(f"[ERROR] Failed to compile translations: {e}")
        return

    # 2. Check and install PyInstaller if missing
    print("\n[2/5] Checking PyInstaller installation...")
    try:
        subprocess.run(["pyinstaller", "--version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        print("PyInstaller is already installed.")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("PyInstaller not found. Installing via pip...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
            print("Successfully installed PyInstaller.")
        except Exception as e:
            print(f"[ERROR] Failed to install PyInstaller: {e}")
            return

    # 3. Build standalone executable
    print("\n[3/5] Building standalone executable using PyInstaller...")
    pyinstaller_cmd = [
        "pyinstaller",
        "--onefile",
        "--name", "Brotato_Arabic_Patch",
        "--distpath", script_dir,
        "repack_pck.py"
    ]
    try:
        subprocess.run(pyinstaller_cmd, check=True)
        print("[SUCCESS] Standalone executable 'Brotato_Arabic_Patch.exe' created in root.")
    except Exception as e:
        print(f"[ERROR] PyInstaller build failed: {e}")
        return

    # 4. Clean PyInstaller build debris
    print("\n[4/5] Cleaning build debris...")
    build_dir = os.path.join(script_dir, "build")
    spec_file = os.path.join(script_dir, "Brotato_Arabic_Patch.spec")
    if os.path.exists(build_dir):
        shutil.rmtree(build_dir)
    if os.path.exists(spec_file):
        os.remove(spec_file)
    print("Cleaned up build/ and .spec files.")

    # 5. Pack release zip
    print("\n[5/5] Creating release ZIP archive...")
    zip_filename = "Brotato_Arabic_Patch_Release.zip"
    zip_path = os.path.join(script_dir, zip_filename)
    
    # Write a simple player readme file to bundle in the zip
    readme_content = """باقة تعريب لعبة Brotato
========================

طريقة التثبيت السهلة للاعبين:
--------------------------
1. قم بفك الضغط عن هذا المجلد (Brotato_Arabic_Patch_Release.zip).
2. قم بتشغيل الملف التنفيذي `Brotato_Arabic_Patch.exe` (أو شغل `Run_Patch.bat` كمسؤول إذا لزم الأمر).
3. سيبحث البرنامج تلقائيًا عن مسار اللعبة في جهازك (سواء كانت من Steam أو GOG أو مسار مخصص).
4. بعد انتهاء البرنامج بنجاح، افتح اللعبة واذهب إلى الإعدادات (Settings) -> اللغة (Language) -> اختر لغة "العربية" (أو Turkish إذا لم تظهر كلمة العربية).
5. استمتع باللعبة باللغة العربية!

ملاحظات هامة:
-------------
- يقوم البرنامج بأخذ نسخة احتياطية من ملفات اللعبة الأصلية تلقائيًا داخل مجلد `backup` في نفس مكان التثبيت.
- إذا كنت ترغب في إزالة التعريب مستقبلاً، يمكنك ببساطة استرجاع الملفات الأصلية من مجلد `backup` أو التحقق من سلامة ملفات اللعبة عبر Steam.
"""
    readme_path = os.path.join(script_dir, "README_Release_AR.txt")
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(readme_content)

    # Write a simple helper bat file
    bat_content = "@echo off\nBrotato_Arabic_Patch.exe\npause\n"
    bat_path = os.path.join(script_dir, "Run_Patch.bat")
    with open(bat_path, "w", encoding="utf-8") as f:
        f.write(bat_content)

    # Create zip and write files
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # 1. Add exe
        zipf.write(os.path.join(script_dir, "Brotato_Arabic_Patch.exe"), "Brotato_Arabic_Patch.exe")
        # 2. Add helper bat
        zipf.write(bat_path, "Run_Patch.bat")
        # 3. Add release readme
        zipf.write(readme_path, "README_AR.txt")
        # 4. Add extracted folder resources recursively
        extracted_dir = os.path.join(script_dir, "extracted")
        for root, dirs, files in os.walk(extracted_dir):
            for file in files:
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, script_dir)
                zipf.write(full_path, rel_path)

    # Clean up temporary release readme and helper bat in workspace
    if os.path.exists(readme_path):
        os.remove(readme_path)
    if os.path.exists(bat_path):
        os.remove(bat_path)

    print(f"\n[COMPLETE] Release ZIP created successfully: {zip_filename}")
    print("You can distribute this zip directly to players!")

if __name__ == '__main__':
    main()
