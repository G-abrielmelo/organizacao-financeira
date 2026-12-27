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
    """Inicializa o banco criando as tabelas se não existirem"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            senha_hash TEXT NOT NULL,
            is_demo INTEGER NOT NULL DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER REFERENCES usuarios(id),
            descricao TEXT NOT NULL,
            valor REAL NOT NULL,
            tipo TEXT NOT NULL CHECK(tipo IN ('entrada', 'saida')),
            categoria TEXT NOT NULL,
            data DATE NOT NULL
        )
    """)

    # Banco antigo, criado antes do login, não tem a coluna usuario_id.
    # PRAGMA table_info lista as colunas que a tabela já tem.
    colunas = [linha[1] for linha in cursor.execute("PRAGMA table_info(transacoes)")]
    if "usuario_id" not in colunas:
        cursor.execute(
            "ALTER TABLE transacoes ADD COLUMN usuario_id INTEGER REFERENCES usuarios(id)"
        )

    conn.commit()
    conn.close()
    print("✅ Banco de dados inicializado!")

def criar_usuario(username, senha_hash, is_demo=False):
    """Cria o usuário se ele ainda não existir e retorna o registro dele"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR IGNORE INTO usuarios (username, senha_hash, is_demo) VALUES (?, ?, ?)",
        (username, senha_hash, 1 if is_demo else 0),
    )
    conn.commit()
    usuario = cursor.execute(
        "SELECT * FROM usuarios WHERE username = ?", (username,)
    ).fetchone()
    conn.close()
    return dict(usuario)

def get_usuario_por_username(username):
    """Busca um usuário pelo nome de login; retorna None se não existir"""
    conn = get_connection()
    usuario = conn.execute(
        "SELECT * FROM usuarios WHERE username = ?", (username,)
    ).fetchone()
    conn.close()
    return dict(usuario) if usuario else None

def get_usuario_por_id(usuario_id):
    """Busca um usuário pelo id; retorna None se não existir"""
    conn = get_connection()
    usuario = conn.execute(
        "SELECT * FROM usuarios WHERE id = ?", (usuario_id,)
    ).fetchone()
    conn.close()
    return dict(usuario) if usuario else None

def atribuir_transacoes_sem_dono(usuario_id):
    """Transações antigas, de antes do login, passam a ser desse usuário"""
    conn = get_connection()
    conn.execute(
        "UPDATE transacoes SET usuario_id = ? WHERE usuario_id IS NULL",
        (usuario_id,),
    )
    conn.commit()
    conn.close()

def contar_transacoes(usuario_id):
    """Conta quantas transações esse usuário tem"""
    conn = get_connection()
    total = conn.execute(
        "SELECT COUNT(*) FROM transacoes WHERE usuario_id = ?", (usuario_id,)
    ).fetchone()[0]
    conn.close()
    return total

def apagar_transacoes_do_usuario(usuario_id):
    """Apaga todas as transações desse usuário (usado no reset da demo)"""
    conn = get_connection()
    conn.execute(
        "DELETE FROM transacoes WHERE usuario_id = ?", (usuario_id,)
    )
    conn.commit()
    conn.close()

def get_all_transacoes(usuario_id):
    """Retorna as transações do usuário, mais recentes primeiro"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM transacoes WHERE usuario_id = ? ORDER BY data DESC, id DESC",
        (usuario_id,),
    )
    transacoes = cursor.fetchall()
    conn.close()
    return [dict(t) for t in transacoes]

def add_transacao(usuario_id, descricao, valor, tipo, categoria, data):
    """Adiciona uma nova transação para o usuário"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO transacoes (usuario_id, descricao, valor, tipo, categoria, data)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (usuario_id, descricao, valor, tipo, categoria, data))

    conn.commit()
    last_id = cursor.lastrowid
    conn.close()
    return last_id

def delete_transacao(id_transacao, usuario_id):
    """Remove a transação só se ela pertencer ao usuário"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM transacoes WHERE id = ? AND usuario_id = ?",
        (id_transacao, usuario_id),
    )

    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted

def get_resumo(usuario_id):
    """Retorna o resumo do usuário: saldo, total de entradas e saídas"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COALESCE(SUM(valor), 0) as total FROM transacoes WHERE usuario_id = ? AND tipo = 'entrada'",
        (usuario_id,),
    )
    total_entradas = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COALESCE(SUM(valor), 0) as total FROM transacoes WHERE usuario_id = ? AND tipo = 'saida'",
        (usuario_id,),
    )
    total_saidas = cursor.fetchone()[0]

    conn.close()

    saldo = total_entradas - total_saidas

    return {
        'saldo': saldo,
        'total_entradas': total_entradas,
        'total_saidas': total_saidas
    }
