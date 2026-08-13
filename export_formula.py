import os
import sys
import pandas as pd
import zipfile
import shutil

# ---------------------------------------------------------------
# Known valid record starters – based on actual file
# ---------------------------------------------------------------
RECORD_STARTERS = {
    "Oracle Payroll",
    "Auto Indirect",
    "Payroll Run Proration",
    "Payroll Access to HR"
}

def is_record_start(line):
    if "|" not in line:
        return False
    first_token = line.split("|", 1)[0].strip()
    return first_token in RECORD_STARTERS

def load_records(input_file):
    with open(input_file, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    records = []
    i = 0

    if lines and lines[0].startswith("FORMULA_TYPE_CODE|"):
        i = 1

    while i < len(lines):
        if not is_record_start(lines[i]):
            i += 1
            continue

        parts = lines[i].split("|")
        if len(parts) != 7:
            i += 1
            continue

        record = {
            "FORMULA_TYPE_CODE": parts[0].strip(),
            "BASE_FORMULA_NAME": parts[1].strip(),
            "FORMULA_NAME": parts[2].strip(),
            "LEGISLATIVE_DATA_GROUP_NAME": parts[3].strip(),
            "EFFECTIVE_START_DATE": parts[4].strip(),
            "EFFECTIVE_END_DATE": parts[5].strip(),
            "FORMULA_TEXT": "",
            "INTERNAL_FORMULA_NAME": ""
        }

        formula_lines = []
        i += 1
        while i < len(lines) and not is_record_start(lines[i]):
            formula_lines.append(lines[i])
            i += 1

        # -------------------------------------------------------
        # Extract INTERNAL_FORMULA_NAME
        # -------------------------------------------------------
        formula_name_string = ""
        pattern1 = "FORMULA NAME:"
        pattern2 = "Formula Name :"

        for idx, line in enumerate(formula_lines):
            # if pattern1 in line or pattern2 in line:
                #TMK if idx + 1 < len(formula_lines):
                #TMK     formula_name_string = formula_lines[idx + 1].strip()
                #TMK break
            if pattern1 in line:
                formula_name_string = line.split(pattern1, 1)[1].strip()

            elif pattern2 in line:
                formula_name_string = line.split(pattern2, 1)[1].strip()
                
            # Remove trailing spaces + asterisk section
            # Example: "BTU_CP_CREDIT_UNION_FRINGE_EARN_AUTO_INDIRECT                           *"
            formula_name_string = formula_name_string.split("*")[0].strip()
            
        record["INTERNAL_FORMULA_NAME"] = formula_name_string

        # Save formula text
        record["FORMULA_TEXT"] = "\n".join(formula_lines)
        records.append(record)

    return records

def write_excel(records, source_filename):
    base = os.path.splitext(source_filename)[0]
    output_excel = base + "_Result.xlsx"

    df = pd.DataFrame([{
        "FORMULA_TYPE_CODE": r["FORMULA_TYPE_CODE"],
        "BASE_FORMULA_NAME": r["BASE_FORMULA_NAME"],
        "FORMULA_NAME": r["FORMULA_NAME"],
        "LEGISLATIVE_DATA_GROUP_NAME": r["LEGISLATIVE_DATA_GROUP_NAME"],
        "EFFECTIVE_START_DATE": r["EFFECTIVE_START_DATE"],
        "EFFECTIVE_END_DATE": r["EFFECTIVE_END_DATE"],
        "INTERNAL_FORMULA_NAME": r["INTERNAL_FORMULA_NAME"],
        "FILENAME": r["BASE_FORMULA_NAME"] + "_FF.sql"
    } for r in records])

    df.to_excel(output_excel, index=False, engine="openpyxl")
    print("Excel file written:", output_excel)

    return output_excel

def write_sql_files(records):
    out_dir = "ClobFiles"
    os.makedirs(out_dir, exist_ok=True)

    for r in records:
        filename = os.path.join(out_dir, r["BASE_FORMULA_NAME"] + "_FF.sql")
        with open(filename, "w", encoding="utf-8") as f:
            f.write(r["FORMULA_TEXT"])
        print("SQL file written:", filename)

    return out_dir

def write_dat_file(records):
    dat_filename = "FastFormula.dat"

    header = (
        "METADATA|FastFormula|FormulaTypeCode|FormulaCode|FormulaName|"
        "LegislativeDataGroupName|EffectiveStartDate|EffectiveEndDate|FormulaText"
    )

    with open(dat_filename, "w", encoding="utf-8") as f:
        f.write(header + "\n")

        for r in records:
            line = (
                "MERGE|FastFormula|" +
                r["FORMULA_TYPE_CODE"] + "|" +
                r["BASE_FORMULA_NAME"] + "|" +
                r["FORMULA_NAME"] + "|" +
                r["LEGISLATIVE_DATA_GROUP_NAME"] + "|" +
                r["EFFECTIVE_START_DATE"] + "|" +
                r["EFFECTIVE_END_DATE"] + "|" +
                r["BASE_FORMULA_NAME"] + "_FF.sql"
            )
            f.write(line + "\n")

    print("FastFormula.dat created:", dat_filename)
    return dat_filename

def create_zip(records, excel_file, clob_dir, dat_file, source_file):
    zip_name = f"Result_{len(records)}_FastFormula.zip"

    with zipfile.ZipFile(zip_name, "w", zipfile.ZIP_DEFLATED) as zipf:

        zipf.write(excel_file)

        zipf.write(dat_file)

        zipf.write(source_file)

        for root, dirs, files in os.walk(clob_dir):
            for file in files:
                full_path = os.path.join(root, file)
                arcname = os.path.join("ClobFiles", file)
                zipf.write(full_path, arcname)

    print("ZIP file created:", zip_name)
    return zip_name

def cleanup_generated_files(excel_file, clob_dir, dat_file):
    print("Cleaning up generated files...")

    if os.path.exists(excel_file):
        os.remove(excel_file)

    if os.path.exists(dat_file):
        os.remove(dat_file)

    if os.path.exists(clob_dir):
        shutil.rmtree(clob_dir)

    print("Cleanup complete. Source text file preserved.")

def main():
    args = sys.argv[1:]

    if not args or not args[0].startswith("-file="):
        print('Usage: python export_formula.py -file="YourTextFile.txt"')
        sys.exit(1)

    source_file = args[0].replace("-file=", "").strip('"')

    if not os.path.exists(source_file):
        print(f"Error: file not found: {source_file}")
        sys.exit(1)

    records = load_records(source_file)
    print("Records extracted:", len(records))

    excel_file = write_excel(records, source_file)
    clob_dir = write_sql_files(records)
    dat_file = write_dat_file(records)

    zip_file = create_zip(records, excel_file, clob_dir, dat_file, source_file)

    cleanup_generated_files(excel_file, clob_dir, dat_file)

    print("Processing complete.")
    print("ZIP:", zip_file)

if __name__ == "__main__":
    main()