"""
conftest.py — configuração global do pytest
Garante que o Python encontre os módulos do projeto ao rodar os testes.
"""
import sys
import os

# Adiciona a raiz do projeto ao path para que os imports funcionem
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))