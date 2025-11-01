# SPDX-FileCopyrightText: 2024 Volodymyr Shymanskyy for Blynk Technologies Inc.
# SPDX-License-Identifier: Apache-2.0

from machine import Pin

LOGO = r"""
      ___  __          __
     / _ )/ /_ _____  / /__
    / _  / / // / _ \/  '_/
   /____/_/\_, /_//_/_/\_\
          /___/
"""


class Device:
    def __init__(self, mqtt):
        self.mqtt = mqtt
        self.pins = {"led": Pin(2, Pin.OUT)}
        self.pin_states = {"led": False}
        # Inicializar todos los pines en OFF
        for pin in self.pins.values():
            pin.off()

    def connected(self):
        # Método llamado cuando se conecta a Blynk
        pass

    def terminal_print(self, *args):
        # Método para enviar mensajes al terminal virtual de Blynk
        self.mqtt.publish("ds/Terminal", " ".join(map(str, args)) + "\n")

    def process_message(self, topic, payload):
        if topic == "downlink/ds/Power":
            state = bool(int(payload))
            self.pin_states["led"] = state
            if state:
                self.pins["led"].on()
            else:
                self.pins["led"].off()
            self.update_pin_state("led")
        elif topic == "downlink/ds/Terminal":
            cmd = list(filter(len, payload.split()))
            if cmd[0] == "on":
                self.pin_states["led"] = True
                self.pins["led"].on()
                self.mqtt.publish("ds/Power", 1)
                self.terminal_print("LED Turned ON")
            elif cmd[0] == "off":
                self.pin_states["led"] = False
                self.pins["led"].off()
                self.mqtt.publish("ds/Power", 0)
                self.terminal_print("LED Turned OFF")
            else:
                self.terminal_print(f"Unknown command: {cmd[0]}")

    def update_pin_state(self, pin_name):
        if pin_name in self.pin_states:
            state = 2 if self.pin_states[pin_name] else 1  # 2 = ON, 1 = OFF
            state_colors = [None, "E4F6F7", "E6F7E4"]  # None, OFF, ON
            self.mqtt.publish("ds/Status", state)
            self.mqtt.publish("ds/Status/prop/color", state_colors[state])

    def update(self):
        # Actualizar estado del LED en la interfaz
        self.update_pin_state("led")
