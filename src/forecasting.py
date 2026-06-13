# =============================================================================
#  forecasting.py — Modelo de previsão com Meta Prophet
#  Gera previsão de 90 dias para cada produto
# =============================================================================

import pandas as pd
import warnings
warnings.filterwarnings("ignore")

from prophet import Prophet
from src.database import criar_conexao_sqlite, fechar_conexao


def carregar_serie_produto(pid: int, conn=None) -> pd.DataFrame:
    """Carrega o histórico de vendas de um produto como DataFrame Prophet."""
    if conn is None:
        conn = criar_conexao_sqlite()
        fechar = True
    else:
        fechar = False

    df = pd.read_sql(
        f"SELECT data_venda AS ds, receita AS y FROM vendas "
        f"WHERE produto_id = {pid} ORDER BY data_venda",
        conn,
    )
    df["ds"] = pd.to_datetime(df["ds"])

    if fechar:
        fechar_conexao(conn)

    return df


def gerar_previsao(df: pd.DataFrame, dias: int = 90) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Treina o modelo Prophet e retorna (df_historico, df_previsao_futura).

    Parameters
    ----------
    df   : DataFrame com colunas 'ds' e 'y'
    dias : Horizonte de previsão em dias

    Returns
    -------
    (forecast_completo, forecast_futuro)
    """
    modelo = Prophet(
        interval_width=0.8,
        daily_seasonality=False,
        weekly_seasonality=True,
        yearly_seasonality=True,
    )
    modelo.fit(df)

    futuro = modelo.make_future_dataframe(periods=dias)
    forecast = modelo.predict(futuro)

    data_corte = df["ds"].max()
    forecast_futuro = forecast[forecast["ds"] > data_corte].copy()

    return forecast, forecast_futuro


def calcular_indicadores(df: pd.DataFrame, forecast_futuro: pd.DataFrame, preco: float) -> dict:
    """Retorna dicionário com os principais KPIs do produto."""
    df["mes"] = df["ds"].dt.to_period("M")
    mensal = df.groupby("mes")["y"].sum()

    tendencia = ((mensal.iloc[-1] - mensal.iloc[0]) / mensal.iloc[0]) * 100

    return {
        "receita_total":  df["y"].sum(),
        "media_diaria":   df["y"].mean(),
        "total_previsao": forecast_futuro["yhat"].sum(),
        "tendencia_pct":  tendencia,
        "preco_unit":     preco,
    }
