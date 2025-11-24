from dataclasses import dataclass
from typing import List, Dict, Optional
import json

@dataclass
class Facility:
    id: int
    osm_id: str
    name: str
    amenity: str
    building: str
    geometry: dict
    center_lon: float
    center_lat: float
    tags: dict
    
    @classmethod
    def from_db_row(cls, row):
        """从数据库行创建Facility对象"""
        return cls(
            id=row[0],
            osm_id=row[1],
            name=row[2],
            amenity=row[3],
            building=row[4],
            geometry=json.loads(row[5]) if row[5] else None,
            center_lon=row[9] if len(row) > 9 else None,
            center_lat=row[10] if len(row) > 10 else None,
            tags= {}
        )