
# Konfiguracja MQTT — Raspberry Pi

## Broker

- Oprogramowanie: Mosquitto
- System: Raspberry Pi OS Lite
- Hostname: serwer-iot

## Listenery

### Port 1883
- Adres: 127.0.0.1
- Dostęp: lokalny, bez hasła
- Przeznaczenie: Telegraf i symulator ESP32

### Port 1884
- Interfejs: wlan0
- Dostęp: użytkownik i hasło
- Przeznaczenie: ESP32 i zewnętrzni klienci MQTT
- Użytkownik: esp32_iot
- Uprawnienia: plik komora.acl

Uwaga: port 1884 należy udostępniać wyłącznie
w zaufanej sieci lokalnej. MQTT nie korzysta
obecnie z TLS.

## Tematy MQTT

- komora/dane_telemetryczne — pomiary
- komora/status — status urządzenia

## Format danych

{
  "co2_ppm": 450,
  "temperature_c": 23.5,
  "humidity_pct": 45,
  "pressure_hpa": 1013
}

## Pliki konfiguracyjne

- /etc/mosquitto/conf.d/komora-listeners.conf
- /etc/mosquitto/komora.acl
- /etc/mosquitto/passwd

Plik passwd zawiera dane uwierzytelniające
i nie jest umieszczany w repozytorium.

## Restart i diagnostyka

sudo systemctl restart mosquitto
systemctl is-active mosquitto
sudo ss -lntp | grep mosquitto

## Test lokalnego odbioru

mosquitto_sub -h 127.0.0.1 -p 1883 \
  -t "komora/dane_telemetryczne" -v
