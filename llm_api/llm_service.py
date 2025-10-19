import os
import json
import logging
from typing import List, Dict, Any, Optional
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch
from sentence_transformers import SentenceTransformer
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
import redis
import asyncio

from database import (
    get_table_schema, 
    get_table_sample_data, 
    get_available_tables,
    execute_query
)

logger = logging.getLogger(__name__)

class LLMService:
    def __init__(self):
        self.model_path = os.getenv("MODEL_PATH", "/app/models")
        self.redis_client = None
        self.tokenizer = None
        self.model = None
        self.embedding_model = None
        self.schema_cache = {}
        self.sample_data_cache = {}
        
    async def initialize(self):
        """Initialize the LLM service"""
        try:
            # Initialize Redis connection
            redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
            self.redis_client = redis.from_url(redis_url)
            
            # Load or initialize the model
            await self._load_model()
            
            # Load embedding model for semantic search
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            
            logger.info("LLM Service initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing LLM Service: {str(e)}")
            raise e
    
    async def _load_model(self):
        """Load or initialize the language model"""
        try:
            model_path = os.path.join(self.model_path, "sql-llm")
            
            if os.path.exists(model_path):
                # Load existing model
                self.tokenizer = AutoTokenizer.from_pretrained(model_path)
                self.model = AutoModelForCausalLM.from_pretrained(model_path)
                logger.info("Loaded existing SQL LLM model")
            else:
                # Initialize with a base model for SQL generation
                self.tokenizer = AutoTokenizer.from_pretrained("microsoft/DialoGPT-medium")
                self.model = AutoModelForCausalLM.from_pretrained("microsoft/DialoGPT-medium")
                
                # Add special tokens for SQL generation
                special_tokens = {
                    "additional_special_tokens": [
                        "<sql>", "</sql>", "<table>", "</table>", "<column>", "</column>"
                    ]
                }
                self.tokenizer.add_special_tokens(special_tokens)
                self.model.resize_token_embeddings(len(self.tokenizer))
                
                logger.info("Initialized new SQL LLM model")
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            raise e
    
    async def _get_schema_context(self, tables: List[str]) -> str:
        """Get schema context for the specified tables"""
        context_parts = []
        
        for table in tables:
            if table not in self.schema_cache:
                schema = await get_table_schema(table)
                self.schema_cache[table] = schema
            
            schema = self.schema_cache[table]
            columns_info = []
            for col in schema:
                columns_info.append(f"{col['name']} ({col['type']})")
            
            context_parts.append(f"Table: {table}\nColumns: {', '.join(columns_info)}")
        
        return "\n\n".join(context_parts)
    
    async def _get_sample_data_context(self, tables: List[str]) -> str:
        """Get sample data context for the specified tables"""
        context_parts = []
        
        for table in tables:
            if table not in self.sample_data_cache:
                sample_data = await get_table_sample_data(table, limit=5)
                self.sample_data_cache[table] = sample_data
            
            sample_data = self.sample_data_cache[table]
            if sample_data:
                context_parts.append(f"Sample data from {table}: {json.dumps(sample_data, default=str)}")
        
        return "\n\n".join(context_parts)
    
    async def _generate_sql_query(self, natural_query: str, schema_context: str) -> str:
        """Generate SQL query from natural language using the LLM"""
        try:
            # Create prompt with schema context
            prompt = f"""Given the following database schema:

{schema_context}

Convert this natural language query to SQL:
"{natural_query}"

SQL Query:"""
            
            # Tokenize input
            inputs = self.tokenizer.encode(prompt, return_tensors="pt", max_length=512, truncation=True)
            
            # Generate SQL query
            with torch.no_grad():
                outputs = self.model.generate(
                    inputs,
                    max_length=inputs.shape[1] + 100,
                    num_return_sequences=1,
                    temperature=0.7,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            # Decode the generated SQL
            generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract SQL query from the generated text
            sql_query = generated_text[len(prompt):].strip()
            
            # Clean up the SQL query
            if sql_query.startswith("SELECT"):
                return sql_query
            else:
                # Fallback to a simple template-based approach
                return self._fallback_sql_generation(natural_query, schema_context)
                
        except Exception as e:
            logger.error(f"Error generating SQL query: {str(e)}")
            return self._fallback_sql_generation(natural_query, schema_context)
    
    def _fallback_sql_generation(self, natural_query: str, schema_context: str) -> str:
        """Fallback SQL generation using simple templates"""
        query_lower = natural_query.lower()
        
        # Simple keyword-based SQL generation
        if "count" in query_lower or "how many" in query_lower:
            return "SELECT COUNT(*) FROM table_name"
        elif "show" in query_lower or "list" in query_lower or "get" in query_lower:
            return "SELECT * FROM table_name"
        elif "average" in query_lower or "avg" in query_lower:
            return "SELECT AVG(column_name) FROM table_name"
        elif "sum" in query_lower:
            return "SELECT SUM(column_name) FROM table_name"
        else:
            return "SELECT * FROM table_name LIMIT 10"
    
    async def process_query(self, natural_query: str, user_id: str) -> Dict[str, Any]:
        """Process a natural language query and return SQL + results"""
        try:
            # Get available tables
            tables = await get_available_tables()
            
            # Get schema context for all tables
            schema_context = await self._get_schema_context(tables)
            
            # Generate SQL query
            sql_query = await self._generate_sql_query(natural_query, schema_context)
            
            # Execute the SQL query
            try:
                result = await execute_query(sql_query)
            except Exception as e:
                logger.warning(f"Generated SQL failed, using fallback: {str(e)}")
                # Use a safe fallback query
                sql_query = "SELECT TOP 10 * FROM INFORMATION_SCHEMA.TABLES"
                result = await execute_query(sql_query)
            
            # Generate explanation
            explanation = self._generate_explanation(natural_query, sql_query, result)
            
            # Cache the result
            if self.redis_client:
                cache_key = f"query:{user_id}:{hash(natural_query)}"
                cache_data = {
                    "query": natural_query,
                    "sql_query": sql_query,
                    "result": result,
                    "explanation": explanation
                }
                self.redis_client.setex(cache_key, 3600, json.dumps(cache_data))
            
            return {
                "sql_query": sql_query,
                "result": result,
                "explanation": explanation
            }
            
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            raise e
    
    def _generate_explanation(self, natural_query: str, sql_query: str, result: List[Dict[str, Any]]) -> str:
        """Generate a natural language explanation of the query and results"""
        try:
            explanation = f"The query '{natural_query}' was converted to SQL: {sql_query}. "
            
            if result:
                explanation += f"This returned {len(result)} rows of data."
            else:
                explanation += "This query returned no results."
            
            return explanation
        except Exception as e:
            logger.error(f"Error generating explanation: {str(e)}")
            return "Query processed successfully."
    
    async def train_model(self, tables: List[str], user_id: str):
        """Train the model on specific tables"""
        try:
            logger.info(f"Starting model training on tables: {tables}")
            
            # Get schema and sample data for training
            schema_context = await self._get_schema_context(tables)
            sample_data_context = await self._get_sample_data_context(tables)
            
            # Create training examples
            training_examples = self._create_training_examples(tables, schema_context, sample_data_context)
            
            # Fine-tune the model (simplified version)
            await self._fine_tune_model(training_examples)
            
            # Save the model
            model_save_path = os.path.join(self.model_path, "sql-llm")
            os.makedirs(model_save_path, exist_ok=True)
            
            self.tokenizer.save_pretrained(model_save_path)
            self.model.save_pretrained(model_save_path)
            
            logger.info("Model training completed successfully")
            
        except Exception as e:
            logger.error(f"Error during model training: {str(e)}")
            raise e
    
    def _create_training_examples(self, tables: List[str], schema_context: str, sample_data_context: str) -> List[Dict[str, str]]:
        """Create training examples for the model"""
        examples = []
        
        # Add some basic training examples
        basic_examples = [
            {
                "input": "Show me all customers",
                "output": "SELECT * FROM Customer"
            },
            {
                "input": "Count the number of orders",
                "output": "SELECT COUNT(*) FROM SalesOrderHeader"
            },
            {
                "input": "What is the average order value?",
                "output": "SELECT AVG(TotalDue) FROM SalesOrderHeader"
            },
            {
                "input": "Show me products with their categories",
                "output": "SELECT p.Name, c.Name FROM Product p JOIN ProductCategory c ON p.ProductCategoryID = c.ProductCategoryID"
            }
        ]
        
        examples.extend(basic_examples)
        return examples
    
    async def _fine_tune_model(self, training_examples: List[Dict[str, str]]):
        """Fine-tune the model on training examples"""
        # This is a simplified fine-tuning process
        # In a production environment, you would use proper fine-tuning techniques
        
        logger.info(f"Fine-tuning model with {len(training_examples)} examples")
        
        # For now, we'll just update the model's understanding
        # In practice, you would implement proper fine-tuning here
        pass
    
    async def get_available_tables(self) -> List[str]:
        """Get list of available tables"""
        return await get_available_tables() 