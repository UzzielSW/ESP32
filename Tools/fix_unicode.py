#!/usr/bin/env python3
"""
Script para convertir caracteres Unicode a ASCII en archivos Python
Convierte acentos, emojis y simbolos especiales a equivalentes ASCII
"""

import os
import sys
import shutil
from datetime import datetime
from pathlib import Path

# Mapa de reemplazo de caracteres Unicode a ASCII
UNICODE_TO_ASCII = {
    # Vocales acentuadas minusculas
    'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u',
    'à': 'a', 'è': 'e', 'ì': 'i', 'ò': 'o', 'ù': 'u',
    'ä': 'a', 'ë': 'e', 'ï': 'i', 'ö': 'o', 'ü': 'u',
    
    # Vocales acentuadas mayusculas
    'Á': 'A', 'É': 'E', 'Í': 'I', 'Ó': 'O', 'Ú': 'U',
    'À': 'A', 'È': 'E', 'Ì': 'I', 'Ò': 'O', 'Ù': 'U',
    'Ä': 'A', 'Ë': 'E', 'Ï': 'I', 'Ö': 'O', 'Ü': 'U',
    
    # Ñ
    'ñ': 'n', 'Ñ': 'N',
    
    # Simbolos comunes
    '°': ' deg', 'º': ' deg',
    '¿': '', '¡': '',
    '–': '-', '—': '-',
    ''': "'", ''': "'",
    '"': '"', '"': '"',
    '…': '...',
    
    # Emojis y simbolos especiales
    '✅': '[OK]', '❌': '[X]', '✓': '[OK]', '✗': '[X]',
    '⚠': '[!]', '⚡': '[!]',
    '→': '->', '←': '<-', '↔': '<->',
    
    # Caracteres de dibujo de caja (box drawing)
    '┌': '+', '┐': '+', '└': '+', '┘': '+',
    '├': '+', '┤': '+', '┬': '+', '┴': '+', '┼': '+',
    '─': '-', '│': '|',
    '═': '=', '║': '|',
    '╔': '+', '╗': '+', '╚': '+', '╝': '+',
    '╠': '+', '╣': '+', '╦': '+', '╩': '+', '╬': '+',
    
    # Fracciones
    '½': '1/2', '¼': '1/4', '¾': '3/4',
    
    # Matematicos
    '×': 'x', '÷': '/', '±': '+/-',
    
    # Monedas
    '€': 'EUR', '£': 'GBP', '¥': 'YEN',
}

def replace_unicode(text):
    """Reemplaza caracteres Unicode por equivalentes ASCII"""
    result = text
    # Primero aplicar reemplazos conocidos
    for unicode_char, ascii_replacement in UNICODE_TO_ASCII.items():
        result = result.replace(unicode_char, ascii_replacement)
    
    # Eliminar cualquier caracter Unicode restante
    cleaned = []
    for char in result:
        if ord(char) <= 127:
            cleaned.append(char)
        else:
            # Manejar casos especiales
            if ord(char) == 0xFE0F:  # Emoji modifier - ignorar
                continue
            elif ord(char) >= 0x1F000:  # Emojis
                cleaned.append('[?]')
            elif ord(char) == 0x03A9:  # Omega (Ohm)
                cleaned.append('Ohm')
            else:
                cleaned.append('?')  # Otros caracteres desconocidos
    
    return ''.join(cleaned)

def has_non_ascii(text):
    """Verifica si el texto contiene caracteres no-ASCII"""
    return any(ord(char) > 127 for char in text)

