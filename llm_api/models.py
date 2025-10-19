from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from typing import List, Optional, Dict, Any
from datetime import datetime

Base = declarative_base()

# SQLAlchemy Models
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    hashed_password = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class QueryHistory(Base):
    __tablename__ = "query_history"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer)
    query = Column(Text)
    sql_query = Column(Text)
    result = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

# Pydantic Models for API
class UserCreate(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    query: str
    sql_query: str
    result: List[Dict[str, Any]]
    explanation: str

class TrainingRequest(BaseModel):
    tables: List[str]

class TrainingResponse(BaseModel):
    message: str
    tables_trained: List[str]

class TableInfo(BaseModel):
    name: str
    columns: List[Dict[str, str]]
    row_count: int

class TablesResponse(BaseModel):
    tables: List[TableInfo] 