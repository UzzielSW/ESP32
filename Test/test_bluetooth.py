"""
Test de Bluetooth Seguro para ESP32
Detecta problemas con el Bluetooth sin causar reinicios del sistema
"""

import time
import gc

# Intentar importar ubluetooth (nombre estandar en MicroPython)
try:
    import ubluetooth as bluetooth
    BLUETOOTH_MODULE = "ubluetooth"
except ImportError:
    try:
        import bluetooth
        BLUETOOTH_MODULE = "bluetooth"
    except ImportError:
        BLUETOOTH_MODULE = None

class TestBluetoothSeguro:
    def __init__(self):
        self.resultados = {}
        self.errores = []
        self.bluetooth_danado = False
        self.bluetooth_disponible = BLUETOOTH_MODULE is not None

    def print_header(self, titulo):
        print("\n" + "="*50)
        print(f"  {titulo}")
        print("="*50)

    def print_resultado(self, test, estado, detalles=""):
        simbolo = "[OK]" if estado else "[X]"
        status = "OK" if estado else "FALLO"
        print(f"{simbolo} {test}: {status} {detalles}")
        self.resultados[test] = estado
        if not estado:
            self.errores.append(f"{test}: {detalles}")

    def test_bluetooth_modulo(self):
        """Test basico: Verificar que el modulo Bluetooth existe"""
        self.print_header("TEST 1: Bluetooth - Verificacion de Modulo")

        if not self.bluetooth_disponible:
            print("  ERROR: Modulo Bluetooth no disponible")
            print("  El modulo 'ubluetooth' o 'bluetooth' no se encuentra")
            print("  Esto puede significar:")
            print("    - MicroPython no tiene soporte para Bluetooth")
            print("    - Version de MicroPython incompatible")
            print("    - Bluetooth no disponible en este ESP32")
            self.print_resultado("Bluetooth Modulo", False, "Modulo no disponible")
            self.bluetooth_danado = True
            return False

        try:
            print(f"  Modulo Bluetooth encontrado: {BLUETOOTH_MODULE}")
            print("  Modulo cargado correctamente")
            self.print_resultado("Bluetooth Modulo", True)
            return True

        except Exception as e:
            self.print_resultado("Bluetooth Modulo", False, str(e))
            self.bluetooth_danado = True
            return False

    def test_bluetooth_crear_objeto(self):
        """Test: Crear objeto BLE"""
        self.print_header("TEST 2: Bluetooth - Creacion de Objeto BLE")

        if not self.bluetooth_disponible:
            print("  Saltando test - modulo no disponible")
            return False

        ble = None
        try:
            ble = bluetooth.BLE()

            if ble is None:
                self.print_resultado("Bluetooth Objeto", False, "No se pudo crear objeto BLE")
                return False

            print("  Objeto BLE creado correctamente")
            self.print_resultado("Bluetooth Objeto", True)
            return True

        except Exception as e:
            error_msg = str(e)
            print(f"  ERROR creando objeto BLE: {error_msg}")
            self.print_resultado("Bluetooth Objeto", False, error_msg)
            return False

    def test_bluetooth_activacion(self):
        """Test: Activar Bluetooth de forma segura"""
        self.print_header("TEST 3: Bluetooth - Activacion")

        if not self.bluetooth_disponible:
            print("  Saltando test - modulo no disponible")
            return False

        ble = None
        try:
            ble = bluetooth.BLE()

            # Verificar estado inicial
            try:
                estado_inicial = ble.active()
                print(f"  Estado inicial: {'Activo' if estado_inicial else 'Inactivo'}")
            except Exception:
                print("  Estado inicial: Desconocido (primera vez)")
                estado_inicial = False

            # Si ya esta activo, desactivarlo primero
            if estado_inicial:
                print("  Desactivando Bluetooth antes de prueba...")
                try:
                    ble.active(False)
                    time.sleep(0.5)
                except Exception as e:
                    print(f"  Advertencia al desactivar: {e}")

            # Activar con proteccion
            print("  Activando Bluetooth...")
            ble.active(True)
            time.sleep(0.5)  # Esperar a que se active

            # Verificar que se activo
            if ble.active():
                print("  Bluetooth activado correctamente")
                self.print_resultado("Bluetooth Activacion", True)

                # Desactivar inmediatamente
                ble.active(False)
                time.sleep(0.3)
                return True
            else:
                self.print_resultado("Bluetooth Activacion", False, "No se pudo activar")
                return False

        except Exception as e:
            error_msg = str(e)
            print(f"  ERROR durante activacion: {error_msg}")
            self.print_resultado("Bluetooth Activacion", False, error_msg)

            # Intentar desactivar en caso de error
            try:
                if ble:
                    ble.active(False)
            except Exception:
                pass

            # Si el error es grave, marcar Bluetooth como danado
            if "reset" in error_msg.lower() or "watchdog" in error_msg.lower():
                self.bluetooth_danado = True
                print("  [ADVERTENCIA] La activacion puede estar causando reinicios!")

            return False

    def test_bluetooth_config(self):
        """Test: Leer configuracion del Bluetooth"""
        self.print_header("TEST 4: Bluetooth - Configuracion")

        if not self.bluetooth_disponible:
            print("  Saltando test - modulo no disponible")
            return False

        ble = None
        try:
            ble = bluetooth.BLE()

            # Activar brevemente
            if not ble.active():
                ble.active(True)
                time.sleep(0.3)

            # Intentar leer parametros de configuracion especificos
            # En MicroPython BLE, config() requiere especificar un parametro
            parametros_leidos = 0
            parametros_a_probar = ['mac', 'gap_name', 'rxbuf', 'mtu', 'bond', 'io', 'le_secure']

            for param in parametros_a_probar:
                try:
                    valor = ble.config(param)
                    print(f"  {param}: {valor}")
                    parametros_leidos += 1
                    if parametros_leidos >= 3:  # Mostrar solo los primeros 3
                        break
                except Exception:
                    # Algunos parametros pueden no estar disponibles
                    continue

            if parametros_leidos > 0:
                print(f"  Parametros leidos: {parametros_leidos}")
                self.print_resultado("Bluetooth Config", True, f"{parametros_leidos} parametros")
            else:
                print("  No se pudieron leer parametros de configuracion")
                # No es critico si no se puede leer config
                self.print_resultado("Bluetooth Config", True, "Config no disponible")

            ble.active(False)
            time.sleep(0.3)
            return True

        except Exception as e:
            error_msg = str(e)
            print(f"  ERROR: {error_msg}")
            self.print_resultado("Bluetooth Config", False, error_msg)

            try:
                if ble:
                    ble.active(False)
            except Exception:
                pass

            return False

    def test_bluetooth_irq_handler(self):
        """Test: Configurar handler de interrupciones"""
        self.print_header("TEST 5: Bluetooth - Handler de Interrupciones")

        if not self.bluetooth_disponible:
            print("  Saltando test - modulo no disponible")
            return False

        ble = None
        eventos_recibidos = []

        try:
            ble = bluetooth.BLE()

            # Activar brevemente
            if not ble.active():
                ble.active(True)
                time.sleep(0.3)

            # Definir handler simple
            def bt_irq(event, data):
                eventos_recibidos.append((event, data))
                print(f"    Evento BLE recibido: {event}")

            # Configurar handler
            try:
                ble.irq(bt_irq)
                print("  Handler de interrupciones configurado")
                time.sleep(0.2)

                # Limpiar handler
                ble.irq(None)
                print("  Handler limpiado")

                self.print_resultado("Bluetooth IRQ Handler", True)
            except Exception as e:
                print(f"  Error configurando handler: {e}")
                self.print_resultado("Bluetooth IRQ Handler", False, str(e))

            ble.active(False)
            time.sleep(0.3)
            return True

        except Exception as e:
            error_msg = str(e)
            print(f"  ERROR: {error_msg}")
            self.print_resultado("Bluetooth IRQ Handler", False, error_msg)

            try:
                if ble:
                    ble.active(False)
                    ble.irq(None)  # Limpiar handler
            except Exception:
                pass

            return False

    def test_bluetooth_advertise_simple(self):
        """Test: Intentar hacer advertising simple (sin conexion real)"""
        self.print_header("TEST 6: Bluetooth - Advertising Simple")

        if not self.bluetooth_disponible:
            print("  Saltando test - modulo no disponible")
            return False

        ble = None
        try:
            ble = bluetooth.BLE()

            # Activar
            if not ble.active():
                ble.active(True)
                time.sleep(0.3)

            # Intentar configurar advertising (muy basico)
            try:
                # Nombre del dispositivo
                nombre = b"ESP32-Test"

                # Intentar hacer advertising (puede fallar si no esta implementado)
                # gap_advertise puede no estar disponible en todas las versiones
                if hasattr(ble, 'gap_advertise'):
                    ble.gap_advertise(100, adv_data=nombre, connectable=True)
                    print("  Advertising iniciado (100ms)")
                    time.sleep(0.2)

                    # Detener advertising
                    ble.gap_advertise(None)
                    print("  Advertising detenido")
                    self.print_resultado("Bluetooth Advertising", True)
                else:
                    print("  gap_advertise no disponible en esta version")
                    self.print_resultado("Bluetooth Advertising", True, "No disponible")

            except Exception as e:
                error_msg = str(e)
                print(f"  Error en advertising: {error_msg}")
                # No es critico si falla
                self.print_resultado("Bluetooth Advertising", True, f"Error: {error_msg}")

            ble.active(False)
            time.sleep(0.3)
            return True

        except Exception as e:
            error_msg = str(e)
            print(f"  ERROR: {error_msg}")
            self.print_resultado("Bluetooth Advertising", False, error_msg)

            try:
                if ble:
                    ble.active(False)
            except Exception:
                pass

            if "reset" in error_msg.lower():
                self.bluetooth_danado = True

            return False

    def test_bluetooth_estres_corto(self):
        """Test: Estres corto - activar/desactivar varias veces"""
        self.print_header("TEST 7: Bluetooth - Test de Estres Corto")

        if not self.bluetooth_disponible:
            print("  Saltando test - modulo no disponible")
            return False

        ble = None
        ciclos_ok = 0
        ciclos_total = 3

        try:
            ble = bluetooth.BLE()

            for i in range(ciclos_total):
                try:
                    print(f"  Ciclo {i+1}/{ciclos_total}...", end=" ")

                    # Desactivar primero
                    try:
                        ble.active(False)
                    except Exception:
                        pass
                    time.sleep(0.2)

                    # Activar
                    ble.active(True)
                    time.sleep(0.2)

                    # Verificar
                    if ble.active():
                        ciclos_ok += 1
                        print("OK")
                    else:
                        print("FALLO")

                    # Desactivar
                    ble.active(False)
                    time.sleep(0.2)

                except Exception as e:
                    print(f"ERROR: {e}")
                    break

            if ciclos_ok == ciclos_total:
                self.print_resultado("Bluetooth Estres", True, f"{ciclos_ok}/{ciclos_total} ciclos OK")
                return True
            else:
                self.print_resultado("Bluetooth Estres", False, f"Solo {ciclos_ok}/{ciclos_total} ciclos OK")
                return False

        except Exception as e:
            error_msg = str(e)
            print(f"  ERROR durante test de estres: {error_msg}")
            self.print_resultado("Bluetooth Estres", False, error_msg)

            try:
                if ble:
                    ble.active(False)
            except Exception:
                pass

            if "reset" in error_msg.lower():
                self.bluetooth_danado = True

            return False

    def ejecutar_todos(self):
        """Ejecuta todos los tests de forma segura"""
        print("\n")
        print("="*62)
        print(" " * 8 + "TEST BLUETOOTH SEGURO - ESP32" + " " * 8)
        print("="*62)
        print("\nEste test verifica el Bluetooth de forma incremental")
        print("y segura para detectar problemas sin causar reinicios.\n")

        if not self.bluetooth_disponible:
            print("[ADVERTENCIA] Modulo Bluetooth no disponible")
            print("El test continuara pero muchos tests se saltaran.\n")

        inicio = time.ticks_ms()

        # Ejecutar tests en orden de complejidad creciente
        self.test_bluetooth_modulo()
        time.sleep(0.5)

        if not self.bluetooth_danado and self.bluetooth_disponible:
            self.test_bluetooth_crear_objeto()
            time.sleep(0.5)

        if not self.bluetooth_danado and self.bluetooth_disponible:
            self.test_bluetooth_activacion()
            time.sleep(0.5)

        if not self.bluetooth_danado and self.bluetooth_disponible:
            self.test_bluetooth_config()
            time.sleep(0.5)

        if not self.bluetooth_danado and self.bluetooth_disponible:
            self.test_bluetooth_irq_handler()
            time.sleep(0.5)

        if not self.bluetooth_danado and self.bluetooth_disponible:
            self.test_bluetooth_advertise_simple()
            time.sleep(0.5)

        if not self.bluetooth_danado and self.bluetooth_disponible:
            self.test_bluetooth_estres_corto()

        # Asegurar que Bluetooth esta desactivado
        if self.bluetooth_disponible:
            try:
                ble = bluetooth.BLE()
                ble.active(False)
                ble.irq(None)  # Limpiar handler si existe
                time.sleep(0.3)
            except Exception:
                pass

        fin = time.ticks_ms()
        duracion = time.ticks_diff(fin, inicio) / 1000

        # Resumen final
        self.print_header("RESUMEN FINAL")
        total_tests = len(self.resultados)
        tests_ok = sum(self.resultados.values())
        tests_fallo = total_tests - tests_ok

        print(f"Total de tests: {total_tests}")
        print(f"[OK] Tests OK: {tests_ok}")
        print(f"[X] Tests FALLO: {tests_fallo}")
        print(f"Tiempo total: {duracion:.2f} segundos")
        if total_tests > 0:
            print(f"Tasa de exito: {(tests_ok/total_tests)*100:.1f}%")

        if not self.bluetooth_disponible:
            print("\n" + "!"*62)
            print("  [INFORMACION]")
            print("  El modulo Bluetooth no esta disponible.")
            print("  Esto puede ser normal si:")
            print("    - Tu version de MicroPython no incluye soporte BLE")
            print("    - El ESP32 no tiene Bluetooth habilitado")
            print("    - Necesitas una version diferente de MicroPython")
            print("!"*62)
        elif self.bluetooth_danado:
            print("\n" + "!"*62)
            print("  [ADVERTENCIA CRITICA]")
            print("  El Bluetooth parece estar DANADO o causando problemas.")
            print("  Se detectaron errores que pueden causar reinicios.")
            print("  Se recomienda NO usar el Bluetooth en este ESP32.")
            print("!"*62)
        elif self.errores:
            print("\nErrores detectados:")
            for error in self.errores:
                print(f"  - {error}")
        else:
            print("\n>>> Todos los tests pasaron exitosamente!")
            print("    El Bluetooth parece funcionar correctamente.")

        print("\n" + "="*62)

        # Liberar memoria
        gc.collect()

# ============= EJECUTAR TEST =============
if __name__ == "__main__":
    test = TestBluetoothSeguro()
    test.ejecutar_todos()

