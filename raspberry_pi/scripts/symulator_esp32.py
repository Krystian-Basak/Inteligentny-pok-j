
import json
import random
import subprocess
import time

# Konfiguracja MQTT
MQTT_HOST = "127.0.0.1"
MQTT_TOPIC = "komora/dane_telemetryczne"
INTERVAL = 5  # sekundy

# Początkowe wartości symulowanych pomiarów
co2 = 450.0
temperature = 23.5
humidity = 45.0
pressure = 1013.0

print("Symulator ESP32 uruchomiony. Ctrl+C = stop")

try:
    while True:
        # Symulowanie niewielkich zmian parametrów
        co2 = max(400, min(1800, co2 + random.uniform(-12, 15)))
        temperature = max(18, min(32, temperature + random.uniform(-0.15, 0.15)))
        humidity = max(25, min(75, humidity + random.uniform(-0.5, 0.5)))
        pressure = max(980, min(1040, pressure + random.uniform(-0.1, 0.1)))

        data = {
            "co2_ppm": round(co2),
            "temperature_c": round(temperature, 2),
            "humidity_pct": round(humidity, 2),
            "pressure_hpa": round(pressure, 2)
        }

        payload = json.dumps(data)

        # Publikacja wiadomości do Mosquitto
        subprocess.run([
            "mosquitto_pub",
            "-h", MQTT_HOST,
            "-t", MQTT_TOPIC,
            "-m", payload
        ], check=True)

        print("Wysłano:", payload)
        time.sleep(INTERVAL)

except KeyboardInterrupt:
    print("\nZatrzymano symulator.")
