import pandas as pd
from pathlib import Path
from typing import Optional
from sqlalchemy import create_engine, text
import os
import json
import gspread
from google.oauth2.service_account import Credentials


def save_to_csv(df: pd.DataFrame, file_path: str) -> bool:
    try:
        Path(file_path).parent.mkdir(parents=True, exist_ok=True)
        
        df.to_csv(file_path, index=False, encoding='utf-8')
        
        print(f"Data successfully saved to CSV: {file_path}")
        print(f"Total rows: {len(df)}")
        print(f"Total columns: {len(df.columns)}")
        
        return True
    
    except Exception as e:
        print(f"Error saving to CSV: {str(e)}")
        return False


def load_from_csv(file_path: str) -> Optional[pd.DataFrame]:
    try:
        if not Path(file_path).exists():
            print(f"File not found: {file_path}")
            return None
        
        df = pd.read_csv(file_path)
        print(f"Data successfully loaded from CSV: {file_path}")
        print(f"Total rows: {len(df)}")
        print(f"Total columns: {len(df.columns)}")
        
        return df
    
    except Exception as e:
        print(f"Error loading CSV: {str(e)}")
        return None


def print_data_summary(df: pd.DataFrame) -> None:
    try:
        # validate input
        if df is None:
            print("Error: DataFrame is None")
            return
        
        if df.empty:
            print("Warning: DataFrame is empty!")
            return
        
        if not isinstance(df, pd.DataFrame):
            print(f"Error: Expected DataFrame, got {type(df)}")
            return
        
        print("\n" + "="*60)
        print("DATA SUMMARY")
        print("="*60)
        
        print(f"\nTotal Records: {len(df)}")
        print(f"Total Columns: {len(df.columns)}")
        
        print("\nColumn Information:")
        print("-" * 60)
        for col in df.columns:
            try:
                dtype = str(df[col].dtype)
                non_null = df[col].notna().sum()
                null_count = df[col].isna().sum()
                print(f"  {col}: {dtype} (Non-null: {non_null}, Null: {null_count})")
            except Exception as col_error:
                print(f"  Error processing column {col}: {str(col_error)}")
        
        print("\nData Types:")
        print("-" * 60)
        print(df.dtypes)
        
        print("\nFirst 5 Rows:")
        print("-" * 60)
        print(df.head())
        
        print("\nStatistical Summary:")
        print("-" * 60)
        try:
            print(df.describe())
        except Exception as stats_error:
            print(f"Could not generate statistics: {str(stats_error)}")
        
        print("\n" + "="*60)
        
    except Exception as e:
        print(f"✗ Error printing data summary: {str(e)}")


def save_to_postgresql(df: pd.DataFrame, db_url: str, table_name: str = 'products') -> bool:
    try:
        engine = create_engine(db_url)
        
        df.to_sql(table_name, engine, if_exists='replace', index=False)
        
        print(f"Data successfully saved to PostgreSQL")
        print(f"Database: {db_url.split('/')[-1]}")
        print(f"Table: {table_name}")
        print(f"Total rows: {len(df)}")
        print(f"Total columns: {len(df.columns)}")
        
        return True
        
    except Exception as e:
        print(f"Error saving to PostgreSQL: {str(e)}")
        return False


def load_from_postgresql(db_url: str, table_name: str = 'products') -> Optional[pd.DataFrame]:
    try:
        engine = create_engine(db_url)
        df = pd.read_sql_table(table_name, engine)
        
        print(f"Data successfully loaded from PostgreSQL")
        print(f"Table: {table_name}")
        print(f"Total rows: {len(df)}")
        print(f"Total columns: {len(df.columns)}")
        
        return df
        
    except Exception as e:
        print(f"Error loading from PostgreSQL: {str(e)}")
        return None

def save_to_google_sheets(df: pd.DataFrame, spreadsheet_id: str, credentials_file: str = 'client_secret.json', worksheet_name: str = 'Products') -> bool:
    try:
        print(f"Saving data to Google Sheets...")
        
        credentials = Credentials.from_service_account_file(
            credentials_file,
            scopes=['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']
        )
        
        client = gspread.authorize(credentials)
        
        spreadsheet = client.open_by_key(spreadsheet_id)
        
        try:
            worksheet = spreadsheet.worksheet(worksheet_name)
        except gspread.exceptions.WorksheetNotFound:
            worksheet = spreadsheet.add_worksheet(title=worksheet_name, rows=len(df) + 1, cols=len(df.columns))
        
        worksheet.clear()
        
        data_to_write = [df.columns.tolist()] + df.values.tolist()
        
        worksheet.update(data_to_write)
        
        print(f"Data successfully saved to Google Sheets")
        print(f"Spreadsheet ID: {spreadsheet_id}")
        print(f"Worksheet: {worksheet_name}")
        print(f"Total rows: {len(df)}")
        print(f"Total columns: {len(df.columns)}")
        
        return True
        
    except Exception as e:
        print(f"Error saving to Google Sheets: {str(e)}")
        return False


def load_from_google_sheets(spreadsheet_id: str, credentials_file: str = 'client_secret.json', worksheet_name: str = 'Products') -> Optional[pd.DataFrame]:
    try:
        print(f"Loading data from Google Sheets...")
        
        credentials = Credentials.from_service_account_file(
            credentials_file,
            scopes=['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']
        )
        
        client = gspread.authorize(credentials)
        
        spreadsheet = client.open_by_key(spreadsheet_id)
        
        worksheet = spreadsheet.worksheet(worksheet_name)
        
        data = worksheet.get_all_values()
        
        if not data or len(data) < 1:
            print("Worksheet is empty")
            return None
        
        headers = data[0]
        rows = data[1:]
        df = pd.DataFrame(rows, columns=headers)
        
        print(f"Data successfully loaded from Google Sheets")
        print(f"Worksheet: {worksheet_name}")
        print(f"Total rows: {len(df)}")
        print(f"Total columns: {len(df.columns)}")
        
        return df
        
    except Exception as e:
        print(f"Error loading from Google Sheets: {str(e)}")
        return None