import unittest
from unittest.mock import patch, Mock
import pandas as pd
import sys
import os

# Adicionar o diretório pai ao path para importar src
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.simple_sidra import SidraAPI, DataViewer


class TestSidraAPI(unittest.TestCase):
    
    def setUp(self):
        """Configurar cada teste"""
        self.api = SidraAPI()
        self.viewer = DataViewer()
    
    def test_init(self):
        """Testar inicialização da classe"""
        self.assertIsInstance(self.api, SidraAPI)
        self.assertTrue(hasattr(self.api, 'base_url'))
        self.assertTrue(hasattr(self.api, 'session'))
    
    @patch('src.simple_sidra.requests.Session.get')
    def test_fetch_table_metadata_success(self, mock_get):
        """Testar busca de metadados com sucesso"""
        # Mock da resposta
        mock_response = Mock()
        mock_response.json.return_value = {
            'Id': 1737,
            'Nome': 'IPCA Test',
            'Fonte': 'IBGE',
            'Periodos': {'Periodos': [{'Nome': 'jul 2025', 'Id': 1, 'Codigo': 202507, 'Disponivel': True}]},
            'Variaveis': [{'Nome': 'IPCA - Número-índice', 'Id': 2266}]
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        result = self.api.fetch_table_metadata(1737)
        
        self.assertIsNotNone(result)
        self.assertEqual(result['Id'], 1737)
        mock_get.assert_called_once()
    
    def test_extract_summary(self):
        """Testar extração de resumo"""
        metadata = {
            'Id': 1737,
            'Nome': 'IPCA Test',
            'Fonte': 'IBGE',
            'Periodos': {'Periodos': [{'Nome': 'jul 2025'}]},
            'Variaveis': [{'Nome': 'IPCA'}],
            'Territorios': {'Territorios': [{'Nome': 'Brasil'}]},
            'DataAtualizacao': '2025-08-12'
        }
        
        summary = self.api.extract_summary(metadata)
        
        self.assertEqual(summary['id'], 1737)
        self.assertEqual(summary['nome'], 'IPCA Test')
        self.assertEqual(summary['total_periodos'], 1)
        self.assertEqual(summary['total_variaveis'], 1)
    
    def test_create_dataframe(self):
        """Testar criação de DataFrame"""
        metadata = {
            'Periodos': {
                'Periodos': [
                    {'Nome': 'jul 2025', 'Id': 1, 'Codigo': 202507, 'Disponivel': True}
                ]
            },
            'Variaveis': [
                {'Nome': 'IPCA - Número-índice', 'Id': 2266}
            ]
        }
        
        df = self.api.create_dataframe(metadata)
        
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 1)  # 1 período × 1 variável
        self.assertIn('periodo_nome', df.columns)
        self.assertIn('variavel_nome', df.columns)
    
    def test_dataviewer_init(self):
        """Testar inicialização do DataViewer"""
        self.assertIsInstance(self.viewer, DataViewer)
        self.assertTrue(hasattr(self.viewer, 'separator'))
    
    def test_dataviewer_summary(self):
        """Testar exibição de resumo (não irá falhar, apenas testa se executa)"""
        summary = {
            'id': 1737,
            'nome': 'Test',
            'fonte': 'IBGE',
            'total_periodos': 10,
            'total_variaveis': 5
        }
        
        # Testar se não gera exceção
        try:
            self.viewer.print_summary(summary)
            success = True
        except Exception:
            success = False
        
        self.assertTrue(success)


if __name__ == '__main__':
    unittest.main()
