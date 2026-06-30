# API Creation

A simple FastAPI application with health and integration routes as per the asignment.git git branvgit

## Getting Started

1. Create and activate a virtual environment
2. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```
3. Run the app
   ```bash
   uvicorn app.main:app --reload
   ```

## Project Structure

- app/main.py - FastAPI app entry point
- app/routes/ - API routes
- app/services/ - External service logic
- app/models/ - Pydantic schemas
- app/config/ - Configuration settings

## Notes

- Environment variables are stored in .env
- The project uses FastAPI and Uvicorn

