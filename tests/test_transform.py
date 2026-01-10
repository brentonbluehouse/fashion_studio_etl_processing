import pytest
import pandas as pd
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.transform import (
    clean_price, clean_rating, clean_colors, clean_size, clean_gender,
    transform_data, validate_data
)

class TestCleanPrice:
    
    def test_clean_price_valid(self):
        assert clean_price("Price $ 50") == 800000  # 50 * 16000
        assert clean_price("Price $ 10") == 160000
        assert clean_price("Price $ 100.5") == 1608000  # 100.5 * 16000
    
    def test_clean_price_invalid(self):
        assert clean_price("Price Unavailable") == 0
        assert clean_price("") == 0
        assert clean_price(None) == 0
        assert clean_price("Invalid") == 0
    
    def test_clean_price_edge_cases(self):
        assert clean_price("$ 0") == 0
        assert isinstance(clean_price("Price $ 25"), int)


class TestCleanRating:
    
    def test_clean_rating_valid(self):
        assert clean_rating("4.5 / 5") == 4.5
        assert clean_rating("4") == 4.0
        assert clean_rating("3.8") == 3.8
        assert clean_rating("5.0 / 5") == 5.0
    
    def test_clean_rating_invalid(self):
        assert clean_rating("Invalid Rating") == 0.0
        assert clean_rating("") == 0.0
        assert clean_rating(None) == 0.0
    
    def test_clean_rating_out_of_range(self):
        assert clean_rating("10") == 0.0  
        assert clean_rating("6.5") == 0.0  
        assert isinstance(clean_rating("3.5"), float)


class TestCleanColors:
    
    def test_clean_colors_valid(self):
        assert clean_colors("3 Colors") == 3
        assert clean_colors("5") == 5
        assert clean_colors("1 Colors") == 1
    
    def test_clean_colors_invalid(self):
        assert clean_colors("No Colors") == 0
        assert clean_colors("") == 0
        assert clean_colors(None) == 0
    
    def test_clean_colors_edge_cases(self):
        assert clean_colors("0 Colors") == 0
        assert clean_colors("100") == 100
        assert isinstance(clean_colors("5"), int)


class TestCleanSize:
    
    def test_clean_size_valid(self):
        assert clean_size("Size: M") == "M"
        assert clean_size("L") == "L"
        assert clean_size("Size: XL") == "XL"
        assert clean_size("One Size") == "One Size"
    
    def test_clean_size_invalid(self):
        assert clean_size("") == "Unknown"
        assert clean_size(None) == "Unknown"
        assert clean_size("Invalid Size") == "Invalid Size"
    
    def test_clean_size_normalization(self):
        assert clean_size("m") in ["M", "m"]
        assert clean_size("Size : S") == "S"


class TestCleanGender:
    
    def test_clean_gender_valid(self):
        assert clean_gender("Gender: Male") == "Male"
        assert clean_gender("Female") == "Female"
        assert clean_gender("Male") == "Male"
        assert clean_gender("Gender: Female") == "Female"
    
    def test_clean_gender_invalid(self):
        assert clean_gender("") == "Unknown"
        assert clean_gender(None) == "Unknown"
        assert clean_gender("Invalid") == "Unknown"
        assert clean_gender("Male and Female") == "Female"  
    
    def test_clean_gender_case_insensitive(self):
        assert clean_gender("male") == "Male"
        assert clean_gender("FEMALE") == "Female"


class TestTransformData:
    
    def test_transform_data_basic(self):
        raw_data = pd.DataFrame({
            'Title': ['Product 1', 'Product 2'],
            'Price': ['Price $ 50', 'Price $ 100'],
            'Rating': ['4.5 / 5', '4.8 / 5'],
            'Colors': ['3 Colors', '2 Colors'],
            'Size': ['Size: M', 'L'],
            'Gender': ['Gender: Male', 'Female'],
            'Timestamp': ['2026-01-10T10:30:00', '2026-01-10T10:30:00']
        })
        
        clean_data = transform_data(raw_data)
        
        assert isinstance(clean_data, pd.DataFrame)
        assert len(clean_data) > 0
        assert clean_data['Price'].dtype in ['int64', 'int32']
        assert clean_data['Rating'].dtype in ['float64', 'float32']
        assert clean_data['Colors'].dtype in ['int64', 'int32']
        assert 'Timestamp' in clean_data.columns  # verify timestamp preserved
    
    def test_transform_data_removes_invalid(self):
        raw_data = pd.DataFrame({
            'Title': ['Product 1', 'Unknown Product', 'Product 3'],
            'Price': ['Price $ 50', 'Price Unavailable', 'Price $ 100'],
            'Rating': ['4.5 / 5', '4.0 / 5', '3.8 / 5'],
            'Colors': ['3 Colors', '2 Colors', '1 Colors'],
            'Size': ['M', 'L', 'S'],
            'Gender': ['Male', 'Female', 'Male']
        })
        
        clean_data = transform_data(raw_data)
        
        assert len(clean_data) < len(raw_data)
        assert 'Unknown Product' not in clean_data['Title'].values
        assert 0 not in clean_data['Price'].values


class TestValidateData:
    
    def test_validate_data_valid(self):
        clean_data = pd.DataFrame({
            'Title': ['Product 1', 'Product 2'],
            'Price': [800000, 1600000],
            'Rating': [4.5, 4.8],
            'Colors': [3, 2],
            'Size': ['M', 'L'],
            'Gender': ['Male', 'Female']
        })
        
        is_valid, issues = validate_data(clean_data)
        
        assert is_valid == True
        assert len(issues) == 0
    
    def test_validate_data_invalid_prices(self):
        invalid_data = pd.DataFrame({
            'Title': ['Product 1'],
            'Price': [0],  
            'Rating': [4.5],
            'Colors': [3],
            'Size': ['M'],
            'Gender': ['Male']
        })
        
        is_valid, issues = validate_data(invalid_data)
        
        assert is_valid == False
        assert len(issues) > 0
    
    def test_validate_data_null_values(self):
        invalid_data = pd.DataFrame({
            'Title': ['Product 1', None],
            'Price': [800000, 1600000],
            'Rating': [4.5, 4.8],
            'Colors': [3, 2],
            'Size': ['M', 'L'],
            'Gender': ['Male', 'Female']
        })
        
        is_valid, issues = validate_data(invalid_data)
        
        assert is_valid == False
        assert len(issues) > 0


def test_transform_module_imports():
    from utils import transform_data, validate_data
    assert callable(transform_data)
    assert callable(validate_data)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
