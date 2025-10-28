from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas, database, auth
from ..matching_engine import match_orders

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("/", response_model=schemas.OrderResponse)
def place_order(
    order: schemas.OrderCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    inst = db.query(models.Instrument).filter(models.Instrument.id == order.instrument_id).first()
    if not inst:
        raise HTTPException(status_code=404, detail="Instrument not found")

    new_order = models.Order(
        user_id=current_user.id,
        instrument_id=order.instrument_id,
        side=order.side.value if hasattr(order.side, "value") else str(order.side),
        price=float(order.price),
        quantity=int(order.quantity),
        remaining_qty=int(order.quantity),
        status="OPEN",
    )
    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    match_orders(db, new_order)  # will never self-match

    db.refresh(new_order)
    return new_order


@router.get("/", response_model=list[schemas.OrderResponse])
def my_orders(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return (
        db.query(models.Order)
        .filter(models.Order.user_id == current_user.id)
        .order_by(models.Order.timestamp.desc())
        .all()
    )


@router.delete("/{order_id}")
def cancel_order(
    order_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    o = (
        db.query(models.Order)
        .filter(models.Order.id == order_id, models.Order.user_id == current_user.id)
        .first()
    )
    if not o or o.status not in ("OPEN", "PARTIAL") or o.remaining_qty <= 0:
        raise HTTPException(status_code=404, detail="Order not cancellable")

    o.status = "CANCELLED"
    o.remaining_qty = 0
    db.commit()
    return {"message": "Order cancelled"}
