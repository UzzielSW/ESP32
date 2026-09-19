# fix_unicode.py - Conversor Unicode a ASCII

Script para convertir caracteres Unicode (acentos, emojis, simbolos) a ASCII puro en archivos Python.

## Uso

### Basico
```bash
# Procesar todos los archivos .py en el directorio actual
python fix_unicode.py

# Procesar un archivo especifico
python fix_unicode.py archivo.py

# Procesar un directorio especifico
python fix_unicode.py ./Talleres/
```

### Opciones

```bash
# Modo dry-run (solo muestra cambios sin aplicarlos)
python fix_unicode.py --dry-run

# Sin crear backups
python fix_unicode.py --no-backup

# Especificar directorio de backups personalizado
python fix_unicode.py --backup-dir ./mis_backups/
```

## Caracteristicas

### Conversiones automaticas
- **Acentos**: a, e, i, o, u, n (a, e, i, o, u, n)
- **Simbolo de grados**: deg -> deg
- **Emojis**: Diversos emojis -> [OK], [X], [?]
- **Caracteres de dibujo**: (caja) -> +, -, |, =
- **Simbolo Omega**: Ohm -> Ohm
- **Signos de interrogacion invertidos**: (eliminados)

### Backups automaticos
- Los backups se guardan en `.backups_temp/` por defecto
- Esta carpeta esta en `.gitignore` (no se incluye en commits)
- Formato: `archivo_YYYYMMDD_HHMMSS.py`

### Auto-exclusion
- El script se excluye automaticamente de los archivos a procesar
- No se modifica a si mismo

## Ejemplos

### Antes
```python
# Comentario con acentos: funcion, codigo, nino
temperatura = 25  # Grados celsius: 25degC
mensaje = "Hola! Como estas?"
emoji = "Resultado: [OK]"
```

### Despues
```python
# Comentario con acentos: funcion, codigo, nino
temperatura = 25  # Grados celsius: 25 degC
mensaje = "Hola! Como estas?"
emoji = "Resultado: [OK]"
```

## Archivos ignorados

El script NO procesara:
- `fix_unicode.py` (el mismo script)
- Archivos en `.backups_temp/`
- Archivos `.backup_*`

## Restaurar desde backup

Si necesitas restaurar un archivo:

```bash
# Copiar desde el backup
cp .backups_temp/archivo_20231218_160000.py ./archivo.py
```

## Notas

- Todos los archivos se procesan con codificacion UTF-8
- Los backups preservan las fechas y permisos del archivo original
- El script es seguro de ejecutar multiples veces (no hace cambios si ya esta en ASCII)
