# Importa os tipos de coluna do SQLAlchemy: texto, numérico, inteiro, chave estrangeira e restrição de verificação
from sqlalchemy import String, Numeric, Integer, ForeignKey, CheckConstraint, UniqueConstraint

# Importa os utilitários do ORM: Mapped (tipagem), mapped_column (definição de coluna) e relationship (relacionamentos)
from sqlalchemy.orm import Mapped, mapped_column, relationship

# Importa o tipo Decimal do Python para trabalhar com valores monetários com precisão
from decimal import Decimal
from models.base import Base, TimestampMixin

# Define a classe Product que herda de Base (configuração do SQLAlchemy) e TimestampMixin (campos de data automáticos)
class Product(Base, TimestampMixin):

    # Define o nome da tabela no banco de dados
    __tablename__ = "products"

    # Define argumentos extras da tabela (constraints/restrições)
    __table_args__ = (

        # Garante que não existam dois produtos com o mesmo SKU
        UniqueConstraint("sku"),

        # Comentário informando que as constraints abaixo protegem a integridade dos dados no banco
        #Proteção no banco de dados

        # Impede que a quantidade seja negativa (>= 0)
        CheckConstraint("quantity >= 0", name="ck_stock_non_negative"),

        # Impede que o preço seja zero ou negativo (> 0)
        CheckConstraint("price > 0 ", name="ck_price_positive"),
    )

    # Coluna 'id': inteiro, chave primária da tabela (identificador único do produto)
    id: Mapped[int] = mapped_column(primary_key=True)

    # Coluna 'sku': string de até 50 caracteres (código único do produto, ex: "PROD-001")
    sku: Mapped[str] = mapped_column(String(50))

    # Coluna 'name': string de até 200 caracteres, não pode ser nula (nome do produto obrigatório)
    name: Mapped[str] = mapped_column(String(200), nullable=False)

    # Coluna 'price': decimal com até 10 dígitos no total e 2 casas decimais (ex: 99999999.99)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    # Coluna 'quantity': inteiro com valor padrão 0 (estoque inicial zerado ao criar produto)
    quantity: Mapped[int] = mapped_column(Integer, default=0)

    # Coluna 'category_id': chave estrangeira referenciando 'id' da tabela 'categories', pode ser nula
    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"))

    # Coluna 'supplier_id': chave estrangeira referenciando 'id' da tabela 'suppliers', pode ser nula
    supplier_id: Mapped[int | None] = mapped_column(ForeignKey("suppliers.id"))

    # Relacionamento com o modelo Category; 'back_populates' cria o acesso inverso via category.products
    category: Mapped["Category"] = relationship(back_populates="products")

    # Relacionamento com o modelo Supplier; 'back_populates' cria o acesso inverso via supplier.products
    supplier: Mapped["Supplier"] = relationship(back_populates="products")

    # Relacionamento com o modelo StockLog (lista de logs); 'back_populates' cria o acesso inverso via stock_log.product
    stock_logs: Mapped[list["StockLog"]] = relationship(back_populates="product")

def __repr__(self) -> str:
    return f"<Product(id={self.id}, sku='{self.sku}', name='{self.name}')>"