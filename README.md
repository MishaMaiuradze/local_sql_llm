# SQL LLM - Natural Language to SQL Interface

A local Large Language Model (LLM) system that converts natural language queries to SQL and provides both results and the corresponding SQL query. Built with Python, FastAPI, React, and Docker Compose.

## Features

- **Natural Language to SQL**: Convert plain English questions to SQL queries
- **Real-time Processing**: WebSocket support for live query processing
- **Model Training**: Train the LLM on your specific database schema
- **User Authentication**: Secure login and user management
- **Query History**: Track and review past queries
- **Docker Deployment**: Complete containerized setup for Windows Docker Desktop
- **Modern UI**: Beautiful, responsive web interface built with React and Tailwind CSS
- **Dual Database Architecture**: PostgreSQL for internal system data, external SQL Server for business data

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web UI        │    │   LLM API       │    │   PostgreSQL    │
│   (React)       │◄──►│   (FastAPI)     │◄──►│   (System Data) │
│   Port: 3000    │    │   Port: 8000    │    │   Port: 5432    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │   Redis Cache   │    │   External SQL  │
                       │   Port: 6379    │    │   Server        │
                       └─────────────────┘    │   (AdventureWorks│
                                              │   Port: 1433)    │
                                              └─────────────────┘
```

## Prerequisites

- Windows 10/11 with Docker Desktop installed
- At least 8GB RAM (16GB recommended for model training)
- External SQL Server with AdventureWorks2019 database
- PostgreSQL (included in Docker setup for internal system data)

## Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd local_sql_llm
   ```

2. **Configure external SQL Server connection**
   ```bash
   # Option 1: Use the interactive setup script
   python setup.py
   
   # Option 2: Manual configuration
   cp env.example .env
   # Edit .env file with your SQL Server credentials
   ```

3. **Start the services**
   ```bash
   docker-compose up -d
   ```

4. **Access the application**
   - Web UI: http://localhost:3000
   - API Documentation: http://localhost:8000/docs
   - Default login: `admin` / `admin123`

## Detailed Setup

### 1. Environment Configuration

The application uses environment variables for configuration. Create a `.env` file based on `env.example`:

```env
# External SQL Server Configuration (for AdventureWorks2019 data)
EXTERNAL_SQL_SERVER_URL=your-sql-server-host:1433
EXTERNAL_SQL_SERVER_USER=your-username
EXTERNAL_SQL_SERVER_PASSWORD=your-password
EXTERNAL_SQL_SERVER_DATABASE=AdventureWorks2019

# Security
SECRET_KEY=your-super-secret-key-change-this-in-production

# Optional: Override default PostgreSQL credentials
# POSTGRES_USER=postgres
# POSTGRES_PASSWORD=postgres123
# POSTGRES_DB=sql_llm_system
```

### 2. Database Architecture

The system uses a dual database approach:

- **PostgreSQL (Internal)**: Manages user authentication, query history, and system data
- **SQL Server (External)**: Contains the AdventureWorks2019 business data

### 3. Model Training

1. Navigate to the Training page in the web UI
2. Select tables you want to train the model on
3. Click "Start Training"
4. The model will learn your database schema and improve query accuracy

## Usage

### Making Queries

1. **Login** to the web interface
2. **Navigate** to the Query Interface
3. **Ask questions** in natural language:
   - "Show me all customers from California"
   - "What's the average order value?"
   - "List products with their categories"
   - "Count orders by month"

### Example Queries

| Natural Language | Generated SQL |
|------------------|---------------|
| "Show me all customers" | `SELECT * FROM Customer` |
| "Count the number of orders" | `SELECT COUNT(*) FROM SalesOrderHeader` |
| "What is the average order value?" | `SELECT AVG(TotalDue) FROM SalesOrderHeader` |
| "Show me products with their categories" | `SELECT p.Name, c.Name FROM Product p JOIN ProductCategory c ON p.ProductCategoryID = c.ProductCategoryID` |

## API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login user

### Queries
- `POST /query` - Submit natural language query
- `GET /tables` - Get available database tables

### Training
- `POST /train` - Train model on selected tables

### WebSocket
- `WS /ws/{client_id}` - Real-time communication

## Development

### Backend (Python/FastAPI)

```bash
cd llm_api
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend (React)

```bash
cd web_ui
npm install
npm start
```

### Database

```bash
# Connect to SQL Server container
docker exec -it local_sql_llm_sqlserver_1 /opt/mssql-tools/bin/sqlcmd -S localhost -U sa -P YourStrong@Passw0rd
```

## Model Architecture

The LLM system uses:
- **Base Model**: Microsoft DialoGPT for natural language understanding
- **Fine-tuning**: Custom training on database schemas
- **Embeddings**: Sentence transformers for semantic search
- **Caching**: Redis for query result caching

## Security Features

- JWT-based authentication
- Password hashing with bcrypt
- CORS protection
- Input validation and sanitization
- SQL injection prevention

## Monitoring and Logs

```bash
# View all container logs
docker-compose logs

# View specific service logs
docker-compose logs llm_api
docker-compose logs web_ui
docker-compose logs sqlserver
```

## Troubleshooting

### Common Issues

1. **Port conflicts**: Ensure ports 3000, 8000, 1433, and 6379 are available
2. **Memory issues**: Increase Docker memory allocation to 8GB+
3. **Database connection**: Check SQL Server container is running
4. **Model loading**: Ensure sufficient disk space for model files

### Performance Optimization

- Use SSD storage for better I/O performance
- Allocate sufficient RAM for model training
- Enable Docker volume caching
- Monitor resource usage during training

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions:
- Check the troubleshooting section
- Review the API documentation at `/docs`
- Open an issue on GitHub

## Roadmap

- [ ] Advanced query optimization
- [ ] Multi-database support
- [ ] Query performance analytics
- [ ] Advanced model fine-tuning
- [ ] Mobile app support
- [ ] Integration with BI tools 