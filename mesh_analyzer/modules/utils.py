import os
import pyvista as pv
import numpy as np
from plyfile import PlyData

def find_single_ply_file(search_path: str) -> str:
    print(f"Buscando por arquivo .ply no diretório: {search_path}")
    ply_files_found = [f for f in os.listdir(search_path) if f.lower().endswith('.ply')]

    if len(ply_files_found) == 1:
        file_path = os.path.join(search_path, ply_files_found[0])
        print(f"Arquivo encontrado: '{file_path}'")
        return file_path
    
    elif len(ply_files_found) == 0:
        print(f"AVISO: Nenhum arquivo .ply foi encontrado em '{search_path}'.")
        return None
        
    else:
        print(f"ERRO: Múltiplos arquivos .ply foram encontrados em '{search_path}'.")
        print("       Por favor, deixe apenas um arquivo .ply na pasta.")
        print("       Arquivos encontrados:", ply_files_found)
        return None

def load_ply_with_error(filepath: str):
    try:
        plydata = PlyData.read(filepath)
        mesh = pv.read(filepath)
        
        # Nomes comuns para o campo de erro
        possible_fields = ['scalar_C2M_signed_distances', 'Distance']
        
        for field in possible_fields:
            if field in plydata['vertex']._property_lookup:
                mesh['error'] = plydata['vertex'][field]
                return mesh
        
        print(f"AVISO: Nenhum campo de erro conhecido encontrado em {os.path.basename(filepath)}")
        return None
    except Exception as e:
        print(f"Erro ao ler o arquivo {filepath}: {e}")
        return None

def get_cell_errors(mesh):
    if 'error' not in mesh.point_data:
        return np.array([])
        
    cell_conn = mesh.faces.reshape(-1, 4)[:, 1:]
    point_errors = np.abs(mesh.point_data['error'])
    
    cell_errors = np.mean(point_errors[cell_conn], axis=1)
    return cell_errors