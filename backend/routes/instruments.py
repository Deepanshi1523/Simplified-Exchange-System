from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas, database, auth

router = APIRouter(prefix="/instruments", tags=["Instruments"])


@router.post("/create", response_model=schemas.InstrumentResponse)
def create_instrument(
    payload: schemas.InstrumentCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    existing = db.query(models.Instrument).filter(models.Instrument.symbol == payload.symbol).first()
    if existing:
        raise HTTPException(status_code=400, detail="Symbol already exists")
    inst = models.Instrument(symbol=payload.symbol, last_price=0.0)
    db.add(inst)
    db.commit()
    db.refresh(inst)
    return inst


@router.get("/", response_model=list[schemas.InstrumentResponse])
def list_instruments(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return db.query(models.Instrument).all()
