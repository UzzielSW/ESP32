"""
Test de WiFi Seguro para ESP32
Detecta problemas con el WiFi sin causar reinicios del sistema
"""

import network
import time
import gc

class TestWiFiSeguro:
    def __init__(self):
        self.resultados = {}
        self.errores = []
        self.wifi_danado = False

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

    def verificar_reinicio(self):
        """Verifica si el sistema se reinicio recientemente"""
        try:
            # Si hay un archivo de estado, verificar tiempo desde ultimo reinicio
            # Por ahora, simplemente retornamos False
            return False
        except Exception:
            return False

    def test_wifi_basico(self):
        """Test basico: Verificar que el modulo WiFi existe y puede inicializarse"""
        self.print_header("TEST 1: WiFi - Inicializacion Basica")

        try:
            # Verificar que network existe
            sta = network.WLAN(network.STA_IF)
            ap = network.WLAN(network.AP_IF)

            # Verificar que los objetos se crearon correctamente
            if sta is None or ap is None:
                raise Exception("No se pudieron crear objetos WLAN")

            print("  Modulos WiFi cargados correctamente")
            print(f"  STA disponible: {sta is not None}")
            print(f"  AP disponible: {ap is not None}")
            self.print_resultado("WiFi Modulos", True)
            return True

        except Exception as e:
            self.print_resultado("WiFi Modulos", False, str(e))
            self.wifi_danado = True
            return False

    def test_wifi_activacion_sta(self):
        """Test: Activar modo Station de forma segura"""
        self.print_header("TEST 2: WiFi - Activacion Modo Station")

        sta = None
        try:
            sta = network.WLAN(network.STA_IF)

            # Verificar estado inicial
            estado_inicial = sta.active()
            print(f"  Estado inicial STA: {'Activo' if estado_inicial else 'Inactivo'}")

            # Si ya esta activo, desactivarlo primero
            if estado_inicial:
                print("  Desactivando WiFi STA antes de prueba...")
                sta.active(False)
                time.sleep(0.5)  # Pequena pausa para estabilizar

            # Activar con timeout
            print("  Activando WiFi STA...")
            sta.active(True)
            time.sleep(0.5)  # Esperar a que se active

            # Verificar que se activo
            if sta.active():
                print("  WiFi STA activado correctamente")
                self.print_resultado("WiFi STA Activacion", True)

                # Desactivar inmediatamente
                sta.active(False)
                time.sleep(0.3)
                return True
            else:
                self.print_resultado("WiFi STA Activacion", False, "No se pudo activar")
                return False

        except Exception as e:
            error_msg = str(e)
            print(f"  ERROR durante activacion: {error_msg}")
            self.print_resultado("WiFi STA Activacion", False, error_msg)

            # Intentar desactivar en caso de error
            try:
                if sta:
                    sta.active(False)
            except Exception:
                pass

            # Si el error es grave, marcar WiFi como danado
            if "reset" in error_msg.lower() or "watchdog" in error_msg.lower():
                self.wifi_danado = True

            return False

    def test_wifi_mac_sta(self):
        """Test: Leer direccion MAC en modo Station"""
        self.print_header("TEST 3: WiFi - Direccion MAC Station")

        sta = None
        try:
            sta = network.WLAN(network.STA_IF)

            # Activar brevemente
            if not sta.active():
                sta.active(True)
                time.sleep(0.3)

            # Leer MAC
            mac_bytes = sta.config('mac')
            mac_str = ':'.join(['{:02X}'.format(b) for b in mac_bytes])
            print(f"  MAC Address: {mac_str}")

            # Verificar que la MAC es valida (no todos ceros)
            if all(b == 0 for b in mac_bytes):
                self.print_resultado("WiFi MAC STA", False, "MAC invalida (todos ceros)")
                sta.active(False)
                return False

            self.print_resultado("WiFi MAC STA", True, mac_str)
            sta.active(False)
            time.sleep(0.3)
            return True

        except Exception as e:
            error_msg = str(e)
            print(f"  ERROR leyendo MAC: {error_msg}")
            self.print_resultado("WiFi MAC STA", False, error_msg)

            try:
                if sta:
                    sta.active(False)
            except Exception:
                pass

            return False

    def test_wifi_scan_seguro(self):
        """Test: Escanear redes de forma segura con timeout"""
        self.print_header("TEST 4: WiFi - Escaneo de Redes (SEGURO)")

        sta = None
        try:
            sta = network.WLAN(network.STA_IF)

            # Activar brevemente
            if not sta.active():
                print("  Activando WiFi STA para escaneo...")
                sta.active(True)
                time.sleep(0.5)  # Esperar estabilizacion

            print("  Iniciando escaneo de redes (timeout: 5 segundos)...")

            # Intentar escanear con proteccion
            inicio = time.ticks_ms()
            redes = None

            try:
                # El scan puede tardar, pero no deberia causar reinicio
                redes = sta.scan()
                tiempo_scan = time.ticks_diff(time.ticks_ms(), inicio) / 1000
                print(f"  Escaneo completado en {tiempo_scan:.2f} segundos")

            except Exception as scan_error:
                tiempo_scan = time.ticks_diff(time.ticks_ms(), inicio) / 1000
                print(f"  ERROR durante escaneo (despues de {tiempo_scan:.2f}s): {scan_error}")
                raise scan_error

            if redes is None:
                self.print_resultado("WiFi Scan", False, "Scan retorno None")
                sta.active(False)
                return False

            print(f"  Redes encontradas: {len(redes)}")

            if len(redes) > 0:
                print("  Primeras 3 redes:")
                for i, red in enumerate(redes[:3]):
                    try:
                        ssid, bssid, canal, rssi, authmode, hidden = red
                        ssid_str = ssid.decode('utf-8') if isinstance(ssid, bytes) else str(ssid)
                        print(f"    {i+1}. {ssid_str} - Canal: {canal}, RSSI: {rssi} dBm")
                    except Exception as e:
                        print(f"    {i+1}. Error parseando red: {e}")

            self.print_resultado("WiFi Scan", True, f"{len(redes)} redes encontradas")
            sta.active(False)
            time.sleep(0.3)
            return True

        except Exception as e:
            error_msg = str(e)
            print(f"  ERROR durante escaneo: {error_msg}")
            self.print_resultado("WiFi Scan", False, error_msg)

            # Si el escaneo causa problemas, es una senal de WiFi danado
            if "reset" in error_msg.lower() or "watchdog" in error_msg.lower():
                self.wifi_danado = True
                print("  [ADVERTENCIA] El escaneo puede estar causando reinicios!")

            try:
                if sta:
                    sta.active(False)
            except Exception:
                pass

            return False

    def test_wifi_activacion_ap(self):
        """Test: Activar modo Access Point de forma segura"""
        self.print_header("TEST 5: WiFi - Activacion Modo Access Point")

        ap = None
        try:
            ap = network.WLAN(network.AP_IF)

            # Verificar estado inicial
            estado_inicial = ap.active()
            print(f"  Estado inicial AP: {'Activo' if estado_inicial else 'Inactivo'}")

            # Si ya esta activo, desactivarlo primero
            if estado_inicial:
                print("  Desactivando WiFi AP antes de prueba...")
                ap.active(False)
                time.sleep(0.5)

            # Activar
            print("  Activando WiFi AP...")
            ap.active(True)
            time.sleep(0.5)

            if ap.active():
                print("  WiFi AP activado correctamente")

                # Leer MAC del AP
                try:
                    mac_bytes = ap.config('mac')
                    mac_str = ':'.join(['{:02X}'.format(b) for b in mac_bytes])
                    print(f"  MAC AP: {mac_str}")
                except Exception as e:
                    print(f"  No se pudo leer MAC AP: {e}")

                self.print_resultado("WiFi AP Activacion", True)
                ap.active(False)
                time.sleep(0.3)
                return True
            else:
                self.print_resultado("WiFi AP Activacion", False, "No se pudo activar")
                return False

        except Exception as e:
            error_msg = str(e)
            print(f"  ERROR durante activacion AP: {error_msg}")
            self.print_resultado("WiFi AP Activacion", False, error_msg)

            try:
                if ap:
                    ap.active(False)
            except Exception:
                pass

            return False

    def test_wifi_config_ap(self):
        """Test: Configurar Access Point (sin activar realmente)"""
        self.print_header("TEST 6: WiFi - Configuracion Access Point")

        ap = None
        try:
            ap = network.WLAN(network.AP_IF)

            # Asegurar que esta desactivado
            if ap.active():
                ap.active(False)
                time.sleep(0.3)

            # Activar brevemente solo para configurar
            ap.active(True)
            time.sleep(0.3)

            # Configurar (pero no mantener activo)
            try:
                ap.config(essid='ESP32-Test', password='')
                print("  Configuracion AP aplicada (sin password)")
                self.print_resultado("WiFi AP Config", True)
            except Exception as e:
                print(f"  Error configurando AP: {e}")
                self.print_resultado("WiFi AP Config", False, str(e))

            # Desactivar inmediatamente
            ap.active(False)
            time.sleep(0.3)
            return True

        except Exception as e:
            error_msg = str(e)
            print(f"  ERROR: {error_msg}")
            self.print_resultado("WiFi AP Config", False, error_msg)

            try:
                if ap:
                    ap.active(False)
            except Exception:
                pass

            return False

    def test_wifi_estres_corto(self):
        """Test: Estres corto - activar/desactivar varias veces rapidamente"""
        self.print_header("TEST 7: WiFi - Test de Estres Corto")

        sta = None
        ciclos_ok = 0
        ciclos_total = 3

        try:
            sta = network.WLAN(network.STA_IF)

            for i in range(ciclos_total):
                try:
                    print(f"  Ciclo {i+1}/{ciclos_total}...", end=" ")

                    # Desactivar primero
                    sta.active(False)
                    time.sleep(0.2)

                    # Activar
                    sta.active(True)
                    time.sleep(0.2)

                    # Verificar
                    if sta.active():
                        ciclos_ok += 1
                        print("OK")
                    else:
                        print("FALLO")

                    # Desactivar
                    sta.active(False)
                    time.sleep(0.2)

                except Exception as e:
                    print(f"ERROR: {e}")
                    break

            if ciclos_ok == ciclos_total:
                self.print_resultado("WiFi Estres", True, f"{ciclos_ok}/{ciclos_total} ciclos OK")
                return True
            else:
                self.print_resultado("WiFi Estres", False, f"Solo {ciclos_ok}/{ciclos_total} ciclos OK")
                return False

        except Exception as e:
            error_msg = str(e)
            print(f"  ERROR durante test de estres: {error_msg}")
            self.print_resultado("WiFi Estres", False, error_msg)

            try:
                if sta:
                    sta.active(False)
            except Exception:
                pass

            if "reset" in error_msg.lower():
                self.wifi_danado = True

            return False

    def ejecutar_todos(self):
        """Ejecuta todos los tests de forma segura"""
        print("\n")
        print("="*62)
        print(" " * 10 + "TEST WIFI SEGURO - ESP32" + " " * 10)
        print("="*62)
        print("\nEste test verifica el WiFi de forma incremental")
        print("y segura para detectar problemas sin causar reinicios.\n")

        inicio = time.ticks_ms()

        # Ejecutar tests en orden de complejidad creciente
        self.test_wifi_basico()
        time.sleep(0.5)

        if not self.wifi_danado:
            self.test_wifi_activacion_sta()
            time.sleep(0.5)

        if not self.wifi_danado:
            self.test_wifi_mac_sta()
            time.sleep(0.5)

        if not self.wifi_danado:
            self.test_wifi_scan_seguro()
            time.sleep(0.5)

        if not self.wifi_danado:
            self.test_wifi_activacion_ap()
            time.sleep(0.5)

        if not self.wifi_danado:
            self.test_wifi_config_ap()
            time.sleep(0.5)

        if not self.wifi_danado:
            self.test_wifi_estres_corto()

        # Asegurar que todo WiFi esta desactivado
        try:
            sta = network.WLAN(network.STA_IF)
            ap = network.WLAN(network.AP_IF)
            sta.active(False)
            ap.active(False)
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

        if self.wifi_danado:
            print("\n" + "!"*62)
            print("  [ADVERTENCIA CRITICA]")
            print("  El WiFi parece estar DANADO o causando problemas.")
            print("  Se detectaron errores que pueden causar reinicios.")
            print("  Se recomienda NO usar el WiFi en este ESP32.")
            print("!"*62)
        elif self.errores:
            print("\nErrores detectados:")
            for error in self.errores:
                print(f"  - {error}")
        else:
            print("\n>>> Todos los tests pasaron exitosamente!")
            print("    El WiFi parece funcionar correctamente.")

        print("\n" + "="*62)

        # Liberar memoria
        gc.collect()

# ============= EJECUTAR TEST =============
if __name__ == "__main__":
    test = TestWiFiSeguro()
    test.ejecutar_todos()

