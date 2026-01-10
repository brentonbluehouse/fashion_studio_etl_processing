import pytest
import pandas as pd
import tempfile
from pathlib import Path
import sys
from unittest.mock import patch, MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.load import save_to_csv, load_from_csv, print_data_summary, save_to_google_sheets, load_from_google_sheets


class TestSaveToCSV:
    
    def test_save_to_csv_success(self):
        df = pd.DataFrame({
            'Title': ['Product 1', 'Product 2'],
            'Price': [800000, 1600000],
            'Rating': [4.5, 4.8],
            'Colors': [3, 2],
            'Size': ['M', 'L'],
            'Gender': ['Male', 'Female']
        })
        
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "test_products.csv"
            
            result = save_to_csv(df, str(file_path))
            
            assert result == True
            assert file_path.exists()
    
    def test_save_to_csv_creates_directory(self):
        df = pd.DataFrame({
            'Title': ['Product 1'],
            'Price': [800000],
            'Rating': [4.5],
            'Colors': [3],
            'Size': ['M'],
            'Gender': ['Male']
        })
        
        with tempfile.TemporaryDirectory() as temp_dir:
            nested_path = Path(temp_dir) / "nested" / "dir" / "test.csv"
            
            result = save_to_csv(df, str(nested_path))
            
            assert result == True
            assert nested_path.exists()
            assert nested_path.parent.exists()
    
    def test_save_to_csv_file_content(self):
        df = pd.DataFrame({
            'Title': ['Product 1', 'Product 2'],
            'Price': [800000, 1600000],
            'Rating': [4.5, 4.8],
            'Colors': [3, 2],
            'Size': ['M', 'L'],
            'Gender': ['Male', 'Female']
        })
        
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "test_products.csv"
            
            save_to_csv(df, str(file_path))
            
            loaded_df = pd.read_csv(file_path)
            assert len(loaded_df) == len(df)
            assert list(loaded_df.columns) == list(df.columns)
    
    def test_save_to_csv_empty_dataframe(self):
        df = pd.DataFrame()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "test_empty.csv"
            
            result = save_to_csv(df, str(file_path))
            
            assert result == True
            assert file_path.exists()


class TestLoadFromCSV:
    
    def test_load_from_csv_success(self):
        original_df = pd.DataFrame({
            'Title': ['Product 1', 'Product 2'],
            'Price': [800000, 1600000],
            'Rating': [4.5, 4.8],
            'Colors': [3, 2],
            'Size': ['M', 'L'],
            'Gender': ['Male', 'Female']
        })
        
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "test_products.csv"
            original_df.to_csv(file_path, index=False)
            
            loaded_df = load_from_csv(str(file_path))
            
            assert loaded_df is not None
            assert isinstance(loaded_df, pd.DataFrame)
            assert len(loaded_df) == len(original_df)
            assert list(loaded_df.columns) == list(original_df.columns)
    
    def test_load_from_csv_file_not_found(self):
        result = load_from_csv("/invalid/path/file.csv")
        
        assert result is None
    
    def test_load_from_csv_preserves_data_types(self):
        original_df = pd.DataFrame({
            'Title': ['Product 1'],
            'Price': [800000],
            'Rating': [4.5],
            'Colors': [3],
            'Size': ['M'],
            'Gender': ['Male'],
            'Timestamp': ['2024-01-10T12:00:00']
        })
        
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "test_types.csv"
            original_df.to_csv(file_path, index=False)
            
            loaded_df = load_from_csv(str(file_path))

            assert loaded_df['Price'].dtype in ['int64', 'int32']
            assert loaded_df['Rating'].dtype in ['float64', 'float32']
            assert 'Timestamp' in loaded_df.columns  


