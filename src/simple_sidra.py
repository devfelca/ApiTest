import requests
import pandas as pd
import json
import os
from typing import Dict, List, Optional
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SidraAPI:
    """
    Cliente simples para a API do SIDRA (IBGE)
    """

    def __init__(self, base_url: str = "https://sidra.ibge.gov.br/Ajax/Json/Tabela"):
        """
        Inicializa a classe SidraAPI
        
        Args:
            base_url: URL base da API do SIDRA
        """
        self.base_url = base_url
        self.session = requests.Session()

    def fetch_table_metadata(self, tabela_id: int, versao: int = -1) -> Optional[Dict]:
        """
        Busca metadados completos da tabela do SIDRA
        
        Args:
            tabela_id: ID da tabela no SIDRA
            versao: Versão da tabela (-1 para mais recente)

        Returns:
            Dicionário com metadados da tabela ou None em caso de erro
        """
        url = f"{self.base_url}/1/{tabela_id}"
        params = {'versao': versao}
        
        try:
            logger.info(f"Buscando metadados da tabela {tabela_id}")
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Metadados obtidos: {data.get('Nome', 'N/A')}")
            
            return data
            
        except requests.RequestException as e:
            logger.error(f"Erro ao buscar dados: {e}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"Erro ao decodificar JSON: {e}")
            return None

    def extract_summary(self, metadata: Dict) -> Dict:
        """
        Extrai resumo dos metadados
        
        Args:
            metadata: Metadados da tabela
            
        Returns:
            Dicionário com resumo
        """
        try:
            periodos = metadata.get('Periodos', {}).get('Periodos', [])
            variaveis = metadata.get('Variaveis', [])
            territorios = metadata.get('Territorios', {}).get('Territorios', [])
            
            return {
                'id': metadata.get('Id'),
                'nome': metadata.get('Nome'),
                'fonte': metadata.get('Fonte'),
                'total_periodos': len(periodos),
                'total_variaveis': len(variaveis),
                'total_territorios': len(territorios),
                'ultimo_periodo': periodos[0]['Nome'] if periodos else None,
                'data_atualizacao': metadata.get('DataAtualizacao')
            }
        except Exception as e:
            logger.error(f"Erro ao extrair resumo: {e}")
            return {}

    def create_dataframe(self, metadata: Dict, max_periods: int = 12) -> pd.DataFrame:
        """
        Cria DataFrame estruturado dos metadados
        
        Args:
            metadata: Metadados da tabela
            max_periods: Máximo de períodos a incluir
            
        Returns:
            DataFrame com dados estruturados
        """
        try:
            periodos = metadata.get('Periodos', {}).get('Periodos', [])[:max_periods]
            variaveis = metadata.get('Variaveis', [])
            
            data_list = []
            for periodo in periodos:
                for variavel in variaveis:
                    registro = {
                        'periodo_nome': periodo.get('Nome'),
                        'periodo_codigo': periodo.get('Codigo'),
                        'periodo_id': periodo.get('Id'),
                        'variavel_nome': variavel.get('Nome'),
                        'variavel_id': variavel.get('Id'),
                        'disponivel': periodo.get('Disponivel', False)
                    }
                    data_list.append(registro)
            
            df = pd.DataFrame(data_list)
            logger.info(f"DataFrame criado: {len(df)} registros")
            return df
            
        except Exception as e:
            logger.error(f"Erro ao criar DataFrame: {e}")
            return pd.DataFrame()

    def save_data(self, df: pd.DataFrame, filename: str) -> bool:
        """
        Salva DataFrame em formato Parquet
        
        Args:
            df: DataFrame a ser salvo
            filename: Nome do arquivo
            
        Returns:
            True se salvou com sucesso
        """
        try:
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            df.to_parquet(filename, compression='snappy', index=False)
            logger.info(f"Dados salvos: {filename}")
            return True
        except Exception as e:
            logger.error(f"Erro ao salvar: {e}")
            return False

    def load_data(self, filename: str) -> pd.DataFrame:
        """
        Carrega DataFrame de arquivo Parquet
        
        Args:
            filename: Nome do arquivo
            
        Returns:
            DataFrame carregado
        """
        try:
            if not os.path.exists(filename):
                logger.error(f"Arquivo não encontrado: {filename}")
                return pd.DataFrame()
                
            df = pd.read_parquet(filename)
            logger.info(f"Dados carregados: {len(df)} registros")
            return df
        except Exception as e:
            logger.error(f"Erro ao carregar: {e}")
            return pd.DataFrame()

    def __del__(self):
        """Fechar sessão HTTP"""
        if hasattr(self, 'session'):
            self.session.close()


class DataViewer:
    """
    Classe para visualizar dados do Parquet de forma elegante no console
    """
    
    def __init__(self):
        """Inicializa o visualizador"""
        self.separator = "=" * 80
        self.sub_separator = "-" * 60

    def print_header(self, title: str):
        """Imprime cabeçalho formatado"""
        print(f"\n{self.separator}")
        print(f"{title.upper()}")
        print(self.separator)

    def print_summary(self, summary: Dict):
        """
        Exibe resumo da tabela de forma formatada
        
        Args:
            summary: Dicionário com resumo dos dados
        """
        self.print_header("Resumo da Tabela SIDRA")
        
        print(f"ID: {summary.get('id', 'N/A')}")
        print(f"Nome: {summary.get('nome', 'N/A')}")
        print(f"Fonte: {summary.get('fonte', 'N/A')}")
        print(f"Último período: {summary.get('ultimo_periodo', 'N/A')}")
        print(f"Atualização: {summary.get('data_atualizacao', 'N/A')}")
        
        print(f"\nEstatísticas:")
        print(f"{summary.get('total_periodos', 0):,} períodos disponíveis")
        print(f"{summary.get('total_variaveis', 0)} variáveis")
        print(f"{summary.get('total_territorios', 0)} territórios")

    def print_dataframe_info(self, df: pd.DataFrame):
        """
        Exibe informações do DataFrame
        
        Args:
            df: DataFrame a ser analisado
        """
        if df.empty:
            print("DataFrame está vazio!")
            return
            
        self.print_header("Informações do Dataset")
        
        print(f"Dimensões: {df.shape[0]:,} linhas × {df.shape[1]} colunas")
        print(f"Tamanho em memória: {df.memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB")
        
        print(f"\nTipos de dados:")
        for dtype, count in df.dtypes.value_counts().items():
            print(f"   • {dtype}: {count} colunas")
        
        print(f"\nEstatísticas de dados faltantes:")
        missing = df.isnull().sum()
        if missing.sum() > 0:
            for col, count in missing[missing > 0].items():
                percentage = (count / len(df)) * 100
                print(f"   • {col}: {count:,} ({percentage:.1f}%)")
        else:
            print("Nenhum dado faltante!")

    def print_sample_data(self, df: pd.DataFrame, n_rows: int = 5):
        """
        Exibe amostra dos dados
        
        Args:
            df: DataFrame
            n_rows: Número de linhas a exibir
        """
        if df.empty:
            return
            
        self.print_header(f"Primeiras {n_rows} linhas")
        
        # Configurar display do pandas para melhor visualização
        with pd.option_context('display.max_columns', None, 
                              'display.width', None, 
                              'display.max_colwidth', 50):
            print(df.head(n_rows).to_string())

    def print_column_analysis(self, df: pd.DataFrame):
        """
        Analisa e exibe informações das colunas
        
        Args:
            df: DataFrame a ser analisado
        """
        if df.empty:
            return
            
        self.print_header("Análise das Colunas")
        
        for col in df.columns:
            print(f"\n{col}")
            print(f"   Tipo: {df[col].dtype}")
            print(f"   Valores únicos: {df[col].nunique():,}")
            
            if df[col].dtype in ['object', 'string']:
                # Para colunas de texto
                valores_mais_comuns = df[col].value_counts().head(3)
                print(f"   Valores mais comuns:")
                for valor, count in valores_mais_comuns.items():
                    valor_truncado = str(valor)[:40] + "..." if len(str(valor)) > 40 else str(valor)
                    print(f"{valor_truncado}: {count:,}")
            elif df[col].dtype in ['int64', 'float64']:
                # Para colunas numéricas
                print(f"   Mín: {df[col].min()}")
                print(f"   Máx: {df[col].max()}")
                print(f"   Média: {df[col].mean():.2f}")

    def display_full_analysis(self, df: pd.DataFrame, summary: Dict = None):
        """
        Exibe análise completa dos dados
        
        Args:
            df: DataFrame a ser analisado
            summary: Resumo opcional dos metadados
        """
        print("\n" + "🎯" * 40)
        print("ANÁLISE COMPLETA DOS DADOS SIDRA")
        print("🎯" * 40)
        
        if summary:
            self.print_summary(summary)
        
        self.print_dataframe_info(df)
        self.print_sample_data(df)
        self.print_column_analysis(df)
        
        print(f"\n{self.separator}")
        print("✅ Análise concluída!")
        print(self.separator)

    def print_variables_summary(self, df: pd.DataFrame):
        """
        Exibe resumo das variáveis disponíveis
        
        Args:
            df: DataFrame com dados
        """
        if 'variavel_nome' not in df.columns:
            return
            
        self.print_header("Variáveis Disponíveis")
        
        variaveis = df['variavel_nome'].unique()
        for i, var in enumerate(variaveis, 1):
            print(f"{i:2d}. {var}")

    def print_periods_summary(self, df: pd.DataFrame, limit: int = 10):
        """
        Exibe resumo dos períodos mais recentes
        
        Args:
            df: DataFrame com dados
            limit: Número de períodos a exibir
        """
        if 'periodo_nome' not in df.columns:
            return
            
        self.print_header(f"Últimos {limit} Períodos")
        
        periodos = df['periodo_nome'].unique()[:limit]
        for i, periodo in enumerate(periodos, 1):
            print(f"{i:2d}. {periodo}")
