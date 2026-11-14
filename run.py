import os
import sys
import uvicorn

if __name__ == "__main__":
    print("=" * 60)
    print("  LMS 2.0 - Interactive AI & Collaborative Learning")
    print("  Free, Open-Source, Modern Education Platform")
    print("=" * 60)
    print("\nStarting local server on http://127.0.0.1:8000 ...")
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
