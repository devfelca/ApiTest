"""
Visualizador Interativo de Dados SIDRA aqui é basicamente uma view 
Usei apenas vários if para extrair o parquet devido o tempo, gostaria de trabalhar mais a exibição
ou alguma tela.
"""
import os
import pandas as pd
from src.simple_sidra import SidraAPI, DataViewer


class InteractiveViewer:
    """
    Visualizador interativo de dados do Parquet
    """
    
    def __init__(self):
        self.viewer = DataViewer()
        self.sidra = SidraAPI()
        self.df = None
        self.data_file = 'data/ipca_sidra.parquet'
    
    def load_data(self):
        """Carrega dados do arquivo Parquet"""
        if not os.path.exists(self.data_file):
            print("❌ Arquivo de dados não encontrado!")
            print("💡 Execute primeiro: python main.py")
            return False
        
        try:
            self.df = pd.read_parquet(self.data_file)
            print(f"✅ Dados carregados: {len(self.df):,} registros")
            return True
        except Exception as e:
            print(f"❌ Erro ao carregar dados: {e}")
            return False
    
    def show_menu(self):
        """Exibe menu interativo"""
        print("\n" + "="*50) # pode aumentar o numero de exibição
        print("MENU INTERATIVO - DADOS SIDRA")
        print("="*50)
        print("1. Análise completa")
        print("2. Resumo da tabela") 
        print("3. Informações do dataset")
        print("4. Primeiras linhas")
        print("5. Análise de colunas")
        print("6. Lista de variáveis")
        print("7. Períodos disponíveis")
        print("8. Recarregar dados")
        print("0. Sair")
        print("="*50)
    
    def get_summary(self):
        """Cria resumo simulado dos dados"""
        if self.df is None or self.df.empty:
            return {}
        
        # Extrair informações do DataFrame, o pandas é muito bom de trablhar os frames, bem simples e fácil
        periodos_unicos = self.df['periodo_nome'].nunique() if 'periodo_nome' in self.df.columns else 0
        variaveis_unicas = self.df['variavel_nome'].nunique() if 'variavel_nome' in self.df.columns else 0
        ultimo_periodo = self.df['periodo_nome'].iloc[0] if 'periodo_nome' in self.df.columns and len(self.df) > 0 else 'N/A'
        
        return {
            'id': 1737,
            'nome': 'IPCA - Série histórica com número-índice, variação mensal e variações acumuladas',
            'fonte': 'IBGE - Índice Nacional de Preços ao Consumidor Amplo',
            'total_periodos': periodos_unicos,
            'total_variaveis': variaveis_unicas,
            'total_territorios': 1,
            'ultimo_periodo': ultimo_periodo,
            'data_atualizacao': '2025-08-12T09:00:00'
        }
    
    def run_interactive(self):
        """Executa visualização interativa"""
        print("Visualizador Interativo de Dados SIDRA")
        print("="*45)
        
        # Carregar dados
        if not self.load_data():
            return
        
        while True:
            self.show_menu()
            
            try:
                choice = input("\nEscolha uma opção: ").strip()
                
                if choice == '0':
                    print("Até logo!")
                    break
                elif choice == '1':
                    print("\nANÁLISE COMPLETA")
                    summary = self.get_summary()
                    self.viewer.display_full_analysis(self.df, summary)
                elif choice == '2':
                    print("\nRESUMO DA TABELA")
                    summary = self.get_summary()
                    self.viewer.print_summary(summary)
                elif choice == '3':
                    print("\nINFORMAÇÕES DO DATASET")
                    self.viewer.print_dataframe_info(self.df)
                elif choice == '4':
                    print("\nPRIMEIRAS LINHAS")
                    n_rows = input("Quantas linhas exibir? (padrão 5): ").strip()
                    n_rows = int(n_rows) if n_rows.isdigit() else 5
                    self.viewer.print_sample_data(self.df, n_rows)
                elif choice == '5':
                    print("\nANÁLISE DE COLUNAS")
                    self.viewer.print_column_analysis(self.df)
                elif choice == '6':
                    print("\nLISTA DE VARIÁVEIS")
                    self.viewer.print_variables_summary(self.df)
                elif choice == '7':
                    print("\nPERÍODOS DISPONÍVEIS")
                    limit = input("Quantos períodos exibir? (padrão 10): ").strip()
                    limit = int(limit) if limit.isdigit() else 10
                    self.viewer.print_periods_summary(self.df, limit)
                elif choice == '8':
                    print("\nRECARREGANDO DADOS...")
                    self.load_data()
                else:
                    print("Opção inválida! Tente novamente.")
                
                # Pausa para o usuário ler
                input("\nPressione Enter para continuar...")
                
            except KeyboardInterrupt:
                print("\n\n👋 Saindo...")
                break
            except Exception as e:
                print(f"Erro: {e}")
                input("\nPressione Enter para continuar...")


def main():
    """
    Função principal do visualizador
    """
    try:
        viewer = InteractiveViewer()
        viewer.run_interactive()
    except Exception as e:
        print(f" Erro inesperado: {e}")


if __name__ == "__main__":
    main()
