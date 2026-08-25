from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean
)

from app.database.database import Base


class Pharmacy(Base):

    __tablename__ = "pharmacies"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(
        String,
        nullable=False
    )

    address = Column(
        String,
        nullable=False
    )

    city = Column(
        String,
        nullable=False
    )

    latitude = Column(
        Float,
        nullable=False
    )

    longitude = Column(
        Float,
        nullable=False
    )

    phone = Column(
        String,
        nullable=True
    )

    is_open = Column(
        Boolean,
        default=True
    )
    
class PharmacyInventory(Base):

    __tablename__ = "pharmacy_inventory"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    pharmacy_id = Column(
        Integer,
        nullable=False
    )

    medicine_name = Column(
        String,
        nullable=False,
        index=True
    )

    strength = Column(
        String,
        nullable=True
    )

    quantity = Column(
        Integer,
        default=0
    )

    price = Column(
        Float,
        nullable=True
    )

    available = Column(
        Boolean,
        default=False
    )