def process_file(file_path, backup=True, dry_run=False, backup_dir=None):
    """
    Procesa un archivo reemplazando caracteres Unicode
    
    Args:
        file_path: Ruta del archivo a procesar
        backup: Si True, crea respaldo del archivo original
        dry_run: Si True, solo muestra cambios sin aplicarlos
        backup_dir: Directorio donde guardar los backups (default: .backups_temp/)
    
    Returns:
        Tuple (modificado, num_cambios)
    """
    try:
        # Leer archivo
        with open(file_path, 'r', encoding='utf-8') as f:
            original_content = f.read()
        
        # Si no hay caracteres no-ASCII, saltar
        if not has_non_ascii(original_content):
            return False, 0
        
        # Aplicar reemplazos
        new_content = replace_unicode(original_content)
        
        # Contar cambios
        num_cambios = sum(1 for a, b in zip(original_content, new_content) if a != b)
        if len(original_content) != len(new_content):
            num_cambios += abs(len(original_content) - len(new_content))
        
        if dry_run:
            return True, num_cambios
        
        # Crear backup si se solicita
        if backup and backup_dir:
            # Crear directorio de backup si no existe
            os.makedirs(backup_dir, exist_ok=True)
            
            # Mantener estructura de directorios relativa
            file_path_obj = Path(file_path)
            backup_name = file_path_obj.stem + '_' + datetime.now().strftime('%Y%m%d_%H%M%S') + file_path_obj.suffix
            backup_path = os.path.join(backup_dir, backup_name)
            
            shutil.copy2(file_path, backup_path)
        
        # Escribir archivo modificado
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        return True, num_cambios
        
    except Exception as e:
        print(f"ERROR procesando {file_path}: {e}")
        return False, 0

def main():
    """Función principal"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Convierte caracteres Unicode a ASCII en archivos Python'
    )
    parser.add_argument('path', nargs='?', default='.', 
                       help='Directorio o archivo a procesar (default: directorio actual)')
    parser.add_argument('--no-backup', action='store_true',
                       help='No crear archivos de respaldo')
    parser.add_argument('--dry-run', action='store_true',
                       help='Solo mostrar cambios sin aplicarlos')
    parser.add_argument('--backup-dir', default='.backups_temp',
                       help='Directorio para backups (default: .backups_temp/)')
    
    args = parser.parse_args()
    
    base_path = args.path
    backup = not args.no_backup
    dry_run = args.dry_run
    backup_dir = args.backup_dir if backup else None
    
    if dry_run:
        print("MODO DRY-RUN: Solo se mostraran los cambios, no se modificaran archivos\n")
    
    # Obtener lista de archivos
    files_to_process = []
    if os.path.isfile(base_path):
        if base_path.endswith('.py'):
            files_to_process.append(base_path)
    elif os.path.isdir(base_path):
        for root, dirs, files in os.walk(base_path):
            for file in files:
                # Excluir el propio script y archivos backup
                if file.endswith('.py') and file != 'fix_unicode.py' and '.backup_' not in file:
                    files_to_process.append(os.path.join(root, file))
    else:
        print(f"ERROR: '{base_path}' no es un archivo o directorio valido")
        return 1
    
    if not files_to_process:
        print("No se encontraron archivos Python para procesar")
        return 0
    
    print(f"Procesando {len(files_to_process)} archivos Python...\n")
    print("=" * 80)
    
    # Procesar archivos
    total_modificados = 0
    total_cambios = 0
    
    for file_path in files_to_process:
        rel_path = os.path.relpath(file_path, base_path if os.path.isdir(base_path) else os.path.dirname(base_path))
        modificado, num_cambios = process_file(file_path, backup=backup, dry_run=dry_run, backup_dir=backup_dir)
        
        if modificado:
            total_modificados += 1
            total_cambios += num_cambios
            status = "[DRY-RUN]" if dry_run else "[MODIFICADO]"
            print(f"{status} {rel_path}: {num_cambios} caracteres reemplazados")
    
    # Resumen
    print("=" * 80)
    print(f"\nResumen:")
    print(f"  Archivos procesados: {len(files_to_process)}")
    print(f"  Archivos modificados: {total_modificados}")
    print(f"  Total de cambios: {total_cambios}")
    
    if not dry_run and backup and total_modificados > 0:
        print(f"\n  Backups guardados en: {backup_dir}/")
        print(f"  Nota: Esta carpeta esta en .gitignore y no se incluira en commits")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
