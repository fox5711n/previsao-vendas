# =============================================================================
#  seed.py — Popula o banco de dados com dados históricos simulados
#  Período: Janeiro/2023 a Dezembro/2024 (2 anos de histórico diário)
# =============================================================================

import numpy as np
import random
from datetime import date, timedelta
from src.database import criar_conexao_sqlite, fechar_conexao, criar_tabelas


def popular_banco(conn=None, verbose: bool = True):
    """
    Cria e popula as tabelas com dados realistas de vendas.
    Sazonalidade de pico em Novembro/Dezembro (Black Friday + Natal).
    """
    if conn is None:
        conn = criar_conexao_sqlite()

    criar_tabelas(conn)
    cursor = conn.cursor()

    # ── Categorias ──────────────────────────────────────────────────────────
    categorias = [("Eletrônicos",), ("Móveis",)]
    cursor.executemany(
        "INSERT OR IGNORE INTO categorias (nome) VALUES (?)", categorias
    )

    cursor.execute('SELECT id FROM categorias WHERE nome="Eletrônicos"')
    id_elet = cursor.fetchone()[0]
    cursor.execute('SELECT id FROM categorias WHERE nome="Móveis"')
    id_mov = cursor.fetchone()[0]

    # ── Produtos ─────────────────────────────────────────────────────────────
    produtos = [
        ("Notebook",      3500.0, id_elet),
        ("Smartphone",    2000.0, id_elet),
        ("Monitor",       1500.0, id_elet),
        ("Cadeira Gamer", 1200.0, id_mov),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO produtos (nome, preco_unit, categoria_id) VALUES (?,?,?)",
        produtos,
    )
    conn.commit()

    # ── Histórico de vendas ──────────────────────────────────────────────────
    cursor.execute("SELECT COUNT(*) FROM vendas")
    if cursor.fetchone()[0] > 0:
        if verbose:
            print("✅ Banco já populado — nenhuma ação necessária.")
        fechar_conexao(conn)
        return

    random.seed(42)
    np.random.seed(42)

    cursor.execute("SELECT id, nome, preco_unit FROM produtos")
    lista_produtos = cursor.fetchall()

    inicio = date(2023, 1, 1)
    fim = date(2024, 12, 31)
    delta = (fim - inicio).days

    # Perfil de sazonalidade por produto
    perfis = {
        "Notebook":      {"base": 8,  "std": 3, "pico": [11, 12], "mult": 2.2},
        "Smartphone":    {"base": 6,  "std": 2, "pico": [11, 12], "mult": 1.8},
        "Monitor":       {"base": 7,  "std": 2, "pico": [11, 12], "mult": 2.0},
        "Cadeira Gamer": {"base": 7,  "std": 2, "pico": [11, 12], "mult": 1.9},
    }

    registros = []
    for pid, nome, preco in lista_produtos:
        p = perfis[nome]
        for i in range(delta + 1):
            d = inicio + timedelta(days=i)
            sazon = p["mult"] if d.month in p["pico"] else 1.0
            trend = 1.0 + 0.0003 * i
            qtd = max(1, int(np.random.normal(p["base"] * sazon * trend, p["std"])))
            rec = round(qtd * preco, 2)
            registros.append((pid, d.isoformat(), qtd, rec))

    cursor.executemany(
        "INSERT INTO vendas (produto_id, data_venda, quantidade, receita) VALUES (?,?,?,?)",
        registros,
    )
    conn.commit()
    fechar_conexao(conn)

    if verbose:
        print(f"✅ {len(registros):,} registros inseridos com sucesso!")


if __name__ == "__main__":
    popular_banco(verbose=True)
