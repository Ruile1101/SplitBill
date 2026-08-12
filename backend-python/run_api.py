"""Start the SmartSplit OCR API without relying on uvicorn's import string.

Run it from anywhere:

    python run_api.py
"""

import os
import sys

sys.path.insert(
    0,
    os.path.dirname(os.path.abspath(__file__))
)

import uvicorn

from api import app


if __name__ == "__main__":

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000
    )
