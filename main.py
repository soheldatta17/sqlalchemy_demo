"""
Run the FastAPI app defined in the `app` package.

Usage:
    python main.py

This will start Uvicorn on 127.0.0.1:8000 (with reload).
"""

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
