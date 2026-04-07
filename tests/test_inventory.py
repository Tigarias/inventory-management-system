"""
Testes automatizados — Inventory Management System
Roda com banco SQLite em memória (sem afetar inventory.db)
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from models.base import Base
from models.category import Category
from models.supplier import Supplier
from models.product import Product
from models.stock_log import StockLog, MovementType
from services.inventory_service import InventoryService, InsufficientStockError, DuplicateProductError


# ---------------------------------------------------------------------------
# Fixtures — configuração compartilhada entre todos os testes
# ---------------------------------------------------------------------------

@pytest.fixture(scope="function")
def db():
    """
    Cria um banco SQLite em memória limpo para cada teste.
    Garante isolamento total: um teste nunca interfere no outro.
    """
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(bind=engine)

    Session = sessionmaker(bind=engine)
    session = Session()

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def svc(db):
    """Instância do InventoryService já conectada ao banco de teste."""
    return InventoryService(db)


@pytest.fixture
def categoria(db):
    """Categoria de exemplo reutilizável nos testes."""
    cat = Category(name="Eletrônicos")
    db.add(cat)
    db.flush()
    return cat


@pytest.fixture
def fornecedor(db):
    """Fornecedor de exemplo reutilizável nos testes."""
    sup = Supplier(name="TechDistrib", cnpj="12.345.678/0001-90")
    db.add(sup)
    db.flush()
    return sup


@pytest.fixture
def produto(db, svc, categoria, fornecedor):
    """Produto com 10 unidades em estoque — ponto de partida para testes de movimentação."""
    p = svc.add_product(
        sku="NTB-001",
        name="Notebook GAMER",
        price=6899.90,
        category_id=categoria.id,
        supplier_id=fornecedor.id,
    )
    db.flush()
    svc.receive_stock(p.id, 10, reason="Estoque inicial de teste")
    db.flush()
    return p


# ---------------------------------------------------------------------------
# Testes — Produtos
# ---------------------------------------------------------------------------

class TestProdutos:

    def test_criar_produto_com_sucesso(self, svc, categoria, fornecedor, db):
        """Produto válido deve ser criado e persistido corretamente."""
        p = svc.add_product("SKU-001", "Monitor 4K", 2499.00,
                            category_id=categoria.id, supplier_id=fornecedor.id)
        db.flush()

        assert p.id is not None
        assert p.sku == "SKU-001"
        assert p.name == "Monitor 4K"
        assert float(p.price) == 2499.00
        assert p.quantity == 0  # estoque começa zerado

    def test_criar_produto_sku_duplicado_lanca_erro(self, svc, categoria, db):
        """Dois produtos com o mesmo SKU devem lançar DuplicateProductError."""
        svc.add_product("SKU-DUP", "Produto A", 100.00)
        db.flush()

        with pytest.raises(DuplicateProductError):
            svc.add_product("SKU-DUP", "Produto B", 200.00)

    def test_produto_sem_categoria_e_valido(self, svc, db):
        """Categoria e fornecedor são opcionais — produto deve ser criado mesmo sem eles."""
        p = svc.add_product("SKU-SEM-CAT", "Produto Avulso", 50.00)
        db.flush()

        assert p.id is not None
        assert p.category_id is None
        assert p.supplier_id is None


# ---------------------------------------------------------------------------
# Testes — Estoque: entradas
# ---------------------------------------------------------------------------

class TestEntradaEstoque:

    def test_receber_estoque_atualiza_quantidade(self, svc, produto, db):
        """Receber estoque deve somar à quantidade atual."""
        quantidade_antes = produto.quantity  # 10
        svc.receive_stock(produto.id, 5, reason="Reposição")
        db.flush()

        assert produto.quantity == quantidade_antes + 5

    def test_receber_estoque_cria_log(self, svc, produto, db):
        """Cada entrada deve gerar exatamente um StockLog do tipo ENTRY."""
        svc.receive_stock(produto.id, 15, reason="NF 1234")
        db.flush()

        logs = db.query(StockLog).filter_by(
            product_id=produto.id,
            movement_type=MovementType.ENTRY
        ).all()

        # Um log de entrada inicial (fixture) + este = 2
        assert len(logs) == 2
        ultimo = logs[-1]
        assert ultimo.quantity_delta == 15
        assert ultimo.reason == "NF 1234"

    def test_log_registra_snapshot_correto(self, svc, produto, db):
        """O log deve armazenar quantity_before e quantity_after corretamente."""
        antes = produto.quantity  # 10
        log = svc.receive_stock(produto.id, 8, reason="Teste snapshot")
        db.flush()

        assert log.quantity_before == antes
        assert log.quantity_after == antes + 8


# ---------------------------------------------------------------------------
# Testes — Estoque: saídas (vendas)
# ---------------------------------------------------------------------------

class TestSaidaEstoque:

    def test_venda_reduz_estoque(self, svc, produto, db):
        """Vender unidades deve reduzir a quantidade corretamente."""
        svc.sell(produto.id, 3, reason="Pedido #001")
        db.flush()

        assert produto.quantity == 7  # 10 - 3

    def test_venda_cria_log_exit(self, svc, produto, db):
        """Venda deve gerar StockLog do tipo EXIT."""
        svc.sell(produto.id, 2, reason="Pedido #002")
        db.flush()

        log = db.query(StockLog).filter_by(
            product_id=produto.id,
            movement_type=MovementType.EXIT
        ).first()

        assert log is not None
        assert log.quantity_delta == -2

    def test_venda_estoque_insuficiente_lanca_erro(self, svc, produto):
        """Tentar vender mais do que o disponível deve lançar InsufficientStockError."""
        with pytest.raises(InsufficientStockError):
            svc.sell(produto.id, 999)

    def test_venda_estoque_insuficiente_nao_altera_quantidade(self, svc, produto, db):
        """Após erro de estoque insuficiente, a quantidade não deve mudar."""
        quantidade_antes = produto.quantity

        with pytest.raises(InsufficientStockError):
            svc.sell(produto.id, 999)

        assert produto.quantity == quantidade_antes

    def test_venda_exata_do_estoque_disponivel(self, svc, produto, db):
        """Vender exatamente o que há em estoque deve levar a quantidade para zero."""
        svc.sell(produto.id, produto.quantity)
        db.flush()

        assert produto.quantity == 0

    def test_estoque_nao_fica_negativo(self, svc, produto, db):
        """O sistema deve impedir que o estoque fique negativo em qualquer cenário."""
        with pytest.raises(InsufficientStockError):
            svc.sell(produto.id, produto.quantity + 1)

        assert produto.quantity >= 0


# ---------------------------------------------------------------------------
# Testes — Produto inexistente
# ---------------------------------------------------------------------------

class TestProdutoInexistente:

    def test_vender_produto_inexistente_lanca_erro(self, svc):
        """Operações em produto com ID inexistente devem lançar ValueError."""
        with pytest.raises(ValueError, match="não encontrado"):
            svc.sell(99999, 1)

    def test_receber_estoque_produto_inexistente_lanca_erro(self, svc):
        """Receber estoque em produto inexistente deve lançar ValueError."""
        with pytest.raises(ValueError, match="não encontrado"):
            svc.receive_stock(99999, 5)


# ---------------------------------------------------------------------------
# Testes — Histórico e rastreabilidade
# ---------------------------------------------------------------------------

class TestHistorico:

    def test_multiplas_movimentacoes_geram_logs_corretos(self, svc, produto, db):
        """Sequência de operações deve gerar logs na ordem correta."""
        svc.receive_stock(produto.id, 10, reason="Entrada extra")
        svc.sell(produto.id, 4, reason="Venda A")
        svc.sell(produto.id, 2, reason="Venda B")
        db.flush()

        logs = db.query(StockLog).filter_by(product_id=produto.id).all()

        # 1 do fixture + 3 desta sequência = 4
        assert len(logs) == 4

    def test_quantidade_final_consistente_com_logs(self, svc, produto, db):
        """A quantidade final do produto deve ser igual ao último quantity_after do log."""
        svc.receive_stock(produto.id, 5)
        svc.sell(produto.id, 3)
        db.flush()

        ultimo_log = (
            db.query(StockLog)
            .filter_by(product_id=produto.id)
            .order_by(StockLog.id.desc())
            .first()
        )

        assert produto.quantity == ultimo_log.quantity_after

    def test_log_sem_reason_usa_texto_padrao(self, svc, produto, db):
        """Omitir o reason deve preencher com texto padrão, não None."""
        log = svc.sell(produto.id, 1)
        db.flush()

        assert log.reason is not None
        assert len(log.reason) > 0