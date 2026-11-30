from dataclasses import dataclass, asdict

PRIORITY_LEVELS = {"High": 3, "Medium": 2, "Low": 1}


@dataclass
class Parcel:
    parcel_id: str
    weight: int
    priority: int
    deadline: int
    destination: str

    def to_dict(self):
        return asdict(self)


class ParcelManager:
    """Stores parcel records keyed by ID (O(1) add / lookup / delete)."""

    def __init__(self):
        self._parcels = {}

    def add(self, parcel: Parcel):
        if not isinstance(parcel, Parcel):
            raise TypeError("Only Parcel instances can be added")
        if not isinstance(parcel.parcel_id, str) or not parcel.parcel_id.strip():
            raise ValueError("Parcel ID must be a non-empty string")
        if parcel.parcel_id != parcel.parcel_id.strip():
            raise ValueError("Parcel ID cannot start or end with whitespace")
        if parcel.parcel_id in self._parcels:
            raise ValueError(f"Parcel {parcel.parcel_id} already exists")
        if type(parcel.weight) is not int or parcel.weight <= 0:
            raise ValueError("Weight must be a positive integer")
        if type(parcel.priority) is not int or parcel.priority not in (1, 2, 3):
            raise ValueError("Priority must be 1, 2 or 3")
        if type(parcel.deadline) is not int or parcel.deadline < 0:
            raise ValueError("Deadline must be a non-negative integer")
        if not isinstance(parcel.destination, str) or not parcel.destination.strip():
            raise ValueError("Destination must be a non-empty string")
        if parcel.destination != parcel.destination.strip():
            raise ValueError("Destination cannot start or end with whitespace")
        self._parcels[parcel.parcel_id] = parcel

    def remove(self, parcel_id: str):
        self._parcels.pop(parcel_id, None)

    def get(self, parcel_id: str):
        return self._parcels.get(parcel_id)

    def all(self):
        return list(self._parcels.values())

    def __len__(self):
        return len(self._parcels)
