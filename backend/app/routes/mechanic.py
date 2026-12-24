
from sqlalchemy.orm import selectinload

from app.dependencies import require_customer
from app.models.user import UserRole
from app.services.location import calculate_distance
from app.schemas.service import ServiceResponse

from app.schemas.mechanic import (
    NearbyMechanicSearch,
    NearbyMechanicResponse
)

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


@router.post(
    "/nearby",
    response_model=list[NearbyMechanicResponse]
)
def find_nearby_mechanics(
    search_data: NearbyMechanicSearch,
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db)
):

    # Retrieve active and available mechanics
    mechanics = (
        db.query(Mechanic)
        .join(User, Mechanic.user_id == User.id)
        .options(selectinload(Mechanic.services))
        .filter(
            Mechanic.is_available.is_(True),
            User.is_active.is_(True),
            User.role == UserRole.MECHANIC,
            Mechanic.latitude.is_not(None),
            Mechanic.longitude.is_not(None)
        )
        .all()
    )

    nearby_mechanics: list[NearbyMechanicResponse] = []

    for mechanic in mechanics:

        lat = mechanic.latitude
        lon = mechanic.longitude

        if lat is None or lon is None:
            continue

        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            continue

        # Calculate geographic distance
        distance = calculate_distance(
            search_data.latitude,
            search_data.longitude,
            lat,
            lon
        )

        # Exclude mechanics outside search radius
        if distance > search_data.radius_km:
            continue

        # Convert service records to response schemas
        services = [
            ServiceResponse.model_validate(service)
            for service in mechanic.services
        ]

        # Optional service name filter
        if search_data.service_name:

            search_term = search_data.service_name.casefold()

            matching_services = [
                service for service in services
                if search_term in service.service_name.casefold()
            ]

            if not matching_services:
                continue

            services = matching_services

        # Add matching mechanic
        nearby_mechanics.append(
            NearbyMechanicResponse(
                id=mechanic.id,
                workshop_name=mechanic.workshop_name,
                experience_years=mechanic.experience_years,
                address=mechanic.address,
                latitude=lat,
                longitude=lon,
                is_available=True,
                distance_km=distance,
                services=services
            )
        )

    # Sort by actual distance, then mechanic ID
    nearby_mechanics.sort(
        key=lambda mechanic: (
            mechanic.distance_km,
            mechanic.id
        )
    )

    # Limit returned results
    results = nearby_mechanics[:search_data.limit]

    # Round displayed distances
    for mechanic in results:
        mechanic.distance_km = round(
            mechanic.distance_km,
            2
        )

    return results
