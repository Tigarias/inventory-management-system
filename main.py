from database import get_db, init_db    # ← adicionar init_db
from services.inventory_service import InventoryService, InsufficientStockError
from models.product import Product
from sqlalchemy import select

def main():
    init_db()    # ← adicionar esta linha

    with get_db() as db:
        svc = InventoryService(db)

        low_stock = db.execute(
            select(Product).where(Product.quantity < 5)
        ).scalars().all()
        print(f"Produtos com estoque crítico: {len(low_stock)}")
        for p in low_stock:
            print(f"  - {p.name} (SKU: {p.sku}) — {p.quantity} un.")

        try:
            log = svc.sell(product_id=1, qty=3, reason="Pedido #2024-001")
            print(f"✓ Venda registrada. Novo estoque: {log.quantity_after}")
        except InsufficientStockError as e:
            print(f"✗ Erro: {e}")

        product = db.get(Product, 1)
        print(f"\nHistórico — {product.name}:")
        for log in product.stock_logs:
            print(f"  [{log.movement_type.value}] "
                  f"{log.quantity_before} → {log.quantity_after} "
                  f"({log.reason})")

if __name__ == "__main__":
    main()