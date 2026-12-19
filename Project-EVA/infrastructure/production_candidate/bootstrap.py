"""Import complete EVA schema without starting a service."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"apps/eva-server/integration"))
import server
from schema import metadata
