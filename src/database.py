# =============================================================================
#  database.py — Módulo de conexão com banco de dados
#  Suporta MySQL (produção/local) e SQLite (Colab/testes)
# =============================================================================

import sqlite3
import os

# ---------------------------------------------------------------------------
# SQLite — usado no Google Colab e para testes locais
# ---------------------------------------------------------------------------

SQLITE_PATH = "vendas.db"


def criar_conexao_sqlite(path: str = SQLITE_PATH):
    """Retorna uma conexão SQLite."""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def fechar_conexao(conn):
    """Fecha a conexão com o banco."""
    if conn:
        conn.close()


def criar_tabelas(conn):
    """Cria as tabelas do projeto caso não existam."""
    cursor = conn.cursor()
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS categorias (
            id   INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS produtos (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            nome         TEXT    NOT NULL,
            preco_unit   REAL    NOT NULL,
            categoria_id INTEGER,
            FOREIGN KEY (categoria_id) REFERENCES categorias(id)
        );

        CREATE TABLE IF NOT EXISTS vendas (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            produto_id  INTEGER NOT NULL,
            data_venda  TEXT    NOT NULL,
            quantidade  INTEGER NOT NULL,
            receita     REAL    NOT NULL,
            FOREIGN KEY (produto_id) REFERENCES produtos(id)
        );
    """)
    conn.commit()
    return conn


# ---------------------------------------------------------------------------
# MySQL — usado no ambiente local (PyCharm)
# Descomente e configure caso queira usar MySQL
# ---------------------------------------------------------------------------

# import mysql.connector
#
# MYSQL_CONFIG = {
#     "host":     os.getenv("DB_HOST",     "localhost"),
#     "user":     os.getenv("DB_USER",     "root"),
#     "password": os.getenv("DB_PASSWORD", ""),
#     "database": os.getenv("DB_NAME",     "previsao_vendas"),
# }
#
# def criar_conexao_mysql():
#     return mysql.connector.connect(**MYSQL_CONFIG)
