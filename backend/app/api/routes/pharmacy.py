from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.database.database import get_db

from app.pharmacy.models import (
    Pharmacy,
    PharmacyInventory
)

from app.pharmacy.schemas import (
    PharmacyCreate,
    MedicineInventoryCreate
)

from app.pharmacy.service import (
    search_medicine
)


router = APIRouter(
    prefix="/pharmacy",
    tags=["Pharmacy"]
)


@router.post("/")
def create_pharmacy(
    data: PharmacyCreate,
    db: Session = Depends(get_db)
):

    pharmacy = Pharmacy(

        name=data.name,

        address=data.address,

        city=data.city,

        latitude=data.latitude,

        longitude=data.longitude,

        phone=data.phone,

        is_open=data.is_open
    )


    db.add(pharmacy)

    db.commit()

    db.refresh(pharmacy)


    return {

        "message": "Pharmacy created.",

        "pharmacy_id": pharmacy.id
    }


@router.post("/inventory")
def add_inventory(
    data: MedicineInventoryCreate,
    db: Session = Depends(get_db)
):

    pharmacy = db.query(
        Pharmacy
    ).filter(
        Pharmacy.id == data.pharmacy_id
    ).first()


    if not pharmacy:

        raise HTTPException(
            status_code=404,
            detail="Pharmacy not found."
        )


    inventory = PharmacyInventory(

        pharmacy_id=data.pharmacy_id,

        medicine_name=data.medicine_name,

        strength=data.strength,

        quantity=data.quantity,

        price=data.price,

        available=(
            data.available
            and data.quantity > 0
        )
    )


    db.add(inventory)

    db.commit()

    db.refresh(inventory)


    return {

        "message": "Medicine inventory added.",

        "inventory_id": inventory.id
    }


@router.get("/search")
def search_pharmacy(
    medicine_name: str,
    latitude: float,
    longitude: float,
    radius_km: float = 10,
    db: Session = Depends(get_db)
):

    if not medicine_name.strip():

        raise HTTPException(
            status_code=400,
            detail="Medicine name is required."
        )


    results = search_medicine(

        db=db,

        medicine_name=medicine_name,

        latitude=latitude,

        longitude=longitude,

        radius_km=radius_km
    )


    return {

        "medicine": medicine_name,

        "radius_km": radius_km,

        "results": results
    }