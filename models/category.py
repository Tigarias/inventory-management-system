# Importa os tipos String e UniqueConstraint do SQLAlchemy para definir colunas de texto e restrição de unicidade
from sqlalchemy import String, UniqueConstraint

# Importa os utilitários do ORM: Mapped (tipagem), mapped_column (definição de coluna) e relationship (relacionamentos)
from sqlalchemy.orm import Mapped, mapped_column, relationship

# Importa Base (configuração do SQLAlchemy) e TimestampMixin (campos de data automáticos) do módulo local base
from .base import Base, TimestampMixin
from models.base import Base

# Define a classe Category que herda de Base e TimestampMixin (created_at/updated_at automáticos)
class Category(Base, TimestampMixin):

    # Define o nome da tabela no banco de dados
    __tablename__ = "categories"

    # Garante que não existam duas categorias com o mesmo nome
    __table_args__ = (UniqueConstraint("name"),)

    # Coluna 'id': inteiro, chave primária da tabela (identificador único da categoria)
    id: Mapped[int] = mapped_column(primary_key=True)

    # Coluna 'name': string de até 100 caracteres, não pode ser nula (nome da categoria obrigatório)
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    # Coluna 'description': string de até 500 caracteres, pode ser nula (descrição da categoria opcional)
    description: Mapped[str | None] = mapped_column(String(500))

    # Relacionamento com o modelo Product (lista de produtos pertencentes a esta categoria)
    # 'back_populates' cria o acesso inverso via product.category
    products: Mapped[list["Product"]] = relationship(
        back_populates = "category"
    )

    # Método de representação: facilita debug exibindo id e nome da categoria
    def __repr__(self) -> str:
        return f"<Category(id={self.id}, name='{self.name}')>"