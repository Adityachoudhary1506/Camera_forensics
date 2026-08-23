import sys
import os

# Add root directory to sys.path so backend imports function seamlessly on Vercel
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.main import app

# Export FastAPI app instance for Vercel serverless runtime
__all__ = ["app"]
