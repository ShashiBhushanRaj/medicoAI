from datetime import datetime, date, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    Date,
    ForeignKey,
    Text,
)

from sqlalchemy.orm import relationship

from app.database.database import Base


# ============================================================
# USER
# ============================================================

class User(Base):

    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    email = Column(
        String(255),
        unique=True,
        index=True,
        nullable=False
    )

    full_name = Column(
        String(255),
        nullable=False
    )

    hashed_password = Column(
        String(255),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # User → Prescriptions
    prescriptions = relationship(
        "Prescription",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    # User → Medications
    medications = relationship(
        "Medication",
        back_populates="user",
        cascade="all, delete-orphan"
    )


# ============================================================
# PRESCRIPTION
# ============================================================

class Prescription(Base):

    __tablename__ = "prescriptions"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    original_filename = Column(
        String(255),
        nullable=False
    )

    stored_filename = Column(
        String(255),
        nullable=False
    )

    extracted_text = Column(
        Text,
        nullable=True
    )

    uploaded_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Prescription → User
    user = relationship(
        "User",
        back_populates="prescriptions"
    )

    # Prescription → Medications
    medications = relationship(
        "Medication",
        back_populates="prescription",
        cascade="all, delete-orphan"
    )


# ============================================================
# MEDICATION
# ============================================================

class Medication(Base):

    __tablename__ = "medications"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    prescription_id = Column(
        Integer,
        ForeignKey("prescriptions.id"),
        nullable=False,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True,
        index=True
    )

    name = Column(
        String(255),
        nullable=True
    )

    strength = Column(
        String(100),
        nullable=True
    )

    dose = Column(
        String(100),
        nullable=True
    )

    frequency = Column(
        String(100),
        nullable=True
    )

    duration = Column(
        String(100),
        nullable=True
    )

    route = Column(
        String(100),
        nullable=True
    )

    instructions = Column(
        Text,
        nullable=True
    )

    start_date = Column(
        Date,
        nullable=True
    )

    end_date = Column(
        Date,
        nullable=True
    )

    total_doses = Column(
        Integer,
        nullable=True
    )

    doses_per_day = Column(
        Integer,
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Medication → Prescription
    prescription = relationship(
        "Prescription",
        back_populates="medications"
    )

    # Medication → User
    user = relationship(
        "User",
        back_populates="medications"
    )

    # Medication → Dose Logs
    dose_logs = relationship(
        "DoseLog",
        back_populates="medication",
        cascade="all, delete-orphan"
    )


# ============================================================
# DOSE LOG
# ============================================================

class DoseLog(Base):

    __tablename__ = "dose_logs"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    medication_id = Column(
        Integer,
        ForeignKey("medications.id"),
        nullable=False,
        index=True
    )

    scheduled_time = Column(
        DateTime(timezone=True),
        nullable=False
    )

    actual_time = Column(
        DateTime(timezone=True),
        nullable=True
    )

    status = Column(
        String(50),
        nullable=False,
        default="pending"
    )

    # DoseLog → Medication
    medication = relationship(
        "Medication",
        back_populates="dose_logs"
    )