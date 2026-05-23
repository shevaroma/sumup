from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import SalonModel
from schemas import SalonSchema, SalonUpdate

router = APIRouter(prefix="/salons", tags=["salons"])


@router.get("", response_model=List[SalonSchema])
def read_salons(db: Session = Depends(get_db)):
    return db.query(SalonModel).all()


@router.get("/{salon_id}", response_model=SalonSchema)
def read_salon(salon_id: int, db: Session = Depends(get_db)):
    salon = db.query(SalonModel).filter(SalonModel.id == salon_id).first()
    if not salon:
        raise HTTPException(status_code=404, detail="Salon not found")
    return salon


@router.put("/{salon_id}", response_model=SalonSchema)
def update_salon(
    salon_id: int,
    updated_fields: SalonUpdate,
    db: Session = Depends(get_db),
):
    db_salon = db.query(SalonModel).filter(SalonModel.id == salon_id).first()
    if not db_salon:
        raise HTTPException(status_code=404, detail="Salon not found")

    update_data = updated_fields.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_salon, key, value)

    db.commit()
    db.refresh(db_salon)
    return db_salon
