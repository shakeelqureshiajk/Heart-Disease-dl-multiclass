import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.hdp.preprocess import band_risk


def test_banding_edges():
    assert band_risk(0.0) == "Low"
    assert band_risk(0.32) == "Low"
    assert band_risk(0.5) == "Medium"
    assert band_risk(0.7) == "High"
