# ApiAnalytics

Cliente Python para acessar e visualizar dados econômicos da API do SIDRA (IBGE). Para o teste técnico do CNI, utilizei poucas bibliotecas e priporizei a simplicidade e velocidade do código, tempo estiamado de produção: 6Hrs

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Pandas](https://img.shields.io/badge/Pandas-Latest-green.svg)](https://pandas.pydata.org)
[![SIDRA](https://img.shields.io/badge/SIDRA-IBGE-orange.svg)](https://sidra.ibge.gov.br)

## Características

- **Simples**: Converte dados da API diretamente para formato Parquet, resolvi deixar o método o mais simples possível.
- **Interativo**: Interface de console com menu navegável
- **Completo**: Análise automática dos dados
- **Eficiente**: Otimizado para performance

## Instalação e Uso

### Instalação
```bash
git clone "HTTP"
cd ApiAnalytics
pip install -r requirements.txt
```

### Uso Básico

**1. Converter dados da API para Parquet:**
```bash
python main.py
```

**2. Explorar dados interativamente:**
```bash
python view.py
```

## Menu Interativo

O arquivo `view.py` oferece um menu com as seguintes opções:

```
MENU INTERATIVO - DADOS SIDRA
===============================================
1. Análise completa
2. Resumo da tabela
3. Informações do dataset
4. Primeiras linhas
5. Análise de colunas
6. Lista de variáveis
7. Períodos disponíveis
8. Recarregar dados
0. Sair
```

## Exemplo de Código

```python
from src import SidraAPI, DataViewer

# Conectar a API do SIDRA
sidra = SidraAPI()
viewer = DataViewer()

# Buscar dados do IPCA (Tabela 1737)
metadata = sidra.fetch_table_metadata(1737)
df = sidra.create_dataframe(metadata, max_periods=12)

# Salvar em formato Parquet
sidra.save_data(df, 'data/ipca_analysis.parquet')

# Visualizar dados
summary = sidra.extract_summary(metadata)
viewer.display_full_analysis(df, summary)
```

## Estrutura do Projeto

```
ApiAnalytics/
├── src/
│   ├── simple_sidra.py    # Classes principais
│   ├── config.py          # Configurações
│   └── __init__.py        
├── tests/
│   ├── test_sidra_api.py  # Testes unitários
│   └── __init__.py        
├── data/
│   └── ipca_sidra.parquet # Dados processados
├── main.py               # Script de conversão
├── view.py               # Interface interativa
├── requirements.txt      # Dependências
└── README.md             
```

## Classes Principais

### SidraAPI
- `fetch_table_metadata(table_id)` - Busca metadados de uma tabela
- `create_dataframe(metadata, max_periods)` - Cria DataFrame estruturado  
- `save_data(df, filename)` - Salva dados em formato Parquet
- `load_data(filename)` - Carrega dados do arquivo Parquet

### DataViewer  
- `display_full_analysis(df, summary)` - Análise completa dos dados
- `print_summary(summary)` - Resumo da tabela
- `print_dataframe_info(df)` - Informações do dataset  
- `print_variables_summary(df)` - Lista de variáveis
- `print_periods_summary(df)` - Períodos disponíveis

### Viewer
- `run_interactive()` - Inicia o menu interativo
- `load_data()` - Carrega dados do arquivo Parquet
- `show_menu()` - Exibe opções do menu

## Dados IPCA - Tabela 1737

### Variáveis Disponíveis:
1. IPCA - Número-índice (base: dezembro/1993 = 100)
2. IPCA - Variação mensal
3. IPCA - Variação acumulada em 3 meses
4. IPCA - Variação acumulada em 6 meses
5. IPCA - Variação acumulada no ano
6. IPCA - Variação acumulada em 12 meses

### Características:
- 548 períodos históricos disponíveis
- 6 variáveis de inflação
- Dados atualizados mensalmente pelo IBGE
- Série histórica desde 1994

## Testes

Para executar os testes unitários:

```bash
python tests/test_sidra_api.py
```

## Configuração Avançada

### Customizar número de períodos:
```python
# Buscar mais períodos históricos
df = sidra.create_dataframe(metadata, max_periods=24)  # 2 anos

# Buscar todos os períodos disponíveis
df = sidra.create_dataframe(metadata, max_periods=None)  # Todos os 548 períodos
```

### Outras tabelas SIDRA:
```python
metadata = sidra.fetch_table_metadata(1419)  # IPCA-15
metadata = sidra.fetch_table_metadata(1620)  # PIB Trimestral  
metadata = sidra.fetch_table_metadata(3653)  # SELIC
```
