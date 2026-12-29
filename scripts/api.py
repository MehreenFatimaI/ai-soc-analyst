"""Run the API behind the website. Usage: python scripts/api.py  (HOST and PORT are optional variables)"""

import os
import sys

import uvicorn
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from socanalyst.api.app import create_app
from socanalyst.config import PROJECT_ROOT

if __name__ == "__main__":
    load_dotenv(os.path.join(PROJECT_ROOT, ".env"))
    app = create_app(api_key=os.environ.get("ANALYSIS_API_KEY"))
    uvicorn.run(app, host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", "8000")))
