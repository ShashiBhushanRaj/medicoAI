from fastapi import (
    APIRouter,
    Depends
)

from app.auth.security import (
    get_current_user
)

from app.database.models import User


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.get(
    "/me"
)
def get_my_profile(
    current_user: User = Depends(
        get_current_user
    )
):

    return {

        "id": current_user.id,

        "email": current_user.email,

        "full_name": current_user.full_name
    }