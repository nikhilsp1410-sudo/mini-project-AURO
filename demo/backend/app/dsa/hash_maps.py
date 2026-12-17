"""
Hash Maps module for AURO In-Memory Indexing.

Provides O(1) average-time lookups for assignments, faculty, rooms, batches,
and inverted indices for conflict and resource queries.
"""

from typing import Dict, List, Any, Optional


class HashMaps:
    """
    In-memory indexing structure for AURO timetable management.
    """

    def __init__(self):
        self._maps: Dict[str, Dict[str, Any]] = {}
        # Inverted index tables: table_name -> key -> list of assignment_ids
        self._indexes: Dict[str, Dict[str, List[str]]] = {}

    def put(self, map_name: str, key: str, value: Any):
        if map_name not in self._maps:
            self._maps[map_name] = {}
        self._maps[map_name][key] = value

    def get(self, map_name: str, key: str) -> Optional[Any]:
        return self._maps.get(map_name, {}).get(key)

    def remove(self, map_name: str, key: str):
        if map_name in self._maps:
            self._maps[map_name].pop(key, None)

    def get_map(self, map_name: str) -> Dict[str, Any]:
        return self._maps.get(map_name, {})

    def index_add(self, index_name: str, key: str, item_id: str):
        if index_name not in self._indexes:
            self._indexes[index_name] = {}
        if key not in self._indexes[index_name]:
            self._indexes[index_name][key] = []
        if item_id not in self._indexes[index_name][key]:
            self._indexes[index_name][key].append(item_id)

    def index_get(self, index_name: str, key: str) -> List[str]:
        return self._indexes.get(index_name, {}).get(key, [])

    def build_indexes(
        self,
        assignments: Optional[List[Dict[str, Any]]] = None,
        rooms: Optional[List[Dict[str, Any]]] = None,
        faculty: Optional[List[Dict[str, Any]]] = None,
        batches: Optional[List[Dict[str, Any]]] = None
    ):
        """Build primary and inverted indexes from entities."""
        if rooms:
            for r in rooms:
                rid = str(r.get("room_id") or r.get("id") or r.get("code") or "")
                if rid:
                    self.put("rooms", rid, r)

        if faculty:
            for f in faculty:
                fid = str(f.get("faculty_id") or f.get("id") or f.get("name") or "")
                if fid:
                    self.put("faculty", fid, f)

        if batches:
            for b in batches:
                bid = str(b.get("batch_id") or b.get("id") or b.get("divisionKey") or "")
                if bid:
                    self.put("batches", bid, b)

        if assignments:
            for a in assignments:
                aid = str(a.get("assignment_id") or a.get("id") or "")
                if not aid:
                    continue
                self.put("assignments", aid, a)

                # Inverted index by room
                room = str(a.get("room_id") or a.get("room") or "")
                if room:
                    self.index_add("assignments_by_room", room, aid)

                # Inverted index by faculty (split co-teachers if any)
                fac = str(a.get("faculty_id") or a.get("faculty") or "")
                if fac:
                    for f in fac.split("/"):
                        self.index_add("assignments_by_faculty", f.strip(), aid)

                # Inverted index by batch
                batch = str(a.get("batch_id") or a.get("batch") or a.get("divisionKey") or "")
                if batch:
                    self.index_add("assignments_by_batch", batch, aid)

                # Inverted index by day
                day = str(a.get("day") or a.get("day_of_week") or "")
                if day:
                    self.index_add("assignments_by_day", day, aid)
