import os
import sys
import subprocess
import serial.tools.list_ports

def get_esp32_port():
    ports = list(serial.tools.list_ports.comports())
    esp32_port = None

    # Mostrar puertos disponibles
    print("\nPuertos disponibles:")
    for i, port in enumerate(ports, 1):
        print(f"{i}. {port.device} - {port.description}")

    if not ports:
        print("No se encontraron puertos COM disponibles.")
        return None

    choice = input("\nSeleccione el numero del puerto ESP32 (o presione Enter para usar el primero): ")

    if choice.strip() == "":
        esp32_port = ports[0].device
    else:
        try:
            index = int(choice) - 1
            if 0 <= index < len(ports):
                esp32_port = ports[index].device
            else:
                print("Seleccion invalida. Usando el primer puerto.")
                esp32_port = ports[0].device
        except ValueError:
            print("Entrada invalida. Usando el primer puerto.")
            esp32_port = ports[0].device

    return esp32_port

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_menu():
    clear_screen()
    print("\n=== ESP32 Management Menu ===")
    print("1. Upload main.py to ESP32")
    print("2. Run main.py on ESP32")
    print("3. List files on ESP32")
    print("4. View content of main.py on ESP32")
    print("5. Reset firmware (erase and flash)")
    print("6. Open REPL (mpremote repl)")
    print("7. Subir archivo al ESP32")
    print("8. Eliminar archivo del ESP32")
    print("9. Exit")
    print("============================")

def upload_main(port):
    os.system(f"mpremote connect {port} fs cp main.py :main.py")
    input("\nPress Enter to continue...")

def run_main(port):
    print("\nEjecutando main.py... Presione Ctrl+C para detener y volver al menu")
    os.system(f"mpremote connect {port} run main.py")
    input("\nPresione Enter para continuar...")

def list_files(port):
    os.system(f"mpremote connect {port} fs ls")
    input("\nPress Enter to continue...")

def view_main_content(port):
    os.system(f"mpremote connect {port} fs cat main.py")
    input("\nPress Enter to continue...")

def reset_firmware(port):
    firmware_file = "ESP32_GENERIC-20250809-v1.26.0.bin"

    if not os.path.exists(firmware_file):
        print(f"\nError: No se encontro el archivo de firmware: {firmware_file}")
        print("Asegurese de que el archivo este en el directorio actual.")
        input("\nPresione Enter para continuar...")
        return

    print(f"\n ADVERTENCIA: Esto borrara toda la flash del ESP32 en el puerto {port}")
    print("Y escribira un nuevo firmware. Esta operacion es IRREVERSIBLE.")
    confirm = input("\nEsta seguro de que desea continuar? (escriba 'si' para confirmar): ")

    if confirm.lower() != 'si':
        print("Operacion cancelada.")
        input("\nPresione Enter para continuar...")
        return

    print(f"\nBorrando flash del ESP32 en {port}...")
    os.system(f"esptool --chip esp32 --port {port} erase-flash")

    print(f"\nEscribiendo nuevo firmware en {port}...")
    os.system(f"esptool --port {port} --baud 460800 write-flash 0x1000 {firmware_file}")

    print("\nFirmware reseteado exitosamente!")
    input("\nPresione Enter para continuar...")

def repl(port):
    print("\nAbriendo REPL... Presione Ctrl+] para salir y volver al menu")
    os.system(f"mpremote connect {port} repl")
    input("\nPresione Enter para continuar...")

