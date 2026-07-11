import sys
sys.path.insert(0, 'D:/SUTRA/backend')
from app.core.database import init_db
from app.api.spatial import get_spatial_hotspots

init_db()
try:
    print("Calling get_spatial_hotspots...")
    res = get_spatial_hotspots()
    print("Result keys:", res.keys() if res else "None")
except Exception as e:
    import traceback
    traceback.print_exc()
