import os
from sqlalchemy import create_engine, text, event
from sqlalchemy.pool import StaticPool

# Database connection parameters
DB_USER = os.getenv('DB_USER', 'postgres')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'postgres')
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = os.getenv('DB_PORT', '5432')
DB_NAME = 'productsdb'

POSTGRES_URL = f'postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/postgres'
DATABASE_URL = f'postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'


def create_database():
    try:
        print(f"Creating database '{DB_NAME}'...")
        
        engine = create_engine(
            POSTGRES_URL,
            isolation_level="AUTOCOMMIT"
        )
        
        with engine.connect() as connection:
            result = connection.execute(
                text(f"SELECT 1 FROM pg_database WHERE datname = '{DB_NAME}'")
            )
            
            if result.fetchone():
                print(f"Database '{DB_NAME}' already exists")
            else:
                connection.execute(text(f'CREATE DATABASE "{DB_NAME}"'))
                print(f"Database '{DB_NAME}' created successfully")
        
        return True
        
    except Exception as e:
        print(f"✗ Error creating database: {str(e)}")
        return False


def create_tables():
    try:
        print(f"Creating tables in '{DB_NAME}'...")
        
        engine = create_engine(DATABASE_URL)
        
        with engine.connect() as connection:
            connection.execute(text('''
                CREATE TABLE IF NOT EXISTS products (
                    id SERIAL PRIMARY KEY,
                    title VARCHAR(255) NOT NULL,
                    price INTEGER NOT NULL,
                    rating FLOAT,
                    colors INTEGER,
                    size VARCHAR(50),
                    gender VARCHAR(50),
                    timestamp VARCHAR(50),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            '''))
            
            connection.commit()
            print("Tables created successfully")
        
        return True
        
    except Exception as e:
        print(f"Error creating tables: {str(e)}")
        return False


def main():
    print("="*60)
    print("PostgreSQL Database Setup")
    print("="*60)
    
    if not create_database():
        return False
    
    if not create_tables():
        return False
    
    print("\n" + "="*60)
    print("Database setup completed successfully!")
    print(f"Connection URL: {DATABASE_URL}")
    print("="*60)
    
    return True


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
