# Importa os tipos String e UniqueConstraint do SQLAlchemy para definir colunas de texto e restrição de unicidade
from sqlalchemy import String, UniqueConstraint

# Importa os utilitários do ORM: Mapped (tipagem), mapped_column (definição de coluna) e relationship (relacionamentos)
from sqlalchemy.orm import Mapped, mapped_column, relationship

# Importa Base (configuração do SQLAlchemy) e TimestampMixin (campos de data automáticos) do módulo local base
from .base import Base, TimestampMixin
from models.base import Base

# Define a classe Supplier que herda de Base e TimestampMixin (created_at/updated_at automáticos)
class Supplier(Base, TimestampMixin):

    # Define o nome da tabela no banco de dados
    __tablename__ = "suppliers"

    # Garante que não existam dois fornecedores com o mesmo CNPJ
    __table_args__ = (UniqueConstraint("cnpj"),)

    # Coluna 'id': inteiro, chave primária da tabela (identificador único do fornecedor)
    id: Mapped[int] = mapped_column(primary_key=True)

    # Coluna 'name': string de até 200 caracteres, não pode ser nula (nome do fornecedor obrigatório)
    name: Mapped[str] = mapped_column(String(200), nullable=False)

    # Coluna 'cnpj': string de até 18 caracteres (ex: "12.345.678/0001-99"), obrigatório e único via UniqueConstraint
    cnpj: Mapped[str] = mapped_column(String(18))

    # Coluna 'email': string de até 200 caracteres, pode ser nula (e-mail de contato opcional)
    email: Mapped[str | None] = mapped_column(String(200))

    # Coluna 'phone': string de até 20 caracteres, pode ser nula (telefone de contato opcional)
    phone: Mapped[str | None] = mapped_column(String(20))

    # Relacionamento com o modelo Product (lista de produtos deste fornecedor)
    # 'back_populates' cria o acesso inverso via product.supplier
    products: Mapped[list["Product"]] = relationship(
        back_populates = "supplier"
    )

    # Método de representação: facilita debug exibindo id, cnpj e nome do fornecedor
    def __repr__(self) -> str:
        return f"<Supplier(id={self.id}, cnpj='{self.cnpj}', name='{self.name}')>"