from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import uvicorn
import os
import json
import asyncio
from typing import List, Optional
import logging

from auth import get_current_user, create_access_token, verify_password
from database import get_postgres_session, init_database
from models import User, UserCreate, QueryRequest, QueryResponse, TrainingRequest
from llm_service import LLMService
from websocket_manager import ConnectionManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="SQL LLM API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# WebSocket manager
manager = ConnectionManager()

# LLM Service
llm_service = LLMService()

@app.on_event("startup")
async def startup_event():
    """Initialize database and LLM service on startup"""
    await init_database()
    await llm_service.initialize()

@app.get("/")
async def root():
    return {"message": "SQL LLM API is running"}

@app.post("/auth/register", response_model=dict)
async def register(user: UserCreate):
    """Register a new user"""
    db = get_postgres_session()
    try:
        # Check if user already exists
        existing_user = db.query(User).filter(User.username == user.username).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Username already registered")
        
        # Create new user
        hashed_password = verify_password(user.password, user.password)  # This will be fixed in auth.py
        new_user = User(username=user.username, hashed_password=hashed_password)
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        return {"message": "User registered successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@app.post("/auth/login")
async def login(username: str, password: str):
    """Login user and return access token"""
    db = get_postgres_session()
    try:
        user = db.query(User).filter(User.username == username).first()
        if not user or not verify_password(password, user.hashed_password):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        access_token = create_access_token(data={"sub": user.username})
        return {"access_token": access_token, "token_type": "bearer"}
    finally:
        db.close()

@app.post("/query", response_model=QueryResponse)
async def query_database(
    request: QueryRequest,
    current_user: User = Depends(get_current_user)
):
    """Query the database using natural language"""
    try:
        result = await llm_service.process_query(request.query, current_user.username)
        return QueryResponse(
            query=request.query,
            sql_query=result["sql_query"],
            result=result["result"],
            explanation=result["explanation"]
        )
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/train")
async def train_model(
    request: TrainingRequest,
    current_user: User = Depends(get_current_user)
):
    """Train the LLM on database schema and sample data"""
    try:
        await llm_service.train_model(request.tables, current_user.username)
        return {"message": "Training completed successfully"}
    except Exception as e:
        logger.error(f"Error during training: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/tables")
async def get_tables(current_user: User = Depends(get_current_user)):
    """Get available database tables"""
    try:
        tables = await llm_service.get_available_tables()
        return {"tables": tables}
    except Exception as e:
        logger.error(f"Error getting tables: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    """WebSocket endpoint for real-time communication"""
    await manager.connect(websocket, client_id)
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Process the message
            if message.get("type") == "query":
                result = await llm_service.process_query(message["query"], client_id)
                await manager.send_personal_message(
                    json.dumps({
                        "type": "query_response",
                        "data": result
                    }), 
                    websocket
                )
    except WebSocketDisconnect:
        manager.disconnect(websocket, client_id)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000) 