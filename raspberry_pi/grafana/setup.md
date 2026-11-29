
# Grafana — monitoring komory IoT

## Środowisko
- Raspberry Pi 3B+
- Debian 13 ARM64
- Grafana OSS
- InfluxDB 1.13.2

## Dostęp
Adres: http://192.168.50.2:3000

Plik konfiguracji systemowej:
`/etc/grafana/grafana.ini`

Grafana nasłuchuje na adresie Ethernet
192.168.50.2, port 3000.

## Źródło danych
- Typ: InfluxDB
- Język: InfluxQL
- URL: http://127.0.0.1:8086
- Baza: komora
- Użytkownik: grafana_iot
- Metoda HTTP: POST
- Min time interval: 5s

Hasła pozostają poza repozytorium.

## Dashboard
Nazwa: Monitoring komory IoT

Panele:
- Stężenie CO2 [ppm]
- Temperatura [°C]
- Ciśnienie [hPa]
- Wilgotność [%]

Odświeżanie: 5 sekund.

Eksport dashboardu:
`monitoring_komory_iot.json`

## Zarządzanie usługą

sudo systemctl start grafana-server
sudo systemctl stop grafana-server
sudo systemctl restart grafana-server
systemctl status grafana-server

## Odtwarzanie
1. Zainstalować Grafana OSS.
2. Skonfigurować dostęp przez Ethernet.
3. Dodać źródło InfluxDB z kontem READ.
4. Zaimportować monitoring_komory_iot.json.
5. Sprawdzić zapytania i wykresy.
