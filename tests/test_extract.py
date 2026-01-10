import pytest
import pandas as pd
from unittest.mock import Mock, patch, MagicMock
from bs4 import BeautifulSoup
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.extract import get_product_data_from_page, extract_all_products

class TestExtractModule:
    
    @patch('requests.get')
    def test_get_product_data_from_page_success(self, mock_get):
        
        mock_html = '''
        <html>
            <div class="collection-card">
                <div><img class="collection-image" src="test1.jpg"/></div>
                <div class="product-details">
                    <h3 class="product-title">Test Product 1</h3>
                    <div class="price-container"><span class="price">$50.00</span></div>
                    <p>Rating: ⭐ 4.5 / 5</p>
                    <p>3 Colors</p>
                    <p>Size: M</p>
                    <p>Gender: Men</p>
                </div>
            </div>
            <div class="collection-card">
                <div><img class="collection-image" src="test2.jpg"/></div>
                <div class="product-details">
                    <h3 class="product-title">Test Product 2</h3>
                    <div class="price-container"><span class="price">$75.00</span></div>
                    <p>Rating: ⭐ 4.8 / 5</p>
                    <p>2 Colors</p>
                    <p>Size: L</p>
                    <p>Gender: Women</p>
                </div>
            </div>
        </html>
        '''
        
        mock_response = Mock()
        mock_response.content = mock_html.encode('utf-8')
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        products = get_product_data_from_page(1)
        
        assert isinstance(products, list)
        assert len(products) == 2
        assert products[0]['Title'] == 'Test Product 1'
        assert products[0]['Price'] == '$50.00'
        assert products[0]['Rating'] == 'Rating: ⭐ 4.5 / 5'
        assert products[0]['Colors'] == '3 Colors'
        assert products[0]['Size'] == 'Size: M'
        assert products[0]['Gender'] == 'Gender: Men'
        assert 'Timestamp' in products[0]  
    
    @patch('requests.get')
    def test_get_product_data_from_page_empty(self, mock_get):
        
        mock_html = '<html></html>'
        mock_response = Mock()
        mock_response.content = mock_html.encode('utf-8')
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        products = get_product_data_from_page(1)
        
        assert isinstance(products, list)
        assert len(products) == 0
    
    @patch('requests.get')
    def test_get_product_data_from_page_connection_error(self, mock_get):
        
        import requests
        mock_get.side_effect = requests.exceptions.RequestException("Connection error")
        
        products = get_product_data_from_page(1)
        
        assert isinstance(products, list)
        assert len(products) == 0
    
    @patch('utils.extract.get_product_data_from_page')
    def test_extract_all_products(self, mock_get_page):
        mock_get_page.side_effect = [
            [
                {'Title': 'Product 1', 'Price': 'Price $ 10', 'Rating': '4.0 / 5', 
                 'Colors': '1 Colors', 'Size': 'S', 'Gender': 'Male', 'Timestamp': '2026-01-10T10:30:00'},
                {'Title': 'Product 2', 'Price': 'Price $ 20', 'Rating': '4.5 / 5',
                 'Colors': '2 Colors', 'Size': 'M', 'Gender': 'Female', 'Timestamp': '2026-01-10T10:30:00'}
            ],
            [
                {'Title': 'Product 3', 'Price': 'Price $ 30', 'Rating': '5.0 / 5',
                 'Colors': '3 Colors', 'Size': 'L', 'Gender': 'Male', 'Timestamp': '2026-01-10T10:30:00'}
            ]
        ]
        
        df = extract_all_products(max_pages=2)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 3
        assert list(df.columns) == ['Title', 'Price', 'Rating', 'Colors', 'Size', 'Gender', 'Timestamp']

    @patch('requests.get')
    def test_get_product_data_from_page_invalid_html(self, mock_get):
        # test with malformed HTML
        mock_response = Mock()
        mock_response.content = b'<invalid>html'
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        products = get_product_data_from_page(1)
        
        assert isinstance(products, list)
        assert len(products) == 0

    @patch('requests.get')
    def test_get_product_data_from_page_missing_fields(self, mock_get):
        # test with incomplete product data
        mock_html = '''
        <html>
            <div class="collection-card">
                <div><img class="collection-image" src="test.jpg"/></div>
                <div class="product-details">
                    <h3 class="product-title">Incomplete Product</h3>
                </div>
            </div>
        </html>
        '''
        
        mock_response = Mock()
        mock_response.content = mock_html.encode('utf-8')
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        products = get_product_data_from_page(1)
        
        assert isinstance(products, list)

    @patch('requests.get')
    def test_get_product_data_from_page_timeout(self, mock_get):
        # test request timeout
        import requests
        mock_get.side_effect = requests.Timeout("Connection timeout")
        
        products = get_product_data_from_page(1)
        
        assert isinstance(products, list)
        assert len(products) == 0

    @patch('requests.get')
    def test_extract_all_products_zero_pages(self, mock_get):
        # test with zero pages
        mock_response = Mock()
        mock_response.content = b'<html></html>'
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        df = extract_all_products(max_pages=0)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 0

    @patch('requests.get')
    def test_extract_all_products_single_page(self, mock_get):
        # test single page extraction
        mock_html = '''
        <html>
            <div class="collection-card">
                <div><img class="collection-image" src="test.jpg"/></div>
                <div class="product-details">
                    <h3 class="product-title">Single Product</h3>
                    <div class="price-container"><span class="price">$100.00</span></div>
                    <p>Rating: ⭐ 4.5 / 5</p>
                    <p>1 Colors</p>
                    <p>Size: M</p>
                    <p>Gender: Unisex</p>
                </div>
            </div>
        </html>
        '''
        
        mock_response = Mock()
        mock_response.content = mock_html.encode('utf-8')
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        df = extract_all_products(max_pages=1)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) >= 1

    @patch('requests.get')
    def test_get_product_data_special_characters(self, mock_get):
        mock_html = '''
        <html>
            <div class="collection-card">
                <div><img class="collection-image" src="test.jpg"/></div>
                <div class="product-details">
                    <h3 class="product-title">Product "Special" & Test</h3>
                    <div class="price-container"><span class="price">$99.99</span></div>
                    <p>Rating: ⭐ 4.2 / 5</p>
                    <p>5 Colors</p>
                    <p>Size: XL</p>
                    <p>Gender: Women</p>
                </div>
            </div>
        </html>
        '''
        
        mock_response = Mock()
        mock_response.content = mock_html.encode('utf-8')
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response

        products = get_product_data_from_page(1)
        
        assert len(products) > 0
        assert 'Title' in products[0]



def test_extract_module_imports():
    from utils import extract_all_products, get_product_data_from_page
    assert callable(extract_all_products)
    assert callable(get_product_data_from_page)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
