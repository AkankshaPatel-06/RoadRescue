
from fastapi import APIRouter, Depends, HTTPException, Path, status

from sqlalchemy import func
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.dependencies import require_customer

from app.models.user import User
from app.models.customer import Customer
from app.models.vehicle import Vehicle
from app.models.assistance_request import AssistanceRequest

from app.schemas.vehicle import (
    VehicleCreate,
    VehicleUpdate,
    VehicleResponse
)


router = APIRouter(
    prefix="/vehicles",
    tags=["Vehicles"]
)


# Helper function: find customer profile
def get_customer(
    user: User,
    db: Session
):
    customer = db.query(Customer).filter(
        Customer.user_id == user.id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Create your customer profile first"
        )

    return customer


# Helper function: find customer's own vehicle
def get_owned_vehicle(
    vehicle_id: int,
    customer_id: int,
    db: Session
):
    vehicle = db.query(Vehicle).filter(
        Vehicle.id == vehicle_id,
        Vehicle.customer_id == customer_id
    ).first()

    if vehicle is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vehicle not found"
        )

    return vehicle


# 1. Register a new vehicle
@router.post(
    "/",
    response_model=VehicleResponse,
    status_code=status.HTTP_201_CREATED
)
def create_vehicle(
    vehicle_data: VehicleCreate,
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db)
):

    customer = get_customer(current_user, db)

    existing_vehicle = db.query(Vehicle).filter(
        func.upper(Vehicle.registration_number)
        == vehicle_data.registration_number
    ).first()

    if existing_vehicle:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Registration number already exists"
        )

    new_vehicle = Vehicle(
        customer_id=customer.id,
        **vehicle_data.model_dump()
    )

    try:
        db.add(new_vehicle)
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        if (
            getattr(exc.orig, "sqlstate", None) == "23505"
            or db.query(Vehicle).filter(
                func.upper(Vehicle.registration_number)
                == vehicle_data.registration_number
            ).first()
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Registration number already exists"
            )

        raise

    db.refresh(new_vehicle)

    return new_vehicle


# 2. Retrieve all vehicles belonging to customer
@router.get(
    "/",
    response_model=list[VehicleResponse]
)
def get_my_vehicles(
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db)
):

    customer = get_customer(current_user, db)

    vehicles = db.query(Vehicle).filter(
        Vehicle.customer_id == customer.id
    ).all()

    return vehicles


# 3. Retrieve a specific vehicle
@router.get(
    "/{vehicle_id}",
    response_model=VehicleResponse
)
def get_vehicle(
    vehicle_id: int = Path(ge=1, le=2147483647),
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db)
):

    customer = get_customer(current_user, db)

    return get_owned_vehicle(
        vehicle_id,
        customer.id,
        db
    )


# 4. Update a vehicle
@router.put(
    "/{vehicle_id}",
    response_model=VehicleResponse
)
def update_vehicle(
    vehicle_data: VehicleUpdate,
    vehicle_id: int = Path(ge=1, le=2147483647),
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db)
):

    customer = get_customer(current_user, db)

    vehicle = get_owned_vehicle(
        vehicle_id,
        customer.id,
        db
    )

    existing_vehicle = db.query(Vehicle).filter(
        func.upper(Vehicle.registration_number)
        == vehicle_data.registration_number,
        Vehicle.id != vehicle_id
    ).first()

    if existing_vehicle:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Registration number already exists"
        )

    vehicle.vehicle_type = vehicle_data.vehicle_type
    vehicle.brand = vehicle_data.brand
    vehicle.model = vehicle_data.model
    vehicle.registration_number = vehicle_data.registration_number
    vehicle.fuel_type = vehicle_data.fuel_type

    try:
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        if (
            getattr(exc.orig, "sqlstate", None) == "23505"
            or db.query(Vehicle).filter(
                func.upper(Vehicle.registration_number)
                == vehicle_data.registration_number,
                Vehicle.id != vehicle_id
            ).first()
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Registration number already exists"
            )

        raise

    db.refresh(vehicle)

    return vehicle


# 5. Delete a vehicle
@router.delete(
    "/{vehicle_id}",
    status_code=status.HTTP_200_OK
)
def delete_vehicle(
    vehicle_id: int = Path(ge=1, le=2147483647),
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db)
):

    customer = get_customer(current_user, db)

    vehicle = get_owned_vehicle(
        vehicle_id,
        customer.id,
        db
    )

    existing_request = db.query(AssistanceRequest).filter(
        AssistanceRequest.vehicle_id == vehicle.id
    ).first()

    if existing_request:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete vehicle with assistance history"
        )

    try:
        db.delete(vehicle)
        db.commit()

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Vehicle is linked to existing records"
        )

    return {
        "message": "Vehicle deleted successfully"
    }