class TestPrintDataSummary:
    
    def test_print_data_summary_success(self, capsys):
        df = pd.DataFrame({
            'Title': ['Product 1', 'Product 2'],
            'Price': [800000, 1600000],
            'Rating': [4.5, 4.8],
            'Colors': [3, 2],
            'Size': ['M', 'L'],
            'Gender': ['Male', 'Female']
        })
        
        try:
            print_data_summary(df)
            captured = capsys.readouterr()
            assert "DATA SUMMARY" in captured.out
            assert "Total Records: 2" in captured.out
        except Exception as e:
            pytest.fail(f"print_data_summary raised {type(e).__name__}: {str(e)}")
    
    def test_print_data_summary_with_null_values(self, capsys):
        df = pd.DataFrame({
            'Title': ['Product 1', None],
            'Price': [800000, 1600000],
            'Rating': [4.5, None],
            'Colors': [3, 2],
            'Size': ['M', 'L'],
            'Gender': ['Male', 'Female']
        })
        
        try:
            print_data_summary(df)
            captured = capsys.readouterr()
            assert "DATA SUMMARY" in captured.out
        except Exception as e:
            pytest.fail(f"print_data_summary raised {type(e).__name__}: {str(e)}")
    
    def test_print_data_summary_empty_dataframe(self, capsys):
        df = pd.DataFrame({
            'Title': [],
            'Price': [],
            'Rating': [],
            'Colors': [],
            'Size': [],
            'Gender': []
        })
        
        try:
            print_data_summary(df)
            captured = capsys.readouterr()
            assert "Total Records: 0" in captured.out
        except Exception as e:
            pytest.fail(f"print_data_summary raised {type(e).__name__}: {str(e)}")


class TestLoadModuleIntegration:
    
    def test_save_and_load_roundtrip(self):
        original_df = pd.DataFrame({
            'Title': ['Product 1', 'Product 2', 'Product 3'],
            'Price': [800000, 1600000, 2400000],
            'Rating': [4.5, 4.8, 3.2],
            'Colors': [3, 2, 4],
            'Size': ['M', 'L', 'S'],
            'Gender': ['Male', 'Female', 'Male']
        })
        
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "test_roundtrip.csv"
            
            save_success = save_to_csv(original_df, str(file_path))
            assert save_success == True
            
            loaded_df = load_from_csv(str(file_path))
            assert loaded_df is not None
            
            assert len(loaded_df) == len(original_df)
            assert list(loaded_df.columns) == list(original_df.columns)
            assert loaded_df.iloc[0]['Title'] == original_df.iloc[0]['Title']


class TestPostgreSQL:
    
    def test_save_to_postgresql_mock(self):
        
        from unittest.mock import patch, MagicMock
        from utils.load import save_to_postgresql
        
        df = pd.DataFrame({
            'Title': ['Product 1', 'Product 2'],
            'Price': [800000, 1600000],
            'Rating': [4.5, 4.8],
            'Colors': [3, 2],
            'Size': ['M', 'L'],
            'Gender': ['Male', 'Female'],
            'Timestamp': ['2024-01-10T12:00:00', '2024-01-10T12:01:00']
        })
        
        with patch('utils.load.create_engine') as mock_engine:
            mock_connection = MagicMock()
            mock_engine.return_value = mock_connection
            
            result = save_to_postgresql(df, 'postgresql+psycopg2://user:pass@localhost:5432/db')
            
            assert result == True
            mock_connection.to_sql.called or mock_engine.called
    
    def test_load_from_postgresql_mock(self):
        
        from unittest.mock import patch, MagicMock
        from utils.load import load_from_postgresql
        
        mock_df = pd.DataFrame({
            'Title': ['Product 1'],
            'Price': [800000],
            'Rating': [4.5],
            'Colors': [3],
            'Size': ['M'],
            'Gender': ['Male'],
            'Timestamp': ['2024-01-10T12:00:00']
        })
        
        
        with patch('utils.load.create_engine') as mock_engine:
            with patch('pandas.read_sql_table') as mock_read:
                mock_read.return_value = mock_df
                mock_engine.return_value = MagicMock()
                
                result = load_from_postgresql('postgresql+psycopg2://user:pass@localhost:5432/db')
                
                assert result is not None
                assert isinstance(result, pd.DataFrame)


def test_load_module_imports():
    from utils import save_to_csv, load_from_csv, print_data_summary, save_to_postgresql, load_from_postgresql, save_to_google_sheets, load_from_google_sheets
    assert callable(save_to_csv)
    assert callable(load_from_csv)
    assert callable(print_data_summary)
    assert callable(save_to_postgresql)
    assert callable(load_from_postgresql)
    assert callable(save_to_google_sheets)
    assert callable(load_from_google_sheets)


