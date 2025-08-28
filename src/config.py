"""
Configurações da aplicação
"""
import os
from typing import Optional

class Config:
    """Classe de configuração"""
    
    # API SIDRA / Aqui eu quebrei o link original pois tive que processar a api com meus tratamentos https://sidra.ibge.gov.br/Ajax/Json/Tabela/1/1737?versao=-1

    SIDRA_BASE_URL: str = os.getenv(
        'SIDRA_BASE_URL', 
        'https://sidra.ibge.gov.br/Ajax/Json/Tabela'
    )
    
    # Timeout para requisições (segundos)
    REQUEST_TIMEOUT: int = int(os.getenv('REQUEST_TIMEOUT', '30'))
    
    # Diretório de dados
    DATA_DIR: str = os.getenv('DATA_DIR', 'data')
    
    # Compressão padrão para Parquet
    DEFAULT_COMPRESSION: str = os.getenv('DEFAULT_COMPRESSION', 'snappy')
    
    # Nível de log
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')


# Instância global de configuração
config = Config()
