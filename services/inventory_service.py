from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from models.product import Product
from models.stock_log import StockLog, MovementType
from database import get_db

class InsufficientStockError(Exception):
    pass

class DuplicateProductError(Exception):
    pass

class InventoryService:
    pass

class InventoryService:
    def __init__(self, db: Session):
        self.db = db

    def add_product(self, sku, name, price, category_id=None, supplier_id=None) -> Product:
        """Cria produto garantido SKU único"""
        try:
            product = Product(sku=sku, name=name, price=price, category_id=category_id, supplier_id=supplier_id)
            self.db.add(product)
            self.db.flush() #dispara o UniqueConstraint antes do commit
            return product
        except IntegrityError:
            self.db.rollback()
            raise DuplicateProductError(f"SKU '{sku}' já existe.")
        
    def adjust_stock(self, product_id: int, delta: int, movement_type: MovementType, reason: str = None):
        """Ajustar estoque e registrar log, delta negativo = saída."""
        product = self.db.get(Product, product_id)
        if not product:
            raise ValueError(f"Produto {product_id} não encontrado.")
        
        quantity_before = product.quantity
        new_qty = quantity_before + delta

        # Validação na camada Python (antes do banco)

        if new_qty < 0:
            raise InsufficientStockError(
                f"Estoque Insuficiente. Atual: {quantity_before},"
                f"solicitado: {abs(delta)}"
            )
        
        product.quantity = new_qty
        log = StockLog(
            product_id=product_id,
            movement_type=movement_type,
            quantity_delta=delta,
            quantity_before=quantity_before,
            quantity_after=new_qty,
            reason=reason
        )
        self.db.add(log)
        return log
    
    def sell(self, product_id: int, qty: int, reason: str = None):
        return self.adjust_stock(
            product_id, -qty, MovementType.EXIT,
            reason=reason or f"Venda de {qty} unidades"
        )
    
    def receive_stock(self, product_id: int, qty: int, reason: str = None):
        return self.adjust_stock(
            product_id, qty, MovementType.ENTRY,
            reason=reason or f"Recebimento de {qty} unidades"
        )