def upload_file(port):
    """Sube un archivo del directorio actual al ESP32 de forma segura"""
    # Obtener lista de archivos en el directorio actual (solo archivos, no directorios)
    current_dir = os.getcwd()
    files = [f for f in os.listdir(current_dir) if os.path.isfile(os.path.join(current_dir, f))]

    if not files:
        print("\nNo se encontraron archivos en el directorio actual.")
        input("\nPresione Enter para continuar...")
        return

    # Mostrar archivos disponibles
    print("\nArchivos disponibles en el directorio actual:")
    for i, file in enumerate(files, 1):
        file_size = os.path.getsize(os.path.join(current_dir, file))
        print(f"{i}. {file} ({file_size} bytes)")

    # Solicitar seleccion de archivo
    try:
        choice = input(f"\nSeleccione el numero del archivo a subir (1-{len(files)}) o 'c' para cancelar: ").strip()

        if choice.lower() == 'c':
            print("Operacion cancelada.")
            input("\nPresione Enter para continuar...")
            return

        index = int(choice) - 1
        if not (0 <= index < len(files)):
            print("Seleccion invalida.")
            input("\nPresione Enter para continuar...")
            return

        selected_file = files[index]
        file_path = os.path.join(current_dir, selected_file)

        # Confirmacion de seguridad
        print(f"\nArchivo seleccionado: {selected_file}")
        print(f"Tamano: {os.path.getsize(file_path)} bytes")
        print(f"Destino en ESP32: :{selected_file}")
        confirm = input("\nDesea continuar con la subida? (escriba 'si' para confirmar): ")

        if confirm.lower() != 'si':
            print("Operacion cancelada.")
            input("\nPresione Enter para continuar...")
            return

        # Subir archivo
        print(f"\nSubiendo {selected_file} al ESP32...")
        result = os.system(f"mpremote connect {port} fs cp {selected_file} :{selected_file}")

        if result == 0:
            print(f"\nArchivo {selected_file} subido exitosamente al ESP32!")
        else:
            print(f"\nError al subir el archivo {selected_file}. Verifique la conexion con el ESP32.")

    except ValueError:
        print("Entrada invalida. Por favor ingrese un numero.")
    except Exception as e:
        print(f"\nError inesperado: {e}")

    input("\nPresione Enter para continuar...")

