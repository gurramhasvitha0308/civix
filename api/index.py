import sys
from pathlib import Path

# Add backend and project root directory to Python path for Vercel Serverless
root_dir = Path(__file__).parent.parent
backend_dir = root_dir / "backend"

sys.path.insert(0, str(backend_dir))
sys.path.insert(0, str(root_dir))

from app.main import app
