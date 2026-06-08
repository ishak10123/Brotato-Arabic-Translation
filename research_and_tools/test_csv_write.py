import csv
import io

def test():
    from reconstruct import load_keys_from_csv, reconstruct_catalog
    print("Running reconstruction...")
    main_keys = load_keys_from_csv("github_csvs/translations_main.csv")
    main_rows, main_langs = reconstruct_catalog(
        main_keys, 
        r"c:\dev\Brotato arabic_translation\extracted\Brotato\resources\translations",
        "translations"
    )
    
    print(f"Reconstructed {len(main_rows)} rows. Testing write row-by-row...")
    fieldnames = ['key'] + main_langs
    
    for i, row in enumerate(main_rows):
        f = io.StringIO()
        writer = csv.DictWriter(f, fieldnames=fieldnames, quoting=csv.QUOTE_MINIMAL)
        try:
            writer.writerow(row)
        except Exception as e:
            print(f"Error at row {i}:")
            print(f"  Key: {row['key']}")
            print(f"  Row details: {row}")
            print(f"  Exception: {e}")
            # print types of all values
            for k, v in row.items():
                if type(v) != str:
                    print(f"    Type of {k}: {type(v)} (value: {v})")
            break
            
if __name__ == '__main__':
    test()
