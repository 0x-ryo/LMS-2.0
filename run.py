import os
import sys
import uvicorn

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    host = os.environ.get("HOST", "0.0.0.0")
    print("=" * 60)
    print("  LMS 2.0 - Interactive AI & Collaborative Learning")
    print(f"  Starting server on {host}:{port} ...")
    print("=" * 60)
    uvicorn.run("app.main:app", host=host, port=port, reload=False)
