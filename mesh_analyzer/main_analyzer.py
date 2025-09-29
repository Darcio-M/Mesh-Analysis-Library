import os
from .modules.error_calculator import calculate_errors
from .modules.report_generator import generate_reports
from .modules.threshold_analyzer import analyze_and_visualize
from .modules.utils import find_single_ply_file

def run_error_calculation(config: dict):
    print("ETAPA 1: CÁLCULO DE ERRO\n" + "="*50)
    original_mesh_path = find_single_ply_file(config['SEARCH_PATH_ORIGINAL'])
    if not original_mesh_path:
        print("Processo interrompido: Malha original não encontrada.")
        return

    calculate_errors(
        original_mesh_path=original_mesh_path,
        adaptive_dir=config['ADAPTIVE_INPUT_DIR'],
        uniform_dir=config['UNIFORM_INPUT_DIR'],
        output_dir_adaptive=config['ADAPTIVE_ERROR_DIR'],
        output_dir_uniform=config['UNIFORM_ERROR_DIR'],
        results_dir=config['RESULTS_DIR']
    )
    print("="*50 + "\nFIM DA ETAPA 1\n")

def run_statistical_analysis(config: dict):
    print("ETAPA 2: ANÁLISE ESTATÍSTICA\n" + "="*50)
    generate_reports(
        dir_adaptive_errors=config['ADAPTIVE_ERROR_DIR'],
        dir_uniform_errors=config['UNIFORM_ERROR_DIR'],
        output_dir=config['RESULTS_DIR']
    )
    print("="*50 + "\nFIM DA ETAPA 2\n")

def run_threshold_analysis(config: dict):
    print("ETAPA 3: ANÁLISE VISUAL POR LIMIAR\n" + "="*50)
    analyze_and_visualize(
        dir_adaptive_errors=config['ADAPTIVE_ERROR_DIR'],
        dir_uniform_errors=config['UNIFORM_ERROR_DIR'],
        output_dir=config['RESULTS_DIR'],
        target_percentage=config['TARGET_WORST_PERCENTAGE']
    )
    print("="*50 + "\nFIM DA ETAPA 3\n")


def run_full_analysis(config: dict):
    print("INICIANDO PIPELINE DE ANÁLISE COMPLETA")
    run_error_calculation(config)
    run_statistical_analysis(config)
    run_threshold_analysis(config)
    print("PIPELINE DE ANÁLISE COMPLETA CONCLUÍDO!")