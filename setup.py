#!/usr/bin/env python3
"""
Setup script for SQL LLM system
Helps configure environment variables for external SQL Server connection
"""

import os
import sys

def create_env_file():
    """Create .env file with user input"""
    print("SQL LLM Setup")
    print("=" * 50)
    print("This script will help you configure the external SQL Server connection.")
    print()
    
    # Check if .env already exists
    if os.path.exists('.env'):
        overwrite = input(".env file already exists. Overwrite? (y/N): ").lower()
        if overwrite != 'y':
            print("Setup cancelled.")
            return
    
    # Get SQL Server configuration
    print("Please provide your SQL Server connection details:")
    print()
    
    server_url = input("SQL Server URL (e.g., localhost:1433 or your-server:1433): ").strip()
    if not server_url:
        print("Error: SQL Server URL is required.")
        return
    
    username = input("SQL Server Username: ").strip()
    if not username:
        print("Error: Username is required.")
        return
    
    password = input("SQL Server Password: ").strip()
    if not password:
        print("Error: Password is required.")
        return
    
    database = input("Database name (default: AdventureWorks2019): ").strip()
    if not database:
        database = "AdventureWorks2019"
    
    # Generate secret key
    import secrets
    secret_key = secrets.token_urlsafe(32)
    
    # Create .env content
    env_content = f"""# External SQL Server Configuration (for AdventureWorks2019 data)
EXTERNAL_SQL_SERVER_URL={server_url}
EXTERNAL_SQL_SERVER_USER={username}
EXTERNAL_SQL_SERVER_PASSWORD={password}
EXTERNAL_SQL_SERVER_DATABASE={database}

# Security
SECRET_KEY={secret_key}

# Optional: Override default PostgreSQL credentials
# POSTGRES_USER=postgres
# POSTGRES_PASSWORD=postgres123
# POSTGRES_DB=sql_llm_system
"""
    
    # Write .env file
    try:
        with open('.env', 'w') as f:
            f.write(env_content)
        print()
        print("✅ .env file created successfully!")
        print()
        print("Next steps:")
        print("1. Verify your SQL Server connection details")
        print("2. Run: docker-compose up -d")
        print("3. Access the application at: http://localhost:3000")
        print("4. Login with: admin / admin123")
        
    except Exception as e:
        print(f"Error creating .env file: {e}")
        return

def test_connection():
    """Test the SQL Server connection"""
    print("Testing SQL Server connection...")
    
    if not os.path.exists('.env'):
        print("Error: .env file not found. Run setup first.")
        return
    
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    # Test connection
    try:
        import pyodbc
        import os
        
        server_url = os.getenv('EXTERNAL_SQL_SERVER_URL')
        username = os.getenv('EXTERNAL_SQL_SERVER_USER')
        password = os.getenv('EXTERNAL_SQL_SERVER_PASSWORD')
        database = os.getenv('EXTERNAL_SQL_SERVER_DATABASE')
        
        if not all([server_url, username, password, database]):
            print("Error: Missing required environment variables.")
            return
        
        # Create connection string
        conn_str = f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server_url};DATABASE={database};UID={username};PWD={password}"
        
        # Test connection
        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        
        print("✅ SQL Server connection successful!")
        
    except ImportError:
        print("Error: pyodbc not installed. Install it with: pip install pyodbc")
    except Exception as e:
        print(f"❌ SQL Server connection failed: {e}")
        print("Please check your connection details and try again.")

def main():
    """Main setup function"""
    if len(sys.argv) > 1:
        command = sys.argv[1]
        if command == "test":
            test_connection()
        else:
            print("Usage: python setup.py [test]")
    else:
        create_env_file()

if __name__ == "__main__":
    main() 