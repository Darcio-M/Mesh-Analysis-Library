import os
import mesh_analyzer.main_analyzer as analyzer

SEARCH_PATH_ORIGINAL = '.'

# Pastas de entrada com as malhas simplificadas (LODs)
ADAPTIVE_INPUT_DIR = 'adapt'
UNIFORM_INPUT_DIR = 'uniforme'

# Pastas de saída onde as malhas com erro calculado serão salvas
ADAPTIVE_ERROR_DIR = 'output_adaptativa'
UNIFORM_ERROR_DIR = 'output_uniforme'

# Pasta final onde todos os relatórios e gráficos serão salvos
RESULTS_DIR = 'results_analysis'

# Percentual dos piores polígonos a serem destacados na análise de limiar
TARGET_WORST_PERCENTAGE = 10.0

# Empacota todas as configurações em um único dicionário para facilitar o uso
config = {
    "SEARCH_PATH_ORIGINAL": SEARCH_PATH_ORIGINAL,
    "ADAPTIVE_INPUT_DIR": ADAPTIVE_INPUT_DIR,
    "UNIFORM_INPUT_DIR": UNIFORM_INPUT_DIR,
    "ADAPTIVE_ERROR_DIR": ADAPTIVE_ERROR_DIR,
    "UNIFORM_ERROR_DIR": UNIFORM_ERROR_DIR,
    "RESULTS_DIR": RESULTS_DIR,
    "TARGET_WORST_PERCENTAGE": TARGET_WORST_PERCENTAGE,
}

if __name__ == '__main__':
    # 1. Para executar todo o processo de uma vez:
    analyzer.run_full_analysis(config)

    # 2. Para executar apenas o cálculo de erro (Etapa 1):
    # analyzer.run_error_calculation(config)

    # 3. Para executar apenas a geração de relatórios estatísticos (Etapa 2):
    # (Requer que a Etapa 1 já tenha sido executada)
    # analyzer.run_statistical_analysis(config)
    
    # 4. Para executar apenas a análise visual por limiar (Etapa 3):
    # (Requer que a Etapa 1 já tenha sido executada)
    # analyzer.run_threshold_analysis(config)```

