import requests
from bs4 import BeautifulSoup
import pandas as pd
from typing import List, Dict
from datetime import datetime


def get_product_data_from_page(page_num: int) -> List[Dict]:
    try:
        if page_num == 1:
            url = "https://fashion-studio.dicoding.dev/"
        else:
            url = f"https://fashion-studio.dicoding.dev/page{page_num}"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        products = []
        
        extraction_time = datetime.now().isoformat()
        
        product_items = soup.find_all('div', class_='collection-card')
        
        for item in product_items:
            try:
                title_elem = item.find('h3', class_='product-title')
                title = title_elem.get_text(strip=True) if title_elem else "Unknown Product"
                
                price_elem = item.find('span', class_='price')
                price_text = price_elem.get_text(strip=True) if price_elem else "Price Unavailable"
                
                paragraphs = item.find_all('p')
                
                rating_text = "0"
                colors_text = "0"
                size = "Unknown"
                gender = "Unknown"
                
                for p in paragraphs:
                    p_text = p.get_text(strip=True)
                    
                    if "Rating:" in p_text:
                        rating_text = p_text
                    elif "Colors" in p_text:
                        colors_text = p_text
                    elif "Size:" in p_text:
                        size = p_text
                    elif "Gender:" in p_text:
                        gender = p_text
                
                product = {
                    'Title': title,
                    'Price': price_text,
                    'Rating': rating_text,
                    'Colors': colors_text,
                    'Size': size,
                    'Gender': gender,
                    'Timestamp': extraction_time
                }
                
                products.append(product)
            except Exception as e:
                print(f"Error parsing product item: {str(e)}")
                continue
        
        return products
    
    except requests.exceptions.RequestException as e:
        print(f"Error fetching page {page_num}: {str(e)}")
        return []


def extract_all_products(max_pages: int = 50) -> pd.DataFrame:
    all_products = []
    
    print(f"Starting extraction from {max_pages} pages...")
    
    for page in range(1, max_pages + 1):
        print(f"Extracting page {page}/{max_pages}...", end=" ")
        
        products = get_product_data_from_page(page)
        all_products.extend(products)
        
        print(f"Got {len(products)} products")
    
    df = pd.DataFrame(all_products)
    print(f"\nTotal products extracted: {len(df)}")
    
    return df
