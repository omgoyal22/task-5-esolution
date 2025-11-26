import os
import pandas as pd

def process_formatting(input_path: str, output_path: str) -> None:
    """Reads an Excel file, cleans all sheets, and writes to a new Excel file"""
    xls = pd.ExcelFile(input_path)
    sheet_names = xls.sheet_names
    cleaned_sheets = {}

    def find_header_row(df):
        for i in range(min(10, len(df))):
            if df.iloc[i].notna().sum() > 2:
                return i
        return 0

    for sheet_name in sheet_names:
        df_raw = pd.read_excel(input_path, sheet_name=sheet_name, header=None)
        header_row_index = find_header_row(df_raw)
        print(f"Processing {input_path} → Sheet '{sheet_name}' → Row {header_row_index + 1} as header")

        new_header = df_raw.iloc[header_row_index]
        df_clean = df_raw.iloc[header_row_index + 1:].copy()
        df_clean.columns = new_header
        df_clean.reset_index(drop=True, inplace=True)

        cleaned_sheets[sheet_name] = df_clean

    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        for sheet, data in cleaned_sheets.items():
            data.to_excel(writer, sheet_name=sheet, index=False)

    print(f"✅ Cleaned and saved: {output_path}")
