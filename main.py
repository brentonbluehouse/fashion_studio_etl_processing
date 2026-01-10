import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from utils import (
    extract_all_products,
    transform_data,
    validate_data,
    save_to_csv,
    save_to_postgresql,
    save_to_google_sheets,
    print_data_summary
)


def main():
    print("="*70)
    print("ETL PIPELINE - FASHION STUDIO DATA EXTRACTION - Begin Awikwok process")
    print("="*70)
    
    print("\n[STEP 1/3] EXTRACTING DATA FROM FASHION STUDIO...")
    print("-" * 70)
    
    try:
        df_raw = extract_all_products(max_pages=50)
        
        if df_raw.empty:
            print("No data extracted! Check your internet connection.")
            return False
        
        print(f"Extraction successful! Got {len(df_raw)} raw records")
        
    except Exception as e:
        print(f"Error during extraction: {str(e)}")
        return False
    
    print("\n[STEP 2/3] TRANSFORMING DATA...")
    print("-" * 70)
    
    try:
        df_clean = transform_data(df_raw)
        
        if df_clean.empty:
            print("Transformation resulted in empty dataset!")
            return False
        
        print(f"Transfaormation successful! Got {len(df_clean)} clean records")
        
        is_valid, issues = validate_data(df_clean)
        if is_valid:
            print("Data validation passed!!")
        else:
            print("Data validation warnings:")
            for issue in issues:
                print(f"  - {issue}")
        
    except Exception as e:
        print(f"Error during transformation: {str(e)}")
        return False
    
    print("\n[STEP 3/3] LOADING DATA TO REPOSITORY...")
    print("-" * 70)
    
    try:
        current_dir = Path(__file__).parent
        output_file = current_dir / "products.csv"
        
        success = save_to_csv(df_clean, str(output_file))
        
        if not success:
            print("Error saving data to CSV!")
            return False
        
        db_url = os.getenv(
            'DATABASE_URL',
            'postgresql+psycopg2://postgres:postgres@localhost:5432/productsdb'
        )
        
        db_save_success = save_to_postgresql(df_clean, db_url, 'products')
        
        if not db_save_success:
            print("Warning: Could not save to PostgreSQL (check database connection)")
        else:
            print("Data successfully saved to PostgreSQL!")
    
        
        sheets_id = os.getenv(
            'SPREADSHEET_ID',
            '1FJm35pZXkW_xVuVzGQLoXFQz8GfBTomS-c9RUY6JB3Q'
        )
        
        if Path('client_secret.json').exists():
            sheets_save_success = save_to_google_sheets(df_clean, sheets_id, 'client_secret.json', 'Products')
            if not sheets_save_success:
                print("Warning: Could not save to Google Sheets (check credentials)")
            else:
                print("Data successfully saved to Google Sheets!")
        else:
            print("Warning: client_secret.json not found - skipping Google Sheets save")
        
        print("Load successful!!!")
        
    except Exception as e:
        print(f"Error during loading: {str(e)}")
        return False
    
    # SUMMARY
    print("\n" + "="*70)
    print("ETL PIPELINE SUMMARY")
    print("="*70)
    print(f"Raw Records Extracted: {len(df_raw)}")
    print(f"Clean Records Loaded: {len(df_clean)}")
    print(f"Records Removed: {len(df_raw) - len(df_clean)}")
    print(f"Output File: {output_file}")
    print("="*70)
    
    print_data_summary(df_clean)
    
    print("\nETL PIPELINE COMPLETED SUCCESSFULLY - Finished the awikwok awok")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
