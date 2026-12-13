
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Calculation, User
from app.schemas.calculation import (
    CalculationCreate,
    CalculationRead,
    CalculationType,
)
from app.operations.factory import CalculationFactory
from app.routes.auth import get_current_user

router = APIRouter(
    prefix="/calculations",
    tags=["Calculations"]
)

def build_calculation_response(calculation: Calculation):
    """Build a response containing the calculation and its result."""

    calculation_type = CalculationType(calculation.type)

    result = CalculationFactory.calculate(
        calculation.a,
        calculation.b,
        calculation_type
    )

    return CalculationRead(
        id=calculation.id,
        a=calculation.a,
        b=calculation.b,
        type=calculation_type,
        result=result
    )

# BROWSE: Retrieve the logged-in user's calculations
@router.get("/", response_model=list[CalculationRead])
def get_calculations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    calculations = db.query(Calculation).filter(
        Calculation.user_id == current_user.id
    ).order_by(Calculation.id).all()

    return [
        build_calculation_response(calculation)
        for calculation in calculations
    ]

# READ: Retrieve one calculation belonging to the logged-in user
@router.get("/{calculation_id}", response_model=CalculationRead)
def get_calculation(
    calculation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    calculation = db.query(Calculation).filter(
        Calculation.id == calculation_id,
        Calculation.user_id == current_user.id
    ).first()

    if calculation is None:
        raise HTTPException(
            status_code=404,
            detail="Calculation not found."
        )

    return build_calculation_response(calculation)

# ADD: Create a calculation for the logged-in user
@router.post(
    "/",
    response_model=CalculationRead,
    status_code=status.HTTP_201_CREATED
)
def create_calculation(
    calculation_data: CalculationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_calculation = Calculation(
        a=calculation_data.a,
        b=calculation_data.b,
        type=calculation_data.type.value,
        user_id=current_user.id
    )

    db.add(new_calculation)
    db.commit()
    db.refresh(new_calculation)

    return build_calculation_response(new_calculation)

# EDIT: Update a calculation belonging to the logged-in user
@router.put("/{calculation_id}", response_model=CalculationRead)
def update_calculation(
    calculation_id: int,
    calculation_data: CalculationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    calculation = db.query(Calculation).filter(
        Calculation.id == calculation_id,
        Calculation.user_id == current_user.id
    ).first()

    if calculation is None:
        raise HTTPException(
            status_code=404,
            detail="Calculation not found."
        )

    calculation.a = calculation_data.a
    calculation.b = calculation_data.b
    calculation.type = calculation_data.type.value

    db.commit()
    db.refresh(calculation)

    return build_calculation_response(calculation)

# DELETE: Remove a calculation belonging to the logged-in user
@router.delete("/{calculation_id}")
def delete_calculation(
    calculation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    calculation = db.query(Calculation).filter(
        Calculation.id == calculation_id,
        Calculation.user_id == current_user.id
    ).first()

    if calculation is None:
        raise HTTPException(
            status_code=404,
            detail="Calculation not found."
        )

    db.delete(calculation)
    db.commit()

    return {
        "message": "Calculation deleted successfully."
    }