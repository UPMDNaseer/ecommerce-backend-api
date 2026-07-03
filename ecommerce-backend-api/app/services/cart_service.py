from sqlalchemy.orm import Session

from app.models.cart import CartItem
from app.models.product import Product
from app.schemas.cart import CartItemCreate


def get_cart_items(db: Session, user_id: int):
    return db.query(CartItem).filter(CartItem.user_id == user_id).all()


def add_item_to_cart(db: Session, user_id: int, item_in: CartItemCreate) -> CartItem:
    product = db.query(Product).filter(Product.id == item_in.product_id).first()
    if not product:
        raise ValueError("Product not found")
    if product.stock_quantity < item_in.quantity:
        raise ValueError("Insufficient stock")

    existing_item = db.query(CartItem).filter(
        CartItem.user_id == user_id,
        CartItem.product_id == item_in.product_id,
    ).first()

    if existing_item:
        existing_item.quantity += item_in.quantity
        db.commit()
        db.refresh(existing_item)
        return existing_item

    cart_item = CartItem(user_id=user_id, product_id=item_in.product_id, quantity=item_in.quantity)
    db.add(cart_item)
    db.commit()
    db.refresh(cart_item)
    return cart_item


def remove_item_from_cart(db: Session, user_id: int, item_id: int) -> bool:
    item = db.query(CartItem).filter(CartItem.id == item_id, CartItem.user_id == user_id).first()
    if not item:
        return False
    db.delete(item)
    db.commit()
    return True


def clear_cart(db: Session, user_id: int) -> None:
    db.query(CartItem).filter(CartItem.user_id == user_id).delete()
    db.commit()
