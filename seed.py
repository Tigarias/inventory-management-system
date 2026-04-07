from database import get_db, init_db
from models.category import Category
from models.supplier import Supplier
from services.inventory_service import InventoryService

def seed():
    init_db()
    with get_db() as db:
        eletronicos = Category(name="Eletrônicos")
        acessorios  = Category(name="Acessórios")
        db.add_all([eletronicos, acessorios])
        db.flush()

        fornecedor = Supplier(name="Eyes on Technology", cnpj="12.345.678/0001-90",
                              email="eyesontechlono@gmail.com")
        db.add(fornecedor)
        db.flush()

        svc = InventoryService(db)
        notecook = svc.add_product("NTB-001", "Notebook GAMER", 6899.90,
                                   category_id=eletronicos.id,
                                   supplier_id=fornecedor.id)
        db.flush()

        svc.receive_stock(notecook.id, 20, reason="Estoque inicial")
        print("✔️ Dados de seed inseridos com sucesso.")

if __name__ == "__main__":    # ← fora da função, no nível raiz
    seed()