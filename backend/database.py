"""
database.py - Funções de banco de dados SQLite
"""
import os
import sqlite3
from datetime import datetime

# O caminho pode ser trocado pela variável de ambiente FINANCEIRO_DB,
# o que permite aos testes usarem um banco temporário isolado.
DATABASE = os.environ.get('FINANCEIRO_DB', 'financeiro.db')

def get_connection():
    """Retorna uma conexão com o banco de dados"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # Permite acessar colunas por nome
    return conn

def init_db():
    """Inicializa o banco de dados criando a tabela se não existir"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            descricao TEXT NOT NULL,
            valor REAL NOT NULL,
            tipo TEXT NOT NULL CHECK(tipo IN ('entrada', 'saida')),
            categoria TEXT NOT NULL,
            data DATE NOT NULL
        )
    """)

    conn.commit()
    conn.close()
    print("✅ Banco de dados inicializado!")

def get_all_transacoes():
    """Retorna todas as transações ordenadas por data (mais recente primeiro)"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM transacoes ORDER BY data DESC")
    transacoes = cursor.fetchall()
    conn.close()
    return [dict(t) for t in transacoes]

def add_transacao(descricao, valor, tipo, categoria, data):
    """Adiciona uma nova transação"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO transacoes (descricao, valor, tipo, categoria, data)
        VALUES (?, ?, ?, ?, ?)
    """, (descricao, valor, tipo, categoria, data))

    conn.commit()
    last_id = cursor.lastrowid
    conn.close()
    return last_id

def delete_transacao(id_transacao):
    """Remove uma transação pelo ID"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM transacoes WHERE id = ?", (id_transacao,))

    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted

def get_resumo():
    """Retorna o resumo financeiro: saldo, total de entradas e saídas"""
    conn = get_connection()
    cursor = conn.cursor()

    # Total de entradas
    cursor.execute("SELECT COALESCE(SUM(valor), 0) as total FROM transacoes WHERE tipo = 'entrada'")
    total_entradas = cursor.fetchone()[0]

    # Total de saídas
    cursor.execute("SELECT COALESCE(SUM(valor), 0) as total FROM transacoes WHERE tipo = 'saida'")
    total_saidas = cursor.fetchone()[0]

    conn.close()

    saldo = total_entradas - total_saidas

    return {
        'saldo': saldo,
        'total_entradas': total_entradas,
        'total_saidas': total_saidas
    }