class TestGoogleSheets:
    
    def test_save_to_google_sheets_mock(self):
        df = pd.DataFrame({
            'Title': ['Product 1', 'Product 2'],
            'Price': [800000, 1600000],
            'Rating': [4.5, 4.8],
            'Colors': [3, 2],
            'Size': ['M', 'L'],
            'Gender': ['Male', 'Female'],
            'Timestamp': ['2026-01-10T10:30:00', '2026-01-10T10:30:00']
        })
        
        with patch('utils.load.Credentials.from_service_account_file') as mock_creds:
            with patch('utils.load.gspread.authorize') as mock_auth:
                
                mock_client = MagicMock()
                mock_auth.return_value = mock_client
                
                mock_spreadsheet = MagicMock()
                mock_client.open_by_key.return_value = mock_spreadsheet
                
                mock_worksheet = MagicMock()
                mock_spreadsheet.worksheet.return_value = mock_worksheet
                
                result = save_to_google_sheets(
                    df,
                    '1FJm35pZXkW_xVuVzGQLoXFQz8GfBTomS-c9RUY6JB3Q',
                    'client_secret.json',
                    'Products'
                )
                
                assert result == True
                mock_client.open_by_key.assert_called_once()
                mock_worksheet.clear.assert_called_once()
                mock_worksheet.update.assert_called_once()
    
    def test_load_from_google_sheets_mock(self):
        with patch('utils.load.Credentials.from_service_account_file') as mock_creds:
            with patch('utils.load.gspread.authorize') as mock_auth:
                
                mock_client = MagicMock()
                mock_auth.return_value = mock_client
                
                mock_spreadsheet = MagicMock()
                mock_client.open_by_key.return_value = mock_spreadsheet
                
                mock_worksheet = MagicMock()
                mock_worksheet.get_all_values.return_value = [
                    ['Title', 'Price', 'Rating', 'Colors', 'Size', 'Gender', 'Timestamp'],
                    ['Product 1', '800000', '4.5', '3', 'M', 'Male', '2026-01-10T10:30:00'],
                    ['Product 2', '1600000', '4.8', '2', 'L', 'Female', '2026-01-10T10:30:00']
                ]
                mock_spreadsheet.worksheet.return_value = mock_worksheet
                
                result = load_from_google_sheets(
                    '1FJm35pZXkW_xVuVzGQLoXFQz8GfBTomS-c9RUY6JB3Q',
                    'client_secret.json',
                    'Products'
                )
                
                assert result is not None
                assert isinstance(result, pd.DataFrame)
                assert len(result) == 2
                assert list(result.columns) == ['Title', 'Price', 'Rating', 'Colors', 'Size', 'Gender', 'Timestamp']
    
    def test_save_to_google_sheets_error_handling(self):
        df = pd.DataFrame({
            'Title': ['Product 1'],
            'Price': [800000]
        })
        
        with patch('utils.load.Credentials.from_service_account_file') as mock_creds:
            mock_creds.side_effect = Exception("Invalid credentials")
            
            result = save_to_google_sheets(
                df,
                'invalid_id',
                'nonexistent.json'
            )
            
            assert result == False
    
    def test_load_from_google_sheets_empty_sheet(self):
        with patch('utils.load.Credentials.from_service_account_file') as mock_creds:
            with patch('utils.load.gspread.authorize') as mock_auth:

                mock_client = MagicMock()
                mock_auth.return_value = mock_client
                
                mock_spreadsheet = MagicMock()
                mock_client.open_by_key.return_value = mock_spreadsheet
                
                mock_worksheet = MagicMock()
                mock_worksheet.get_all_values.return_value = []
                mock_spreadsheet.worksheet.return_value = mock_worksheet
                
                result = load_from_google_sheets(
                    '1FJm35pZXkW_xVuVzGQLoXFQz8GfBTomS-c9RUY6JB3Q',
                    'client_secret.json'
                )
                
                assert result is None


class TestSaveToPostgreSQL:
    
    def test_save_to_postgresql_success_mock(self):
        df = pd.DataFrame({
            'Title': ['Product 1', 'Product 2'],
            'Price': [800000, 1600000],
            'Rating': [4.5, 4.8],
            'Colors': [3, 2],
            'Size': ['M', 'L'],
            'Gender': ['Male', 'Female'],
            'Timestamp': ['2026-01-10T10:30:00', '2026-01-10T10:30:00']
        })
        
        with patch('utils.load.create_engine') as mock_engine:
            mock_connection = MagicMock()
            mock_engine.return_value = mock_connection
            
            from utils.load import save_to_postgresql
            result = save_to_postgresql(df, 'postgresql+psycopg2://user:pass@localhost:5432/db')
            
            assert result == True
            mock_engine.assert_called_once()

    def test_save_to_postgresql_error_handling(self):
        df = pd.DataFrame({
            'Title': ['Product 1'],
            'Price': [800000]
        })
        
        with patch('utils.load.create_engine') as mock_engine:
            mock_engine.side_effect = Exception("Database connection error")
            
            from utils.load import save_to_postgresql
            result = save_to_postgresql(df, 'invalid_url')
            
            assert result == False


