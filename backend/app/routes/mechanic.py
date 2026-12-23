
from fastapi import APIRouter, Depends, HTTPException, status

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.dependencies import require_mechanic

from app.models.user import User
from app.models.mechanic import Mechanic

from app.schemas.mechanic import (
    MechanicCreate,
    MechanicUpdate,
    MechanicAvailability,
    MechanicResponse
)


router = APIRouter(
    prefix="/mechanics",
    tags=["Mechanics"]
)


# 1. Create mechanic profile
@router.post(
    "/profile",
    response_model=MechanicResponse,
    status_code=status.HTTP_201_CREATED
)
def create_mechanic_profile(
    mechanic_data: MechanicCreate,
    current_user: User = Depends(require_mechanic),
    db: Session = Depends(get_db)
):

    existing_profile = db.query(Mechanic).filter(
        Mechanic.user_id == current_user.id
    ).first()

    if existing_profile:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Mechanic profile already exists"
        )

    new_mechanic = Mechanic(
        user_id=current_user.id,
        workshop_name=mechanic_data.workshop_name,
        experience_years=mechanic_data.experience_years,
        address=mechanic_data.address,
        latitude=mechanic_data.latitude,
        longitude=mechanic_data.longitude,
        is_available=False
    )

    try:
        db.add(new_mechanic)
        db.commit()

    except IntegrityError:
        db.rollback()

        existing_profile = db.query(Mechanic).filter(
            Mechanic.user_id == current_user.id
        ).first()

        if existing_profile:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Mechanic profile already exists"
            )

        raise

    db.refresh(new_mechanic)

    return new_mechanic


# 2. Retrieve own mechanic profile
@router.get(
    "/profile",
    response_model=MechanicResponse
)
def get_mechanic_profile(
    current_user: User = Depends(require_mechanic),
    db: Session = Depends(get_db)
):

    mechanic = db.query(Mechanic).filter(
        Mechanic.user_id == current_user.id
    ).first()

    if mechanic is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mechanic profile not found"
        )

    return mechanic


# 3. Update mechanic profile
@router.put(
    "/profile",
    response_model=MechanicResponse
)
def update_mechanic_profile(
    mechanic_data: MechanicUpdate,
    current_user: User = Depends(require_mechanic),
    db: Session = Depends(get_db)
):

    mechanic = db.query(Mechanic).filter(
        Mechanic.user_id == current_user.id
    ).first()

    if mechanic is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mechanic profile not found"
        )

    mechanic.workshop_name = mechanic_data.workshop_name
    mechanic.experience_years = mechanic_data.experience_years
    mechanic.address = mechanic_data.address
    mechanic.latitude = mechanic_data.latitude
    mechanic.longitude = mechanic_data.longitude

    db.commit()
    db.refresh(mechanic)

    return mechanic


# 4. Change mechanic availability
@router.patch(
    "/availability",
    response_model=MechanicResponse
)
def update_mechanic_availability(
    availability: MechanicAvailability,
    current_user: User = Depends(require_mechanic),
    db: Session = Depends(get_db)
):

    mechanic = db.query(Mechanic).filter(
        Mechanic.user_id == current_user.id
    ).first()

    if mechanic is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mechanic profile not found"
        )

    mechanic.is_available = availability.is_available

    db.commit()
    db.refresh(mechanic)

    return mechanic
