
# Konfiguracja InfluxDB

## Środowisko
- Raspberry Pi 3B+ (ARM64)
- Debian 13
- InfluxDB 1.13.2

## Instalacja
sudo apt install influxdb=1.13.2-1

## Konfiguracja serwera

Plik systemowy: `/etc/influxdb/influxdb.conf`

Ustawienia w sekcji `[http]`:

```toml
enabled = true
bind-address = "127.0.0.1:8086"
auth-enabled = true
```

Baza nasłuchuje wyłącznie lokalnie.
Uwierzytelnianie jest włączone.

## Baza danych

Nazwa: `komora`

Polecenie utworzenia bazy (InfluxQL):

```sql
CREATE DATABASE "komora" WITH DURATION 30d REPLICATION 1 NAME "retencja_30d"
```

Retencja: 30 dni.
Domyślna polityka: `retencja_30d`.

## Użytkownicy

- `admin_iot` — administrator
- `telegraf_iot` — WRITE na bazie `komora`
- `grafana_iot` — READ na bazie `komora`

Hasła nie są przechowywane w repozytorium.

## Zarządzanie usługą

```bash
sudo systemctl start influxdb
sudo systemctl stop influxdb
sudo systemctl restart influxdb
systemctl status influxdb
```

## Weryfikacja

```bash
sudo ss -lntp | grep 8086
influx
```

Po zalogowaniu w konsoli InfluxDB:

```sql
SHOW DATABASES
SHOW RETENTION POLICIES ON "komora"
SHOW USERS
```
## Integracja z Telegrafem

Przeplyw danych:

Symulator ESP32 -> Mosquitto -> Telegraf -> InfluxDB

- Temat MQTT: `komora/telemetry`
- Format wiadomosci: JSON
- Interwal pomiarowy: 5 sekund
- Serwer InfluxDB: `http://127.0.0.1:8086`
- Baza danych: `komora`
- Konto zapisu: `telegraf_iot`

Konfiguracja Telegrafa:
`/etc/telegraf/telegraf.conf`

Szablon bez hasla:
`raspberry_pi/telegraf/telegraf.conf`

### Napotkany problem

Telegraf probowal komunikowac sie z InfluxDB przez HTTPS,
podczas gdy serwer obslugiwal HTTP.

Komunikat:
`http: server gave HTTP response to HTTPS client`

Rozwiazanie:
Zmiana adresu wyjscia Telegrafa na
`http://127.0.0.1:8086` i restart uslugi.

### Weryfikacja zapisu

W konsoli InfluxDB po zalogowaniu:

```sql
USE komora
SHOW MEASUREMENTS
SELECT * FROM "komora" ORDER BY time DESC LIMIT 5
```

## Status

- [x] Instalacja InfluxDB
- [x] Konfiguracja lokalnego API
- [x] Utworzenie bazy `komora`
- [x] Retencja 30 dni
- [x] Utworzenie użytkowników
- [x] Włączenie uwierzytelniania
- [x] Podłączenie Telegrafa
- [x] Test zapisu pomiarów
- [ ] Podłączenie Grafany
