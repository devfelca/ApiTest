"""
API SIDRA -> Parquet (Simples e Direto)
"""
import logging
import os
from src.simple_sidra import SidraAPI

# Configurar logging simples
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')


def main():
    """
    Transforma dados da API SIDRA em arquivo Parquet
    """
    try:
        print("ApiAnalytics - SIDRA p/ Parquet")
        print("=" * 40)
        
        # Configuração
        TABELA_ID = 1737  # IPCA
        OUTPUT_FILE = 'data/ipca_sidra.parquet'
        MAX_PERIODS = 12  # Últimos 12 meses
        
        # Inicializar API
        sidra = SidraAPI()
        
        # 1. Buscar metadados
        print(f"📡 Buscando tabela {TABELA_ID}...")
        metadata = sidra.fetch_table_metadata(TABELA_ID)
        
        if not metadata:
            print("Erro ao buscar metadados")
            return False
        
        # 2. Criar DataFrame
        print(f"Processando últimos {MAX_PERIODS} períodos...")
        df = sidra.create_dataframe(metadata, max_periods=MAX_PERIODS)
        
        if df.empty:
            print("Nenhum dado encontrado")
            return False
        
        # 3. Salvar Parquet
        print(f"Salvando em {OUTPUT_FILE}...")
        os.makedirs('data', exist_ok=True)
        success = sidra.save_data(df, OUTPUT_FILE)
        
        if success:
            print(f"Concluído!")
            print(f"Arquivo: {OUTPUT_FILE}")
            print(f"Registros: {len(df):,}")
            print(f"Para visualizar: python view.py")
            return True
        else:
            print("Erro ao salvar arquivo")
            return False
            
    except Exception as e:
        print(f"Erro: {e}")
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
