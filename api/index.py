import sys
import os

# Add root directory to sys.path for Vercel Serverless Function imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app

# Export FastAPI app for Vercel Serverless ASGI Builder
app = app
