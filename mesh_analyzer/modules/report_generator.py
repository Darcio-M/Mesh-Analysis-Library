import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from datetime import datetime
from pathlib import Path
import os
from .utils import load_ply_with_error # Importa da nossa biblioteca

def _calculate_statistics(errors_signed):
    if errors_signed is None: return None
    errors_abs = np.abs(errors_signed)
    return {
        "Erro Médio Absoluto (MAE)": np.mean(errors_abs),
        "Desvio Padrão (Sigma)": np.std(errors_signed),
        "Erro Máximo": np.max(errors_abs),
        "Mediana do Erro Absoluto": np.median(errors_abs),
        "Percentil 95 do Erro Absoluto": np.percentile(errors_abs, 95),
        "Média com Sinal (Bias)": np.mean(errors_signed)
    }

def _save_stats_report(stats_adapt, stats_unif, output_path, base_name):
    filepath = Path(output_path) / f"relatorio_stats_{base_name}.txt"
    with open(filepath, 'w') as f:
        f.write(f"Relatório de Análise Estatística para: {base_name}\n" + "="*50 + "\n\n")
        f.write("--- Decimação Adaptativa ---\n")
        if stats_adapt:
            for key, value in stats_adapt.items(): f.write(f"{key:<35}: {value:.8f}\n")
        f.write("\n\n--- Decimação Uniforme ---\n")
        if stats_unif:
            for key, value in stats_unif.items(): f.write(f"{key:<35}: {value:.8f}\n")
    print(f"Relatório de estatísticas salvo em '{filepath}'")

def _plot_and_save_distributions(err_adapt, err_unif, out_path, base_name):
    fig, axes = plt.subplots(1, 2, figsize=(15, 7), sharey=True)
    fig.suptitle(f'Distribuição de Erro - {base_name}', fontsize=16)

    sns.histplot(np.abs(err_adapt), bins=100, kde=True, ax=axes[0], color='royalblue')
    axes[0].set_title('Adaptativa'); axes[0].set_xlabel('Erro Absoluto')
    
    sns.histplot(np.abs(err_unif), bins=100, kde=True, ax=axes[1], color='orangered')
    axes[1].set_title('Uniforme'); axes[1].set_xlabel('Erro Absoluto')
    
    filepath = Path(out_path) / f"grafico_distribuicao_{base_name}.png"
    plt.savefig(filepath, dpi=150)
    plt.close(fig)
    print(f"Gráfico de distribuição salvo em '{filepath}'")

def generate_reports(dir_adaptive_errors, dir_uniform_errors, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    files_adaptive = sorted(Path(dir_adaptive_errors).glob('*_com_erro.ply'))
    files_uniform = sorted(Path(dir_uniform_errors).glob('*_com_erro.ply'))

    if not files_adaptive or not files_uniform:
        print("Erro: Não foram encontrados arquivos de entrada com erro calculado.")
        return

    num_pairs = min(len(files_adaptive), len(files_uniform))
    print(f"\n--- Iniciando Geração de Relatórios para {num_pairs} Pares ---")

    for i in range(num_pairs):
        path_adapt = files_adaptive[i]
        path_unif = files_uniform[i]
        base_name = path_adapt.stem.replace('_com_erro', '')
        
        print(f"\nAnalisando par: {base_name}")
        
        mesh_adapt = load_ply_with_error(str(path_adapt))
        mesh_unif = load_ply_with_error(str(path_unif))

        if mesh_adapt is not None and mesh_unif is not None:
            stats_adapt = _calculate_statistics(mesh_adapt['error'])
            stats_unif = _calculate_statistics(mesh_unif['error'])
            
            _save_stats_report(stats_adapt, stats_unif, output_dir, base_name)
            _plot_and_save_distributions(mesh_adapt['error'], mesh_unif['error'], output_dir, base_name)
            
    print("\n--- Fim da Geração de Relatórios ---")