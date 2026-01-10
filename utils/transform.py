import pandas as pd
import re
from typing import Tuple

def clean_price(price_text: str) -> int:
    if pd.isna(price_text) or price_text == "Price Unavailable":
        return 0
    
    try:
        match = re.search(r'\$\s*([\d.]+)', str(price_text))
        if match:
            price_usd = float(match.group(1))
            price_rp = int(price_usd * 16000)
            return price_rp
        else:
            return 0
    except (ValueError, TypeError):
        return 0


def clean_rating(rating_text: str) -> float:
    if pd.isna(rating_text):
        return 0.0
    
    try:
        text = str(rating_text).lower()

        if 'invalid' in text:
            return 0.0
        
        match = re.search(r'([\d.]+)', str(rating_text))
        if match:
            rating = float(match.group(1))
            if 0 <= rating <= 5:
                return rating
            else:
                return 0.0
        else:
            return 0.0
    except (ValueError, TypeError):
        return 0.0


def clean_colors(colors_text: str) -> int:
    if pd.isna(colors_text):
        return 0
    
    try:
        match = re.search(r'(\d+)', str(colors_text))
        if match:
            return int(match.group(1))
        else:
            return 0
    except (ValueError, TypeError):
        return 0


def clean_size(size_text: str) -> str:
    if pd.isna(size_text):
        return "Unknown"
    
    try:
        text = str(size_text).strip()

        text = re.sub(r'^[Ss]ize\s*:\s*', '', text).strip()
        
        valid_sizes = ['S', 'M', 'L', 'XL', 'XXL', 'One Size', 'Free Size', 'Unknown']
        if text in valid_sizes or (text and text.upper() in [s.upper() for s in valid_sizes]):
            return text.upper() if len(text) <= 3 else text
        else:
            return text if text else "Unknown"
    except Exception:
        return "Unknown"


def clean_gender(gender_text: str) -> str:
    if pd.isna(gender_text):
        return "Unknown"
    
    try:
        text = str(gender_text).strip()
        
        text = re.sub(r'^[Gg]ender\s*:\s*', '', text).strip()
        
        text_lower = text.lower()
        
        if any(x in text_lower for x in ['men', 'male', 'man']):
            if 'female' not in text_lower and 'women' not in text_lower and 'woman' not in text_lower:
                return "Male"
        
        if any(x in text_lower for x in ['women', 'female', 'woman']):
            return "Female"
        
        return "Unknown"
    except Exception:
        return "Unknown"


def transform_data(df: pd.DataFrame) -> pd.DataFrame:
    try:
        # validate input
        if df is None or df.empty:
            print("Warning: Input dataframe is empty!")
            return pd.DataFrame()
        
        required_columns = ['Title', 'Price', 'Rating', 'Colors', 'Size', 'Gender']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            print(f"Error: Missing required columns: {missing_columns}")
            return pd.DataFrame()
        
        print("Starting data transformation...")
        
        df_clean = df.copy()
        
        # transform price column
        print("Transforming Price column...")
        df_clean['Price'] = df_clean['Price'].apply(clean_price)
        
        # transform rating column
        print("Transforming Rating column...")
        df_clean['Rating'] = df_clean['Rating'].apply(clean_rating)
        
        # transform colors column
        print("Transforming Colors column...")
        df_clean['Colors'] = df_clean['Colors'].apply(clean_colors)
        
        # transform size column
        print("Transforming Size column...")
        df_clean['Size'] = df_clean['Size'].apply(clean_size)
        
        # transform gender column
        print("Transforming Gender column...")
        df_clean['Gender'] = df_clean['Gender'].apply(clean_gender)
        
        # clean title column
        print("Cleaning Title column...")
        df_clean['Title'] = df_clean['Title'].apply(lambda x: str(x).strip())
        
        # remove rows with unknown products
        print("Removing invalid products...")
        initial_count = len(df_clean)
        df_clean = df_clean[df_clean['Title'] != "Unknown Product"]
        removed_invalid = initial_count - len(df_clean)
        print(f"Removed {removed_invalid} invalid products")
        
        # remove rows with no price
        initial_count = len(df_clean)
        df_clean = df_clean[df_clean['Price'] > 0]
        removed_no_price = initial_count - len(df_clean)
        print(f"Removed {removed_no_price} products with no price")
        
        # remove null values
        print("Removing null values...")
        initial_count = len(df_clean)
        df_clean = df_clean.dropna()
        removed_nulls = initial_count - len(df_clean)
        print(f"Removed {removed_nulls} rows with null values")
        
        # remove duplicates
        print("Removing duplicates...")
        initial_count = len(df_clean)
        df_clean = df_clean.drop_duplicates(subset=['Title', 'Price', 'Size', 'Gender'], keep='first')
        removed_duplicates = initial_count - len(df_clean)
        print(f"Removed {removed_duplicates} duplicate rows")
        
        # reset index
        df_clean = df_clean.reset_index(drop=True)
        
        print(f"Transformation complete! Final record count: {len(df_clean)}")
        
        return df_clean
        
    except KeyError as e:
        print(f"✗ Error: Missing column {e}")
        return pd.DataFrame()
    except Exception as e:
        print(f"✗ Error during transformation: {str(e)}")
        return pd.DataFrame()


def validate_data(df: pd.DataFrame) -> Tuple[bool, list]:
    issues = []
    
    # check for null values
    null_counts = df.isnull().sum()
    if null_counts.sum() > 0:
        issues.append(f"Found null values: {null_counts[null_counts > 0].to_dict()}")
    
    # check price column
    if (df['Price'] <= 0).any():
        issues.append(f"Found invalid prices (<=0): {(df['Price'] <= 0).sum()} rows")
    
    # check rating column
    if (df['Rating'] < 0) .any() or (df['Rating'] > 5).any():
        issues.append(f"Found invalid ratings (not 0-5): {((df['Rating'] < 0) | (df['Rating'] > 5)).sum()} rows")
    
    # check colors column
    if (df['Colors'] < 0).any():
        issues.append(f"Found negative colors: {(df['Colors'] < 0).sum()} rows")
    
    # check for duplicates
    if df.duplicated(subset=['Title', 'Price', 'Size', 'Gender']).any():
        issues.append(f"Found duplicate rows: {df.duplicated(subset=['Title', 'Price', 'Size', 'Gender']).sum()}")
    
    is_valid = len(issues) == 0
    return is_valid, issues
