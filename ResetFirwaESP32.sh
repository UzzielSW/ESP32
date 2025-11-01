esptool --chip esp32 --port COM5 erase-flash
esptool --port COM5 --baud 460800 write_flash 0x1000 ESP32_GENERIC-20250809-v1.26.0.bin

esptool.py --chip esp32 --port COM5 --baud 115200 write_flash -z \
  0x1000 bootloader.bin \
  0x8000 partition-table.bin \
  0x20000 at_customize.bin \
  0x100000 esp-at.bin


esptool.py --chip esp32 --port COM5 --baud 115200 write_flash 0x1000 bootloader.bin 0x8000 partition-table.bin  0x20000 at_customize.bin 0x100000 esp-at.bin


esptool --chip esp32 --port COM5 write_flash -z 0x0 factory/factory.bin