from sqlalchemy.orm import Session

from app.models.cart import CartItem
from app.models.order import Order, OrderItem, OrderStatus
from app.schemas.order import OrderCreate, OrderStatusUpdate


def checkout_cart(db: Session, user_id: int, order_in: OrderCreate) -> Order:
    cart_items = db.query(CartItem).filter(CartItem.user_id == user_id).all()
    if not cart_items:
        raise ValueError("Cart is empty")

    total_amount = 0.0
    for item in cart_items:
        product = item.product
        if product.stock_quantity < item.quantity:
            raise ValueError(f"Insufficient stock for '{product.name}'")
        total_amount += product.price * item.quantity

    order = Order(
        user_id=user_id,
        total_amount=total_amount,
        shipping_address=order_in.shipping_address,
        status=OrderStatus.pending,
    )
    db.add(order)
    db.flush()  # get order.id before commit

    order_items = []
    for item in cart_items:
        product = item.product
        product.stock_quantity -= item.quantity
        order_items.append(
            OrderItem(
                order_id=order.id,
                product_id=product.id,
                quantity=item.quantity,
                price_at_purchase=product.price,
            )
        )

    db.add_all(order_items)
    db.query(CartItem).filter(CartItem.user_id == user_id).delete()
    db.commit()
    db.refresh(order)
    return order


def list_orders_for_user(db: Session, user_id: int):
    return db.query(Order).filter(Order.user_id == user_id).all()


def get_order_for_user(db: Session, user_id: int, order_id: int):
    return db.query(Order).filter(Order.id == order_id, Order.user_id == user_id).first()


def update_order_status(db: Session, order: Order, status_in: OrderStatusUpdate) -> Order:
    order.status = status_in.status
    db.commit()
    db.refresh(order)
    return order
