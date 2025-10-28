from sqlalchemy.orm import Session
from . import models


def match_orders(db: Session, new_order: models.Order) -> None:
    """
    Match new_order against resting book:
    - No self-trade (different users only)
    - BUY crosses when price >= best ask
    - SELL crosses when price <= best bid
    - Price-time priority
    - Trade price = resting (maker) order price
    - Update remaining_qty, status; update instrument.last_price
    """

    if new_order.side == "BUY":
        # Best asks first (lowest price, oldest)
        candidates = (
            db.query(models.Order)
            .filter(
                models.Order.instrument_id == new_order.instrument_id,
                models.Order.side == "SELL",
                models.Order.status.in_(["OPEN", "PARTIAL"]),
                models.Order.user_id != new_order.user_id,  # 🚫 self-trade
                models.Order.price <= new_order.price,       # price overlap
                models.Order.remaining_qty > 0,
            )
            .order_by(models.Order.price.asc(), models.Order.timestamp.asc())
            .all()
        )
    else:
        # Best bids first (highest price, oldest)
        candidates = (
            db.query(models.Order)
            .filter(
                models.Order.instrument_id == new_order.instrument_id,
                models.Order.side == "BUY",
                models.Order.status.in_(["OPEN", "PARTIAL"]),
                models.Order.user_id != new_order.user_id,  # 🚫 self-trade
                models.Order.price >= new_order.price,       # price overlap
                models.Order.remaining_qty > 0,
            )
            .order_by(models.Order.price.desc(), models.Order.timestamp.asc())
            .all()
        )

    for resting in candidates:
        if new_order.remaining_qty <= 0:
            break

        trade_qty = min(new_order.remaining_qty, resting.remaining_qty)
        trade_price = resting.price  # maker price

        if new_order.side == "BUY":
            buy_order, sell_order = new_order, resting
        else:
            buy_order, sell_order = resting, new_order

        # Create trade
        trade = models.Trade(
            buy_order_id=buy_order.id,
            sell_order_id=sell_order.id,
            instrument_id=buy_order.instrument_id,
            price=trade_price,
            quantity=trade_qty,
        )
        db.add(trade)

        # Update quantities / statuses
        buy_order.remaining_qty -= trade_qty
        sell_order.remaining_qty -= trade_qty

        buy_order.status = (
            "FILLED" if buy_order.remaining_qty == 0 else "PARTIAL"
        )
        sell_order.status = (
            "FILLED" if sell_order.remaining_qty == 0 else "PARTIAL"
        )

        # Update last traded price on the instrument
        buy_order.instrument.last_price = trade_price

        db.commit()
        # refresh loop objects after commit
        db.refresh(new_order)
        db.refresh(resting)
