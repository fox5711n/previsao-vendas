# =============================================================================
#  visualizacao.py — Geração de gráficos, relatórios e dashboard
# =============================================================================

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.dates as mdates
import matplotlib.ticker as mticker
import warnings
warnings.filterwarnings("ignore")

from datetime import timedelta

# ── Paleta de cores por produto ──────────────────────────────────────────────
PALETA = {
    "Notebook":      {"hist": "#1f77b4", "prev": "#d62728", "label": "Eletrônicos", "badge": "#1565C0"},
    "Smartphone":    {"hist": "#2ca02c", "prev": "#ff7f0e", "label": "Eletrônicos", "badge": "#1565C0"},
    "Monitor":       {"hist": "#d62728", "prev": "#555555", "label": "Eletrônicos", "badge": "#1565C0"},
    "Cadeira Gamer": {"hist": "#9467bd", "prev": "#17becf", "label": "Móveis",      "badge": "#4CAF50"},
}


def _fmt_reais(valor: float) -> str:
    if valor >= 1_000_000:
        return f"R${valor/1e6:.2f}M"
    if valor >= 1_000:
        return f"R${valor/1e3:.0f}k"
    return f"R${valor:.0f}"


# ── 1. Gráfico simples de previsão ────────────────────────────────────────────
def plotar_grafico_simples(df, forecast_futuro, nome: str, salvar: bool = True):
    """Gráfico individual de vendas reais + previsão Prophet."""
    cor = PALETA[nome]["hist"]
    data_corte = df["ds"].max()
    total_prev = forecast_futuro["yhat"].sum()

    fig, ax = plt.subplots(figsize=(14, 5))
    ax.plot(df["ds"], df["y"], color=cor, alpha=0.35, linewidth=0.7, label="Vendas Reais")
    ax.plot(forecast_futuro["ds"], forecast_futuro["yhat"], "--", color="#d62728",
            linewidth=1.8, label="Previsão Prophet")
    ax.fill_between(forecast_futuro["ds"],
                    forecast_futuro["yhat_lower"], forecast_futuro["yhat_upper"],
                    alpha=0.18, color="#d62728", label="Intervalo de Confiança")
    ax.axvline(data_corte, color="navy", linestyle=":", linewidth=1.2, alpha=0.7)
    ax.text(data_corte + timedelta(days=3), ax.get_ylim()[1] * 0.95,
            "← Real | Futuro →", fontsize=8, color="navy", alpha=0.8)

    ax.set_title(f"Previsão de Vendas — {nome}", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Data", fontsize=11)
    ax.set_ylabel("Valor de Vendas (R$)", fontsize=11)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"R${v:,.0f}"))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b/%Y"))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    plt.xticks(rotation=45)
    ax.legend(loc="upper left", fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.set_facecolor("#f9f9f9")
    fig.tight_layout()

    if salvar:
        path = f"grafico_{nome.lower().replace(' ', '_')}.png"
        plt.savefig(path, dpi=150, bbox_inches="tight")
        print(f"  📊 Salvo: {path}")

    plt.show()
    print(f"  💰 Previsão 90 dias — {nome}: R$ {total_prev:,.0f}\n")


# ── 2. Relatório completo por produto ─────────────────────────────────────────
def plotar_relatorio_produto(df, forecast_futuro, nome: str,
                              categoria: str, preco: float, salvar: bool = True):
    """Relatório com série diária, receita mensal e tabela de indicadores."""
    c = PALETA[nome]
    data_corte = df["ds"].max()
    total_prev = forecast_futuro["yhat"].sum()

    df = df.copy()
    df["mes"] = df["ds"].dt.to_period("M")
    df["mm30"] = df["y"].rolling(30, min_periods=1).mean()
    mensal = df.groupby("mes")["y"].sum().reset_index()
    mensal["mes_str"] = mensal["mes"].astype(str)
    idx_pico   = mensal["y"].idxmax()
    pico_val   = mensal.loc[idx_pico, "y"]
    pico_label = pd.Period(mensal.loc[idx_pico, "mes_str"]).strftime("%b/%y")
    tendencia  = ((mensal.iloc[-1]["y"] - mensal.iloc[0]["y"]) / mensal.iloc[0]["y"]) * 100

    receita_total = df["y"].sum()
    unidades_tot  = int(df["y"].sum() / preco)
    media_diaria  = df["y"].mean()

    fig = plt.figure(figsize=(16, 11))
    fig.patch.set_facecolor("white")
    gs = gridspec.GridSpec(2, 2, figure=fig, height_ratios=[1.5, 1], hspace=0.45, wspace=0.35)
    fig.suptitle("RELATÓRIO DE ANÁLISE E PREVISÃO DE VENDAS",
                 fontsize=16, fontweight="bold", color="#1a1a6e", y=0.98)

    # Série diária
    ax1 = fig.add_subplot(gs[0, :])
    ax1.fill_between(df["ds"], df["y"], alpha=0.12, color=c["hist"])
    ax1.plot(df["ds"], df["y"],    color=c["hist"], alpha=0.35, linewidth=0.7)
    ax1.plot(df["ds"], df["mm30"], color=c["hist"], linewidth=2.2,
             label="Média Móvel 30 dias (Real)")
    ax1.plot(forecast_futuro["ds"], forecast_futuro["yhat"], "--",
             color=c["prev"], linewidth=2.0, label="Previsão Prophet (90 dias)")
    ax1.fill_between(forecast_futuro["ds"],
                     forecast_futuro["yhat_lower"], forecast_futuro["yhat_upper"],
                     alpha=0.18, color=c["prev"])
    ax1.axvline(data_corte, color="navy", linestyle=":", linewidth=1.2)
    ax1.text(data_corte + pd.Timedelta(days=2), ax1.get_ylim()[1] * 0.93,
             "Início da\nPrevisão", fontsize=7.5, color="navy",
             bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.7))
    ax1.set_title(f"Evolução de Vendas — {nome} ({categoria})",
                  fontsize=13, fontweight="bold", pad=8)
    ax1.set_ylabel("Receita Diária (R$)", fontsize=10)
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"R$ {v:,.0f}"))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b/%Y"))
    ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    plt.setp(ax1.xaxis.get_majorticklabels(), rotation=30, ha="right")
    ax1.legend(fontsize=9, loc="upper left")
    ax1.grid(True, alpha=0.25)
    ax1.set_facecolor("#fafafa")

    # Receita mensal
    ax2 = fig.add_subplot(gs[1, 0])
    cores_bar = [c["prev"] if i == idx_pico else c["hist"] for i in mensal.index]
    ax2.bar(range(len(mensal)), mensal["y"], color=cores_bar, width=0.75, edgecolor="none")
    ax2.annotate(f"Pico: {pico_label}",
                 xy=(idx_pico, pico_val),
                 xytext=(min(idx_pico + 1, len(mensal) - 1), pico_val * 1.04),
                 fontsize=8, color=c["prev"], fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=c["prev"], lw=1.2))
    xt = list(range(0, len(mensal), 3))
    xl = [pd.Period(mensal.iloc[i]["mes_str"]).strftime("%b/%y") for i in xt]
    ax2.set_xticks(xt)
    ax2.set_xticklabels(xl, rotation=45, ha="right", fontsize=8)
    ax2.set_title("Receita Mensal Histórica", fontsize=11, fontweight="bold")
    ax2.set_ylabel("Receita (R$ mil)", fontsize=9)
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"R$ {v/1000:.0f}k"))
    ax2.grid(True, axis="y", alpha=0.25)
    ax2.set_facecolor("#fafafa")

    # Indicadores
    ax3 = fig.add_subplot(gs[1, 1])
    ax3.axis("off")
    seta = "▼" if tendencia < 0 else "▲"
    indicadores = [
        ["Receita Total (Histórico)", f"R$ {receita_total:,.0f}"],
        ["Unidades Vendidas",         f"{unidades_tot:,} unidades"],
        ["Média Diária",              f"R$ {media_diaria:,.0f}"],
        ["Previsão Próx. 90 dias",    f"R$ {total_prev:,.0f}"],
        ["Tendência",                 f"{seta} {abs(tendencia):.1f}%"],
        ["Preço Unitário",            f"R$ {preco:,.2f}"],
    ]
    tab = ax3.table(cellText=indicadores, colWidths=[0.6, 0.4],
                    loc="center", cellLoc="left")
    tab.auto_set_font_size(False)
    tab.set_fontsize(10)
    tab.scale(1, 2.1)
    for (r, col), cell in tab.get_celld().items():
        cell.set_edgecolor("#cccccc")
        if col == 1:
            cell.set_text_props(fontweight="bold", color="#1a1a6e")
            cell.set_facecolor("#eef2ff")
        else:
            cell.set_facecolor("#ffffff")
    ax3.set_title("Indicadores do Produto", fontsize=11, fontweight="bold", pad=8)

    fig.text(0.5, 0.01,
             "Fonte: Sistema de Previsão de Vendas  |  Modelo: Prophet (Meta AI)  |  BD: SQLite / MySQL",
             ha="center", fontsize=8, color="gray", style="italic")

    if salvar:
        path = f"relatorio_{nome.lower().replace(' ', '_')}.png"
        plt.savefig(path, dpi=150, bbox_inches="tight")
        print(f"  📋 Salvo: {path}")

    plt.show()


