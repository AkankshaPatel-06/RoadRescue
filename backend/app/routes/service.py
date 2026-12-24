
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_mechanic

from app.models.user import User
from app.models.mechanic import Mechanic
from app.models.service import Service

from app.schemas.service import (
    ServiceCreate,
    ServiceUpdate,
    ServiceResponse
)


router = APIRouter(
    prefix="/services",
    tags=["Services"]
)


# Helper: get logged-in mechanic's profile
def get_mechanic(user: User, db: Session):

    mechanic = db.query(Mechanic).filter(
        Mechanic.user_id == user.id
    ).first()

    if mechanic is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Create your mechanic profile first"
        )

    return mechanic


# Helper: verify service ownership
def get_owned_service(
    service_id: int,
    mechanic_id: int,
    db: Session
):

    service = db.query(Service).filter(
        Service.id == service_id,
        Service.mechanic_id == mechanic_id
    ).first()

    if service is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service not found"
        )

    return service


# 1. Create a service
@router.post(
    "/",
    response_model=ServiceResponse,
    status_code=status.HTTP_201_CREATED
)
def create_service(
    service_data: ServiceCreate,
    current_user: User = Depends(require_mechanic),
    db: Session = Depends(get_db)
):

    mechanic = get_mechanic(current_user, db)

    new_service = Service(
        mechanic_id=mechanic.id,
        **service_data.model_dump()
    )

    db.add(new_service)
    db.commit()
    db.refresh(new_service)

    return new_service


# 2. Retrieve all own services
@router.get(
    "/",
    response_model=list[ServiceResponse]
)
def get_my_services(
    current_user: User = Depends(require_mechanic),
    db: Session = Depends(get_db)
):

    mechanic = get_mechanic(current_user, db)

    services = db.query(Service).filter(
        Service.mechanic_id == mechanic.id
    ).all()

    return services


# 3. Retrieve a specific service
@router.get(
    "/{service_id}",
    response_model=ServiceResponse
)
def get_service(
    service_id: int,
    current_user: User = Depends(require_mechanic),
    db: Session = Depends(get_db)
):

    mechanic = get_mechanic(current_user, db)

    return get_owned_service(
        service_id,
        mechanic.id,
        db
    )


# 4. Update a service
@router.put(
    "/{service_id}",
    response_model=ServiceResponse
)
def update_service(
    service_id: int,
    service_data: ServiceUpdate,
    current_user: User = Depends(require_mechanic),
    db: Session = Depends(get_db)
):

    mechanic = get_mechanic(current_user, db)

    service = get_owned_service(
        service_id,
        mechanic.id,
        db
    )

    service.service_name = service_data.service_name
    service.description = service_data.description
    service.estimated_price = service_data.estimated_price

    db.commit()
    db.refresh(service)

    return service


# 5. Delete a service
@router.delete(
    "/{service_id}",
    status_code=status.HTTP_200_OK
)
def delete_service(
    service_id: int,
    current_user: User = Depends(require_mechanic),
    db: Session = Depends(get_db)
):

    mechanic = get_mechanic(current_user, db)

    service = get_owned_service(
        service_id,
        mechanic.id,
        db
    )

    db.delete(service)
    db.commit()

    return {
        "message": "Service deleted successfully"
    }
