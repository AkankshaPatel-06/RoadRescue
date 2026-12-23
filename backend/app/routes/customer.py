
from fastapi import APIRouter, Depends, HTTPException, status

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.dependencies import require_customer
from app.models.user import User
from app.models.customer import Customer

from app.schemas.customer import (
    CustomerCreate,
    CustomerUpdate,
    CustomerResponse
)


router = APIRouter(
    prefix="/customers",
    tags=["Customers"]
)


# 1. Create customer profile
@router.post(
    "/profile",
    response_model=CustomerResponse,
    status_code=status.HTTP_201_CREATED
)
def create_customer_profile(
    customer_data: CustomerCreate,
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db)
):
    # Check whether the profile already exists
    existing_profile = db.query(Customer).filter(
        Customer.user_id == current_user.id
    ).first()

    if existing_profile:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Customer profile already exists"
        )

    # Create customer profile
    new_customer = Customer(
        user_id=current_user.id,
        address=customer_data.address,
        latitude=customer_data.latitude,
        longitude=customer_data.longitude
    )

    try:
        db.add(new_customer)
        db.commit()
    except IntegrityError:
        db.rollback()

        existing_profile = db.query(Customer).filter(
            Customer.user_id == current_user.id
        ).first()

        if existing_profile:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Customer profile already exists"
            )

        raise

    db.refresh(new_customer)

    return new_customer


# 2. Get customer profile
@router.get(
    "/profile",
    response_model=CustomerResponse
)
def get_customer_profile(
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.user_id == current_user.id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer profile not found"
        )

    return customer


# 3. Update customer profile
@router.put(
    "/profile",
    response_model=CustomerResponse
)
def update_customer_profile(
    customer_data: CustomerUpdate,
    current_user: User = Depends(require_customer),
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.user_id == current_user.id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer profile not found"
        )

    customer.address = customer_data.address
    customer.latitude = customer_data.latitude
    customer.longitude = customer_data.longitude

    db.commit()
    db.refresh(customer)

    return customer