# ── 3. Dashboard 4 produtos ───────────────────────────────────────────────────
def plotar_dashboard(resultados: list, salvar: bool = True):
    """
    Dashboard com 4 subplots (2x2).

    Parameters
    ----------
    resultados : lista de dicts com chaves: nome, categoria, df, forecast_futuro
    """
    fig = plt.figure(figsize=(20, 13))
    fig.patch.set_facecolor("white")
    fig.suptitle(
        "DASHBOARD — PREVISÃO DE VENDAS POR PRODUTO\nAnálise Histórica 2023-2024 + Projeção 2025",
        fontsize=17, fontweight="bold", color="#1a1a6e", y=1.01,
    )
    gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.38, wspace=0.12)

    for idx, r in enumerate(resultados):
        nome     = r["nome"]
        df       = r["df"].copy()
        fc_fut   = r["forecast_futuro"]
        c        = PALETA[nome]
        data_corte = df["ds"].max()
        total_hist = df["y"].sum()
        total_prev = fc_fut["yhat"].sum()
        df["mm30"] = df["y"].rolling(30, min_periods=1).mean()

        ax = fig.add_subplot(gs[idx // 2, idx % 2])
        ax.fill_between(df["ds"], df["y"], alpha=0.1, color=c["hist"])
        ax.plot(df["ds"], df["y"],    color=c["hist"], alpha=0.25, linewidth=0.5)
        ax.plot(df["ds"], df["mm30"], color=c["hist"], linewidth=2.0, label="Histórico (MM30)")
        ax.plot(fc_fut["ds"], fc_fut["yhat"], "--", color=c["prev"],
                linewidth=1.8, label="Previsão 90d")
        ax.fill_between(fc_fut["ds"], fc_fut["yhat_lower"], fc_fut["yhat_upper"],
                        alpha=0.15, color=c["prev"])
        ax.axvline(data_corte, color="navy", linestyle=":", linewidth=1.0, alpha=0.6)
        ax.text(0.98, 0.97, c["label"], transform=ax.transAxes,
                ha="right", va="top", fontsize=8, color="white", fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.3", facecolor=c["badge"], alpha=0.85))

        hist_fmt = _fmt_reais(total_hist)
        ax.set_title(
            f"{nome}  ({r['categoria']})\nHistórico: {hist_fmt} | Previsão90d: R$ {total_prev:,.0f}",
            fontsize=10, fontweight="bold", loc="left", pad=6,
        )
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"R${v/1000:.0f}k"))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b/%y"))
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=30, ha="right", fontsize=8)
        ax.legend(fontsize=8, loc="upper left")
        ax.grid(True, alpha=0.2)
        ax.set_facecolor("#f9f9f9")

    fig.text(0.5, -0.01,
             "Fonte: Sistema de Previsão de Vendas com Big Data  |  Modelo: Prophet  |  BD: SQLite / MySQL",
             ha="center", fontsize=9, color="gray", style="italic")

    if salvar:
        plt.savefig("dashboard_completo.png", dpi=150, bbox_inches="tight")
        print("  🖥️  Dashboard salvo: dashboard_completo.png")

    plt.show()
