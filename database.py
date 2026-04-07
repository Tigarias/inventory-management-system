from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from contextlib import contextmanager
from typing import Generator
import os
from models.base import Base
from models import product, category, supplier, stock_log # importa todos os modelos para garantir que as tabelas sejam criadas

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./inventory.db") # Usa SQLite por padrão, mas pode ser configurado para outro banco de dados via variável de ambiente

engine = create_engine(
    DATABASE_URL,
    echo=False, # True para ver o SQL gerado, False para não mostrar
    pool_pre_ping=True, # Verifica se a conexão está ativa antes de usá-la
)

SessionLocal = sessionmaker(bind=engine, autocommit=False)

@contextmanager
def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def init_db():
    """Cria as tabelas no banco de dados, se ainda não existirem."""
    Base.metadata.create_all(bind=engine)
    print(" Banco de dados Inicializado")