# mesh_analyzer/modules/threshold_analyzer.py

import os
import pyvista as pv
import numpy as np
from pathlib import Path
from datetime import datetime
from .utils import load_ply_with_error, get_cell_errors

def _calculate_threshold(mesh_adapt, mesh_unif, target_percentage):
    cell_errors_adapt = get_cell_errors(mesh_adapt)
    cell_errors_unif = get_cell_errors(mesh_unif)

    if cell_errors_adapt.size == 0 or cell_errors_unif.size == 0: return None

    percentile_to_find = 100 - target_percentage
    threshold_adapt = np.percentile(cell_errors_adapt, percentile_to_find)
    threshold_unif = np.percentile(cell_errors_unif, percentile_to_find)
    
    return (threshold_adapt + threshold_unif) / 2

def _save_analysis_report(results, output_path, base_name):
    filepath = Path(output_path) / f"relatorio_analise_limiar_{base_name}.txt"
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(f"Relatório de Análise de Limiar para: {base_name}\n" + "="*60 + "\n\n")
        f.write(f"Limiar de Erro Usado: {results['threshold_used']:.8f}\n\n")
        f.write("--- Malha Adaptativa ---\n")
        f.write(f"Polígonos com Erro >= Limiar: {results['adapt_high_error_cells']}/{results['adapt_total_cells']} ({results['adapt_percent_captured']:.2f}%)\n\n")
        f.write("--- Malha Uniforme ---\n")
        f.write(f"Polígonos com Erro >= Limiar: {results['unif_high_error_cells']}/{results['unif_total_cells']} ({results['unif_percent_captured']:.2f}%)\n\n")
    print(f"Relatório de análise de limiar salvo em '{filepath}'")

def analyze_and_visualize(dir_adaptive_errors, dir_uniform_errors, output_dir, target_percentage):
    os.makedirs(output_dir, exist_ok=True)
    files_adaptive = sorted(Path(dir_adaptive_errors).glob('*_com_erro.ply'))
    files_uniform = sorted(Path(dir_uniform_errors).glob('*_com_erro.ply'))

    if not files_adaptive or not files_uniform:
        print("Erro: Arquivos de entrada com erro calculado não encontrados para análise de limiar.")
        return

    num_pairs = min(len(files_adaptive), len(files_uniform))
    print(f"\n--- Iniciando Análise de Limiar para {num_pairs} Pares ---")
    
    saved_camera_position = None

    for i in range(num_pairs):
        path_adapt = files_adaptive[i]
        path_unif = files_uniform[i]
        base_name = path_adapt.stem.replace('_com_erro', '')
        print(f"\nAnalisando par: {base_name}")
        
        mesh_adapt = load_ply_with_error(str(path_adapt))
        mesh_unif = load_ply_with_error(str(path_unif))

        if not mesh_adapt or not mesh_unif: continue

        threshold = _calculate_threshold(mesh_adapt, mesh_unif, target_percentage)
        if threshold is None:
            print("AVISO: Falha ao calcular o limiar. Pulando.")
            continue
        print(f"Limiar de erro calculado: {threshold:.8f}")

        mesh_adapt.cell_data['cell_error'] = get_cell_errors(mesh_adapt)
        mesh_unif.cell_data['cell_error'] = get_cell_errors(mesh_unif)
        
        # Análise quantitativa
        high_error_cells_adapt = np.sum(mesh_adapt.cell_data['cell_error'] >= threshold)
        high_error_cells_unif = np.sum(mesh_unif.cell_data['cell_error'] >= threshold)
        
        results = {
            "threshold_used": threshold,
            "adapt_total_cells": mesh_adapt.n_cells, "adapt_high_error_cells": high_error_cells_adapt,
            "adapt_percent_captured": (high_error_cells_adapt / mesh_adapt.n_cells) * 100,
            "unif_total_cells": mesh_unif.n_cells, "unif_high_error_cells": high_error_cells_unif,
            "unif_percent_captured": (high_error_cells_unif / mesh_unif.n_cells) * 100,
        }
        _save_analysis_report(results, output_dir, base_name)
        
        # Visualização
        high_error_part_adapt = mesh_adapt.threshold(threshold, scalars='cell_error')
        high_error_part_unif = mesh_unif.threshold(threshold, scalars='cell_error')
        screenshot_path = Path(output_dir) / f"imagem_analise_limiar_{base_name}.png"

        if saved_camera_position is None:
            print("\n--- AÇÃO NECESSÁRIA: POSICIONE A CÂMERA ---")
            print("1. Posicione a câmera no ângulo desejado na janela interativa.")
            print("2. Pressione a tecla 'q' ou feche a janela para salvar a posição e continuar.")
            plotter = pv.Plotter(shape=(1, 2))
            plotter.subplot(0, 0); plotter.add_text("Adaptativa", font_size=12)
            plotter.add_mesh(mesh_adapt, style='wireframe', color='gray', opacity=0.1)
            plotter.add_mesh(high_error_part_adapt, color='red')
            plotter.subplot(0, 1); plotter.add_text("Uniforme", font_size=12)
            plotter.add_mesh(mesh_unif, style='wireframe', color='gray', opacity=0.1)
            plotter.add_mesh(high_error_part_unif, color='red')
            plotter.link_views()
            saved_camera_position = plotter.show(return_cpos=True)
            print(f"Posição da câmera salva: {saved_camera_position}")

        print("Gerando imagem com a câmera definida...")
        plotter_bg = pv.Plotter(off_screen=True, shape=(1, 2), window_size=[1600, 800])
        plotter_bg.subplot(0, 0); plotter_bg.add_text("Adaptativa", font_size=12)
        plotter_bg.add_mesh(mesh_adapt, style='wireframe', color='gray', opacity=0.1)
        plotter_bg.add_mesh(high_error_part_adapt, color='red')
        plotter_bg.subplot(0, 1); plotter_bg.add_text("Uniforme", font_size=12)
        plotter_bg.add_mesh(mesh_unif, style='wireframe', color='gray', opacity=0.1)
        plotter_bg.add_mesh(high_error_part_unif, color='red')
        plotter_bg.link_views()
        plotter_bg.camera_position = saved_camera_position
        plotter_bg.screenshot(screenshot_path)
        plotter_bg.close()
        print(f"Imagem salva em: '{screenshot_path}'")
        
    print("\n--- Fim da Análise de Limiar ---")