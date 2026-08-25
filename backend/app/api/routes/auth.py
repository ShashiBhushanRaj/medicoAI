from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.database.database import get_db

from app.auth.schemas import (
    UserRegister,
    UserLogin,
    UserResponse,
    TokenResponse
)

from app.auth.service import (
    register_user,
    login_user
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post(
    "/register",
    response_model=UserResponse
)
def register(
    data: UserRegister,
    db: Session = Depends(get_db)
):

    try:

        user = register_user(

            db=db,

            email=data.email,

            full_name=data.full_name,

            password=data.password
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


    return user


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    data: UserLogin,
    db: Session = Depends(get_db)
):

    token = login_user(

        db=db,

        email=data.email,

        password=data.password
    )


    if not token:

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )


    return {

        "access_token": token,

        "token_type": "bearer"
    }