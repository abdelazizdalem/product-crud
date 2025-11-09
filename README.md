# product-crud

## Tech Stack

- **FastAPI** - Web framework
- **SQLAlchemy** - ORM
- **Pydantic** - Data validation
- **PostgreSQL** - Database
- **Redis** - Caching
- **Docker** - Containerization
- **pytest** - Testing

## Running the Project

```bash
docker-compose up
```

API available at: http://localhost:8000

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
fastapi dev app/main.py
```

## Testing

```bash
pytest
```

## Notes

- Database seeds automatically with 10,000 products on first run
- API docs available at: http://localhost:8000/docs
- Postman collection available at: `postman_collection.json`

