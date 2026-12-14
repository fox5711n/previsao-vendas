<div align="center">

# 📊 Sistema de Previsão de Vendas
### Análise de Histórico + Projeção com Inteligência Artificial

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Prophet](https://img.shields.io/badge/Meta_Prophet-1.1.5-0866FF?style=for-the-badge&logo=meta&logoColor=white)](https://facebook.github.io/prophet/)
[![Pandas](https://img.shields.io/badge/Pandas-2.0%2B-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org)
[![Google Colab](https://img.shields.io/badge/Google_Colab-F9AB00?style=for-the-badge&logo=googlecolab&logoColor=white)](https://colab.research.google.com)

<br/>

> **Projeto acadêmico de análise e previsão de vendas** que utiliza um histórico **simulado** de 2 anos, gerado pelo próprio código (`src/seed.py`), para identificar tendências e projetar os próximos 90 dias por produto, com dashboard e relatórios. Os valores não são de uma empresa real.

<br/>

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/fox5711n/previsao-vendas/blob/main/previsao_vendas_colab.ipynb)

</div>

---

## 🖥️ Dashboard

![Dashboard Completo](assets/screenshots/dashboard_completo.png)

---

## 📋 Relatórios por Produto

<details>
<summary><b>🔵 Notebook — Eletrônicos</b></summary>
<br/>

![Relatório Notebook](assets/screenshots/relatorio_notebook.png)

</details>

<details>
<summary><b>🟢 Smartphone — Eletrônicos</b></summary>
<br/>

![Relatório Smartphone](assets/screenshots/relatorio_smartphone.png)

</details>

<details>
<summary><b>🔴 Monitor — Eletrônicos</b></summary>
<br/>

![Relatório Monitor](assets/screenshots/relatorio_monitor.png)

</details>

<details>
<summary><b>🟣 Cadeira Gamer — Móveis</b></summary>
<br/>

![Relatório Cadeira Gamer](assets/screenshots/relatorio_cadeira_gamer.png)

</details>

---

## ✨ Funcionalidades

| Feature | Descrição |
|---|---|
| 📈 **Previsão com IA** | Modelo Meta Prophet com sazonalidade semanal e anual |
| 🗄️ **Banco de Dados** | SQLite (Colab/local) com suporte a MySQL (produção) |
| 📊 **Dashboard** | Painel unificado com os 4 produtos analisados |
| 📋 **Relatórios** | Relatório individual com KPIs, gráfico mensal e indicadores |
| 📉 **Intervalo de Confiança** | Banda de 80% de confiança nas projeções |
| 🔁 **Média Móvel** | Suavização MM30 para identificar tendências reais |
| 📦 **Modular** | Código organizado em módulos reutilizáveis |

---

## 🏗️ Estrutura do Projeto

```
previsao-vendas/
│
├── 📓 previsao_vendas_colab.ipynb   ← Notebook para Google Colab
├── 🐍 main.py                       ← Ponto de entrada (execução local)
├── 📄 requirements.txt              ← Dependências do projeto
│
├── src/
│   ├── database.py      ← Conexão SQLite / MySQL
│   ├── seed.py          ← Geração do histórico de vendas
│   ├── forecasting.py   ← Modelo Prophet (treino + previsão)
│   └── visualizacao.py  ← Gráficos, relatórios e dashboard
│
└── assets/
    └── screenshots/     ← Imagens dos relatórios gerados
```

---

## 🚀 Como Executar

### ▶️ Opção 1 — Google Colab (recomendado, sem instalação)

1. Clique no botão abaixo:

[![Abrir no Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/fox5711n/previsao-vendas/blob/main/previsao_vendas_colab.ipynb)

2. Execute as células **em ordem** (Ctrl+Enter ou clique em ▶️)
3. A **Célula 1** instala o Prophet — aguarde ~3-5 minutos na primeira vez
4. Todas as visualizações aparecem direto no notebook ✅

---

### 💻 Opção 2 — Execução Local (PyCharm / VS Code)

**1. Clone o repositório**
```bash
git clone https://github.com/fox5711n/previsao-vendas.git
cd previsao-vendas
```

**2. Crie e ative o ambiente virtual**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

**3. Instale as dependências**
```bash
pip install -r requirements.txt
```

**4. Execute o projeto**
```bash
# Execução completa (banco + gráficos + relatórios + dashboard)
python main.py

# Apenas relatórios individuais por produto
python main.py --relatorio

# Apenas o dashboard completo
python main.py --dashboard
```

---

## 🗄️ Banco de Dados

O projeto suporta dois bancos de dados:

| Banco | Quando usar | Configuração |
|---|---|---|
| **SQLite** | Colab, testes, desenvolvimento | Automático (nenhuma config necessária) |
| **MySQL** | Produção, ambiente local com servidor | Descomentar bloco em `src/database.py` |

### Schema do banco

```sql
categorias  (id, nome)
    │
    └── produtos  (id, nome, preco_unit, categoria_id)
                      │
                      └── vendas  (id, produto_id, data_venda, quantidade, receita)
```

---

## 📦 Produtos Analisados

| Produto | Categoria | Preço Unitário | Receita Total Histórica |
|---|---|---|---|
| 🖥️ Notebook      | Eletrônicos | R$ 3.500,00 | R$ 22.424.500 |
| 📱 Smartphone    | Eletrônicos | R$ 2.000,00 | R$ 12.674.000 |
| 🖥️ Monitor       | Eletrônicos | R$ 1.500,00 | R$  9.516.000 |
| 🪑 Cadeira Gamer | Móveis      | R$ 1.200,00 | R$  7.602.000 |

> Período histórico: **Janeiro/2023 → Dezembro/2024**  
> Projeção gerada: **90 dias à frente do último registro**

---

## 🧠 Sobre o Modelo Prophet

O [Prophet](https://facebook.github.io/prophet/) é um modelo de séries temporais desenvolvido pelo time de IA da **Meta (Facebook)**, projetado para:

- ✅ Capturar **sazonalidades** (semanal, anual, feriados)
- ✅ Lidar com **dados faltantes** e outliers
- ✅ Gerar **intervalos de confiança** realistas
- ✅ Funcionar bem com **histórico de 1-2 anos**

```
Dados históricos (ds, y)
        │
        ▼
  [Modelo Prophet]
  ├── Tendência linear/logística
  ├── Sazonalidade anual (Natal, Black Friday)
  └── Sazonalidade semanal
        │
        ▼
  Previsão 90 dias
  + Intervalo de confiança 80%
```

---

## 🛠️ Tecnologias Utilizadas

| Tecnologia | Versão | Finalidade |
|---|---|---|
| Python | 3.10+ | Linguagem principal |
| Prophet | 1.1.5 | Modelo de previsão de séries temporais |
| Pandas | 2.0+ | Manipulação e análise de dados |
| Matplotlib | 3.7+ | Visualizações e gráficos |
| SQLite | built-in | Banco de dados (Colab/local) |
| MySQL | 8.0+ | Banco de dados (produção) |
| NumPy | 1.24+ | Geração de dados e cálculos |

---

## 👤 Autor

Feito por Victor Junior Alves da Silva Matos, estudante de Análise e Desenvolvimento de Sistemas (Estácio, conclusão prevista para dezembro de 2027), como projeto acadêmico de análise de dados.

> **Aviso sobre os dados:** o histórico de vendas de janeiro/2023 a dezembro/2024 é simulado e gerado em `src/seed.py` com sazonalidade programada. As receitas da tabela de produtos são resultado dessa simulação, não de vendas reais.

---

<div align="center">

**⭐ Se este projeto foi útil, deixe uma estrela no repositório!**

</div>