class TestLoadFromPostgreSQL:
    
    def test_load_from_postgresql_success_mock(self):
        with patch('utils.load.create_engine') as mock_engine:
            with patch('pandas.read_sql_table') as mock_read:
                mock_df = pd.DataFrame({
                    'Title': ['Product 1', 'Product 2'],
                    'Price': [800000, 1600000],
                    'Rating': [4.5, 4.8],
                    'Colors': [3, 2],
                    'Size': ['M', 'L'],
                    'Gender': ['Male', 'Female'],
                    'Timestamp': ['2026-01-10T10:30:00', '2026-01-10T10:30:00']
                })
                mock_read.return_value = mock_df
                
                from utils.load import load_from_postgresql
                result = load_from_postgresql('postgresql+psycopg2://user:pass@localhost:5432/db')
                
                assert result is not None
                assert isinstance(result, pd.DataFrame)
                assert len(result) == 2

    def test_load_from_postgresql_error_handling(self):
        with patch('utils.load.create_engine') as mock_engine:
            mock_engine.side_effect = Exception("Connection failed")
            
            from utils.load import load_from_postgresql
            result = load_from_postgresql('invalid_url')
            
            assert result is None


class TestCSVWithTimestamp:
    
    def test_save_csv_with_timestamp_column(self):
        df = pd.DataFrame({
            'Title': ['Product 1', 'Product 2'],
            'Price': [800000, 1600000],
            'Rating': [4.5, 4.8],
            'Colors': [3, 2],
            'Size': ['M', 'L'],
            'Gender': ['Male', 'Female'],
            'Timestamp': ['2026-01-10T10:30:00', '2026-01-10T10:30:00']
        })
        
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "test_with_timestamp.csv"
            
            result = save_to_csv(df, str(file_path))
            
            assert result == True
            assert file_path.exists()
            
            loaded_df = load_from_csv(str(file_path))
            assert 'Timestamp' in loaded_df.columns
            assert loaded_df['Timestamp'].iloc[0] == '2026-01-10T10:30:00'

    def test_load_csv_with_numeric_conversion(self):
        df = pd.DataFrame({
            'Title': ['Product 1'],
            'Price': [800000],
            'Rating': [4.5],
            'Colors': [3],
            'Size': ['M'],
            'Gender': ['Male'],
            'Timestamp': ['2026-01-10T10:30:00']
        })
        
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "test_numeric.csv"
            save_to_csv(df, str(file_path))
            
            loaded_df = load_from_csv(str(file_path))
            
            assert loaded_df['Price'].dtype in ['int64', 'int32']
            assert loaded_df['Rating'].dtype in ['float64', 'float32']


class TestPrintDataSummaryEdgeCases:
    
    def test_print_data_summary_large_dataset(self):
        df = pd.DataFrame({
            'Title': [f'Product {i}' for i in range(100)],
            'Price': [800000 + i*1000 for i in range(100)],
            'Rating': [4.0 + (i % 5) * 0.2 for i in range(100)],
            'Colors': [i % 10 + 1 for i in range(100)],
            'Size': ['M', 'L', 'S', 'XL', 'XXL'] * 20,
            'Gender': ['Male', 'Female'] * 50
        })
        
        import io
        import sys
        from contextlib import redirect_stdout
        
        f = io.StringIO()
        with redirect_stdout(f):
            print_data_summary(df)
        
        output = f.getvalue()
        assert len(output) > 0

    def test_print_data_summary_with_missing_values(self):
        df = pd.DataFrame({
            'Title': ['Product 1', None, 'Product 3'],
            'Price': [800000, None, 1600000],
            'Rating': [4.5, 4.8, None],
            'Colors': [3, 2, 1],
            'Size': [None, 'L', 'M'],
            'Gender': ['Male', None, 'Female']
        })
        
        import io
        from contextlib import redirect_stdout
        
        f = io.StringIO()
        with redirect_stdout(f):
            print_data_summary(df)
        
        output = f.getvalue()
        assert len(output) > 0

