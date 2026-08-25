from sqlalchemy.orm import Session

from app.database.models import User

from app.auth.security import (
    hash_password,
    verify_password,
    create_access_token
)


def register_user(
    db: Session,
    email: str,
    full_name: str,
    password: str
):

    existing_user = db.query(
        User
    ).filter(
        User.email == email
    ).first()


    if existing_user:

        raise ValueError(
            "Email is already registered."
        )


    user = User(

        email=email,

        full_name=full_name,

        hashed_password=(
            hash_password(password)
        )
    )


    db.add(user)

    db.commit()

    db.refresh(user)


    return user


def authenticate_user(
    db: Session,
    email: str,
    password: str
):

    user = db.query(
        User
    ).filter(
        User.email == email
    ).first()


    if not user:

        return None


    if not verify_password(
        password,
        user.hashed_password
    ):

        return None


    return user


def login_user(
    db: Session,
    email: str,
    password: str
):

    user = authenticate_user(
        db,
        email,
        password
    )


    if not user:

        return None


    token = create_access_token(
        user.id
    )


    return token