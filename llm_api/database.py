from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
import os
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

# PostgreSQL connection for internal system data (users, query history, etc.)
POSTGRES_URL = os.getenv("POSTGRES_URL", "postgresql://postgres:postgres123@localhost:5432/sql_llm_system")

# External SQL Server connection for AdventureWorks2019 data
EXTERNAL_SQL_SERVER_URL = os.getenv("EXTERNAL_SQL_SERVER_URL")
EXTERNAL_SQL_SERVER_USER = os.getenv("EXTERNAL_SQL_SERVER_USER")
EXTERNAL_SQL_SERVER_PASSWORD = os.getenv("EXTERNAL_SQL_SERVER_PASSWORD")
EXTERNAL_SQL_SERVER_DATABASE = os.getenv("EXTERNAL_SQL_SERVER_DATABASE", "AdventureWorks2019")

# Create PostgreSQL engine for internal system data
postgres_engine = create_engine(POSTGRES_URL, echo=False)

# Create SQL Server engine for external data (if credentials provided)
external_sql_server_engine = None
if all([EXTERNAL_SQL_SERVER_URL, EXTERNAL_SQL_SERVER_USER, EXTERNAL_SQL_SERVER_PASSWORD]):
    external_database_url = f"mssql+pyodbc://{EXTERNAL_SQL_SERVER_USER}:{EXTERNAL_SQL_SERVER_PASSWORD}@{EXTERNAL_SQL_SERVER_URL}/{EXTERNAL_SQL_SERVER_DATABASE}?driver=ODBC+Driver+17+for+SQL+Server"
    external_sql_server_engine = create_engine(external_database_url, echo=False)

# Create session factories
PostgresSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=postgres_engine)
ExternalSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=external_sql_server_engine) if external_sql_server_engine else None

# Base class for models
Base = declarative_base()

def get_postgres_session():
    """Get a PostgreSQL database session for internal system data"""
    db = PostgresSessionLocal()
    try:
        return db
    except Exception as e:
        db.close()
        raise e

def get_external_session():
    """Get an external SQL Server database session for AdventureWorks2019 data"""
    if not ExternalSessionLocal:
        raise Exception("External SQL Server connection not configured")
    db = ExternalSessionLocal()
    try:
        return db
    except Exception as e:
        db.close()
        raise e

async def init_database():
    """Initialize the PostgreSQL database and create tables"""
    try:
        # Import models to ensure they're registered
        from models import User, QueryHistory
        
        # Create tables in PostgreSQL
        Base.metadata.create_all(bind=postgres_engine)
        logger.info("PostgreSQL database initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing PostgreSQL database: {str(e)}")
        raise e

async def test_database_connections():
    """Test both database connections"""
    results = {}
    
    # Test PostgreSQL connection
    try:
        db = get_postgres_session()
        result = db.execute(text("SELECT 1"))
        db.close()
        results["postgres"] = True
        logger.info("PostgreSQL connection successful")
    except Exception as e:
        results["postgres"] = False
        logger.error(f"PostgreSQL connection failed: {str(e)}")
    
    # Test external SQL Server connection
    if external_sql_server_engine:
        try:
            db = get_external_session()
            result = db.execute(text("SELECT 1"))
            db.close()
            results["external_sql_server"] = True
            logger.info("External SQL Server connection successful")
        except Exception as e:
            results["external_sql_server"] = False
            logger.error(f"External SQL Server connection failed: {str(e)}")
    else:
        results["external_sql_server"] = False
        logger.warning("External SQL Server not configured")
    
    return results

async def get_table_schema(table_name: str) -> List[Dict[str, str]]:
    """Get schema information for a specific table from external SQL Server"""
    if not external_sql_server_engine:
        logger.error("External SQL Server not configured")
        return []
    
    try:
        db = get_external_session()
        query = text("""
            SELECT 
                COLUMN_NAME,
                DATA_TYPE,
                IS_NULLABLE,
                COLUMN_DEFAULT
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_NAME = :table_name
            ORDER BY ORDINAL_POSITION
        """)
        
        result = db.execute(query, {"table_name": table_name})
        columns = []
        for row in result:
            columns.append({
                "name": row.COLUMN_NAME,
                "type": row.DATA_TYPE,
                "nullable": row.IS_NULLABLE,
                "default": row.COLUMN_DEFAULT
            })
        db.close()
        return columns
    except Exception as e:
        logger.error(f"Error getting schema for table {table_name}: {str(e)}")
        return []

async def get_table_sample_data(table_name: str, limit: int = 10) -> List[Dict[str, Any]]:
    """Get sample data from a table in external SQL Server"""
    if not external_sql_server_engine:
        logger.error("External SQL Server not configured")
        return []
    
    try:
        db = get_external_session()
        query = text(f"SELECT TOP {limit} * FROM {table_name}")
        result = db.execute(query)
        
        # Get column names
        columns = result.keys()
        
        # Convert to list of dictionaries
        data = []
        for row in result:
            data.append(dict(zip(columns, row)))
        
        db.close()
        return data
    except Exception as e:
        logger.error(f"Error getting sample data for table {table_name}: {str(e)}")
        return []

async def get_available_tables() -> List[str]:
    """Get list of available tables in the external SQL Server database"""
    if not external_sql_server_engine:
        logger.error("External SQL Server not configured")
        return []
    
    try:
        db = get_external_session()
        query = text("""
            SELECT TABLE_NAME 
            FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_TYPE = 'BASE TABLE'
            ORDER BY TABLE_NAME
        """)
        
        result = db.execute(query)
        tables = [row.TABLE_NAME for row in result]
        db.close()
        return tables
    except Exception as e:
        logger.error(f"Error getting available tables: {str(e)}")
        return []

async def execute_query(sql_query: str) -> List[Dict[str, Any]]:
    """Execute a SQL query on external SQL Server and return results"""
    if not external_sql_server_engine:
        logger.error("External SQL Server not configured")
        raise Exception("External SQL Server not configured")
    
    try:
        db = get_external_session()
        result = db.execute(text(sql_query))
        
        # Get column names
        columns = result.keys()
        
        # Convert to list of dictionaries
        data = []
        for row in result:
            data.append(dict(zip(columns, row)))
        
        db.close()
        return data
    except Exception as e:
        logger.error(f"Error executing query: {str(e)}")
        raise e 