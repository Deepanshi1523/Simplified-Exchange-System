from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from .. import models, schemas, database, auth

router = APIRouter(prefix="/trades", tags=["Trades"])


@router.get("/", response_model=list[schemas.TradeResponse])
def my_trades(
    instrument_id: int | None = Query(None, description="Optional instrument filter"),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    # trades where any leg belongs to current user
    my_order_ids = (
        db.query(models.Order.id)
        .filter(models.Order.user_id == current_user.id)
        .subquery()
    )

    query = (
        db.query(models.Trade)
        .filter(
            (models.Trade.buy_order_id.in_(my_order_ids))
            | (models.Trade.sell_order_id.in_(my_order_ids))
        )
    )

    if instrument_id:
        query = query.filter(models.Trade.instrument_id == instrument_id)  # ✅ filter trades by selected instrument

    trades = query.order_by(models.Trade.timestamp.desc()).all()
    return trades
