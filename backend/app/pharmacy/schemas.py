from typing import Optional

from pydantic import BaseModel


class PharmacyCreate(BaseModel):

    name: str

    address: str

    city: str

    latitude: float

    longitude: float

    phone: Optional[str] = None

    is_open: bool = True


class MedicineInventoryCreate(BaseModel):

    pharmacy_id: int

    medicine_name: str

    strength: Optional[str] = None

    quantity: int = 0

    price: Optional[float] = None

    available: bool = True


class PharmacyResult(BaseModel):

    pharmacy_id: int

    pharmacy_name: str

    address: str

    city: str

    phone: Optional[str]

    distance_km: float

    medicine_name: str

    strength: Optional[str]

    quantity: int

    price: Optional[float]

    available: bool