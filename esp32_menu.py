import os
import sys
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
    
    choice = input("\nSeleccione el número del puerto ESP32 (o presione Enter para usar el primero): ")
    
    if choice.strip() == "":
        esp32_port = ports[0].device
    else:
        try:
            index = int(choice) - 1
            if 0 <= index < len(ports):
                esp32_port = ports[index].device
            else:
                print("Selección inválida. Usando el primer puerto.")
                esp32_port = ports[0].device
        except ValueError:
            print("Entrada inválida. Usando el primer puerto.")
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
    print("5. Exit")
    print("============================")

def upload_main(port):
    os.system(f"mpremote connect {port} fs cp main.py :main.py")
    input("\nPress Enter to continue...")

def run_main(port):
    print("\nEjecutando main.py... Presione Ctrl+C para detener y volver al menú")
    os.system(f"mpremote connect {port} run main.py")
    input("\nPresione Enter para continuar...")

def list_files(port):
    os.system(f"mpremote connect {port} fs ls")
    input("\nPress Enter to continue...")

def view_main_content(port):
    os.system(f"mpremote connect {port} fs cat main.py")
    input("\nPress Enter to continue...")

def main():
    try:
        # Obtener el puerto al inicio
        port = get_esp32_port()
        if not port:
            print("No se pudo encontrar un puerto COM. El programa se cerrará.")
            sys.exit(1)
        
        while True:
            try:
                print_menu()
                print(f"\nPuerto actual: {port}")
                choice = input("\nEnter your choice (1-5): ")
                
                if choice == '1':
                    upload_main(port)
                elif choice == '2':
                    run_main(port)
                elif choice == '3':
                    list_files(port)
                elif choice == '4':
                    view_main_content(port)
                elif choice == '5':
                    print("\nExiting program...")
                    sys.exit(0)
                else:
                    print("\nInvalid choice! Please try again.")
                    input("Press Enter to continue...")
            except KeyboardInterrupt:
                print("\n\nOperación interrumpida. Volviendo al menú principal...")
                continue
    except KeyboardInterrupt:
        print("\n\nPrograma terminado por el usuario.")
        sys.exit(0)

if __name__ == "__main__":
    main()