def delete_file(port):
    """Elimina un archivo del ESP32 de forma segura"""
    try:
        # Obtener lista de archivos del ESP32
        print("\nObteniendo lista de archivos del ESP32...")
        files = []

        # Método 1: Intentar usar un script Python temporal
        temp_script = "list_files_temp.py"
        script_created = False

        try:
            # Crear un script temporal que liste los archivos
            with open(temp_script, 'w', encoding='utf-8') as f:
                f.write("import os\n")
                f.write("files = [f for f in os.listdir('.') if os.path.isfile(f)]\n")
                f.write("for f in sorted(files):\n")
                f.write("    print(f)\n")
            script_created = True

            # Subir el script temporal al ESP32
            upload_result = subprocess.run(
                ['mpremote', 'connect', port, 'fs', 'cp', temp_script, f':{temp_script}'],
                capture_output=True,
                text=True,
                timeout=10
            )

            if upload_result.returncode == 0:
                # Ejecutar el script y capturar la salida
                result = subprocess.run(
                    ['mpremote', 'connect', port, 'run', temp_script],
                    capture_output=True,
                    text=True,
                    encoding='utf-8',
                    errors='ignore',
                    timeout=10
                )

                # Eliminar el script temporal del ESP32
                subprocess.run(
                    ['mpremote', 'connect', port, 'fs', 'rm', f':{temp_script}'],
                    capture_output=True,
                    check=False
                )

                if result.returncode == 0 and result.stdout.strip():
                    # Parsear salida (solo nombres de archivos, uno por línea)
                    output_lines = result.stdout.strip().split('\n')
                    for line in output_lines:
                        line = line.strip()
                        # Filtrar líneas vacías, mensajes de error, y salidas del sistema
                        if (line and
                            not line.startswith('Traceback') and
                            not line.startswith('File') and
                            'Error' not in line and
                            not line.startswith('<') and
                            not line.startswith('>') and
                            'Traceback' not in line):
                            files.append(line)
        except (subprocess.TimeoutExpired, Exception):
            pass
        finally:
            # Limpiar script temporal local
            if script_created and os.path.exists(temp_script):
                try:
                    os.remove(temp_script)
                except Exception:
                    pass

        # Método 2: Si no se obtuvieron archivos, usar fs ls como respaldo
        if not files:
            try:
                result = subprocess.run(
                    ['mpremote', 'connect', port, 'fs', 'ls'],
                    capture_output=True,
                    text=True,
                    encoding='utf-8',
                    errors='ignore',
                    timeout=10
                )

                if result.returncode == 0 and result.stdout.strip():
                    # Parsear salida de fs ls
                    output_lines = result.stdout.strip().split('\n')
                    seen = set()
                    for line in output_lines:
                        line = line.strip()
                        if line:
                            # Dividir por espacios y procesar cada parte
                            parts = line.split()
                            for part in parts:
                                part = part.strip()
                                # Filtrar: no directorios, no números solos, no comandos, no vacíos
                                if (part and
                                    not part.endswith('/') and
                                    not part.startswith('.') and
                                    not part.isdigit() and
                                    part.lower() not in ['ls', 'fs', 'connect', 'mpremote'] and
                                    part not in seen and
                                    len(part) > 1):
                                    # Verificar que parezca un nombre de archivo válido
                                    if ('.' in part or
                                        part.replace('_', '').replace('-', '').isalnum()):
                                        files.append(part)
                                        seen.add(part)
            except (subprocess.TimeoutExpired, Exception):
                pass

        # Eliminar duplicados y ordenar
        files = sorted(list(set(files)))

        if not files:
            print("\nNo se encontraron archivos en el ESP32.")
            input("\nPresione Enter para continuar...")
            return

        # Mostrar archivos disponibles
        print("\nArchivos disponibles en el ESP32:")
        for i, file in enumerate(files, 1):
            print(f"{i}. {file}")

        # Solicitar selección de archivo
        choice = input(f"\nSeleccione el numero del archivo a eliminar (1-{len(files)}) o 'c' para cancelar: ").strip()

        if choice.lower() == 'c':
            print("Operacion cancelada.")
            input("\nPresione Enter para continuar...")
            return

        index = int(choice) - 1
        if not (0 <= index < len(files)):
            print("Seleccion invalida.")
            input("\nPresione Enter para continuar...")
            return

        selected_file = files[index]

        # Confirmación de seguridad
        print(f"\nADVERTENCIA: Esta operacion eliminara permanentemente el archivo: {selected_file}")
        print("Esta operacion es IRREVERSIBLE.")
        confirm = input("\nEsta seguro de que desea continuar? (escriba 'si' para confirmar): ")

        if confirm.lower() != 'si':
            print("Operacion cancelada.")
            input("\nPresione Enter para continuar...")
            return

        # Eliminar archivo
        print(f"\nEliminando {selected_file} del ESP32...")
        delete_result = os.system(f"mpremote connect {port} fs rm :{selected_file}")

        if delete_result == 0:
            print(f"\nArchivo {selected_file} eliminado exitosamente del ESP32!")
        else:
            print(f"\nError al eliminar el archivo {selected_file}. Verifique la conexion con el ESP32.")

    except ValueError:
        print("Entrada invalida. Por favor ingrese un numero.")
    except subprocess.SubprocessError as e:
        print(f"\nError al comunicarse con el ESP32: {e}")
    except Exception as e:
        print(f"\nError inesperado: {e}")

    input("\nPresione Enter para continuar...")

def main():
    try:
        # Obtener el puerto al inicio
        port = get_esp32_port()
        if not port:
            print("No se pudo encontrar un puerto COM. El programa se cerrara.")
            sys.exit(1)

        while True:
            try:
                print_menu()
                print(f"\nPuerto actual: {port}")
                choice = input("\nEnter your choice (1-9): ")

                if choice == '1':
                    upload_main(port)
                elif choice == '2':
                    run_main(port)
                elif choice == '3':
                    list_files(port)
                elif choice == '4':
                    view_main_content(port)
                elif choice == '5':
                    reset_firmware(port)
                elif choice == '6':
                    repl(port)
                elif choice == '7':
                    upload_file(port)
                elif choice == '8':
                    delete_file(port)
                elif choice == '9':
                    print("\nExiting program...")
                    sys.exit(0)
                else:
                    print("\nInvalid choice! Please try again.")
                    input("Press Enter to continue...")
            except KeyboardInterrupt:
                print("\n\nOperacion interrumpida. Volviendo al menu principal...")
                continue
    except KeyboardInterrupt:
        print("\n\nPrograma terminado por el usuario.")
        sys.exit(0)

if __name__ == "__main__":
    main()