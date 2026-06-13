# =============================================================================
#  main.py — Ponto de entrada do Sistema de Previsão de Vendas
#
#  Uso:
#      python main.py              → executa tudo (banco + gráficos + dashboard)
#      python main.py --relatorio  → gera relatórios individuais por produto
#      python main.py --dashboard  → gera apenas o dashboard completo
# =============================================================================

import argparse
import pandas as pd

from src.database    import criar_conexao_sqlite, fechar_conexao
from src.seed        import popular_banco
from src.forecasting import carregar_serie_produto, gerar_previsao
from src.visualizacao import (
    plotar_grafico_simples,
    plotar_relatorio_produto,
    plotar_dashboard,
)


def obter_produtos(conn):
    return pd.read_sql(
        "SELECT p.id, p.nome, p.preco_unit, c.nome AS categoria "
        "FROM produtos p JOIN categorias c ON c.id = p.categoria_id ORDER BY p.id",
        conn,
    ).to_dict("records")


def executar_graficos_simples(conn, produtos):
    print("\n📈 Gerando gráficos de previsão individuais...")
    for p in produtos:
        df = carregar_serie_produto(p["id"], conn)
        _, fc_fut = gerar_previsao(df)
        plotar_grafico_simples(df, fc_fut, p["nome"])


def executar_relatorios(conn, produtos):
    print("\n📋 Gerando relatórios completos por produto...")
    for p in produtos:
        df = carregar_serie_produto(p["id"], conn)
        _, fc_fut = gerar_previsao(df)
        plotar_relatorio_produto(df, fc_fut, p["nome"], p["categoria"], p["preco_unit"])


def executar_dashboard(conn, produtos):
    print("\n🖥️  Gerando dashboard completo...")
    resultados = []
    for p in produtos:
        df = carregar_serie_produto(p["id"], conn)
        _, fc_fut = gerar_previsao(df)
        resultados.append({
            "nome":           p["nome"],
            "categoria":      p["categoria"],
            "df":             df,
            "forecast_futuro": fc_fut,
        })
        print(f"  ✅ {p['nome']} processado")
    plotar_dashboard(resultados)


def main():
    parser = argparse.ArgumentParser(description="Sistema de Previsão de Vendas")
    parser.add_argument("--relatorio",  action="store_true", help="Gera relatórios individuais")
    parser.add_argument("--dashboard",  action="store_true", help="Gera apenas o dashboard")
    parser.add_argument("--tudo",       action="store_true", help="Executa tudo")
    args = parser.parse_args()

    print("=" * 60)
    print("  🚀 SISTEMA DE PREVISÃO DE VENDAS")
    print("  Modelo: Meta Prophet | BD: SQLite")
    print("=" * 60)

    # Banco e seed
    conn = criar_conexao_sqlite()
    popular_banco(conn, verbose=True)
    produtos = obter_produtos(conn)

    rodar_tudo = args.tudo or not (args.relatorio or args.dashboard)

    if rodar_tudo or not args.relatorio:
        executar_graficos_simples(conn, produtos)

    if args.relatorio or rodar_tudo:
        executar_relatorios(conn, produtos)

    if args.dashboard or rodar_tudo:
        executar_dashboard(conn, produtos)

    fechar_conexao(conn)
    print("\n✅ Execução concluída!")


if __name__ == "__main__":
    main()
