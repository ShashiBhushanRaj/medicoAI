from math import radians, sin, cos, sqrt, atan2


def calculate_distance(
    latitude1: float,
    longitude1: float,
    latitude2: float,
    longitude2: float
) -> float:

    earth_radius = 6371.0

    lat1 = radians(latitude1)

    lon1 = radians(longitude1)

    lat2 = radians(latitude2)

    lon2 = radians(longitude2)


    dlat = lat2 - lat1

    dlon = lon2 - lon1


    a = (
        sin(dlat / 2) ** 2
        +
        cos(lat1)
        * cos(lat2)
        * sin(dlon / 2) ** 2
    )


    c = 2 * atan2(
        sqrt(a),
        sqrt(1 - a)
    )


    return earth_radius * c

from sqlalchemy.orm import Session

from app.pharmacy.models import (
    Pharmacy,
    PharmacyInventory
)


def search_medicine(
    db: Session,
    medicine_name: str,
    latitude: float,
    longitude: float,
    radius_km: float = 10
):

    inventory = db.query(
        PharmacyInventory
    ).filter(
        PharmacyInventory.medicine_name.ilike(
            f"%{medicine_name}%"
        ),

        PharmacyInventory.available == True,

        PharmacyInventory.quantity > 0
    ).all()


    results = []


    for item in inventory:

        pharmacy = db.query(
            Pharmacy
        ).filter(
            Pharmacy.id == item.pharmacy_id
        ).first()


        if not pharmacy:
            continue


        distance = calculate_distance(

            latitude,

            longitude,

            pharmacy.latitude,

            pharmacy.longitude
        )


        if distance > radius_km:

            continue


        results.append({

            "pharmacy_id": pharmacy.id,

            "pharmacy_name": pharmacy.name,

            "address": pharmacy.address,

            "city": pharmacy.city,

            "phone": pharmacy.phone,

            "distance_km": round(
                distance,
                2
            ),

            "medicine_name": (
                item.medicine_name
            ),

            "strength": item.strength,

            "quantity": item.quantity,

            "price": item.price,

            "available": item.available
        })


    results.sort(
        key=lambda x: x["distance_km"]
    )


    return results

