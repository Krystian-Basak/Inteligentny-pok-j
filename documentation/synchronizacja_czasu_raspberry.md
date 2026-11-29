# Synchronizacja czasu na Raspberry Pi 3B+

## 1. Środowisko

- Raspberry Pi 3B+, 1 GB RAM
- Raspberry Pi OS Lite 64-bit, Debian 13 (Trixie)
- NetworkManager
- Połączenie internetowe: Wi-Fi eduroam (`wlan0`)
- Połączenie SSH: Ethernet (`eth0`)
- Strefa czasowa: `Europe/Warsaw`

## 2. Opis problemu

Po odłączeniu zasilania Raspberry Pi uruchamiało się z nieaktualną datą i godziną.

Przyczyną problemu jest między innymi brak standardowego zegara RTC z podtrzymaniem bateryjnym. System musi uzyskać prawidłowy czas z zewnętrznego źródła.

Domyślna usługa synchronizacji `systemd-timesyncd` była uruchomiona, ale zegar pozostawał niezsynchronizowany.

Diagnostyka:

```bash
date
timedatectl
timedatectl timesync-status
systemctl status systemd-timesyncd
```

Przykładowy wynik:

```text
Server: n/a (1.debian.pool.ntp.org)
Packet count: 0
System clock synchronized: no
NTP service: active
```

## 3. Diagnostyka DNS i NTP

Sprawdzono rozpoznawanie nazw serwerów czasu:

```bash
getent ahostsv4 0.debian.pool.ntp.org
getent ahostsv4 time.cloudflare.com
getent ahostsv4 time.google.com
```

Serwery `debian.pool.ntp.org` nie zwracały adresów IPv4, natomiast Cloudflare i Google były poprawnie rozpoznawane.

Utworzono plik:

`/etc/systemd/timesyncd.conf.d/10-iot-ntp.conf`

Zawartość:

```ini
[Time]
NTP=time.cloudflare.com time.google.com
```

Po restarcie `systemd-timesyncd` usługa poprawnie wybierała serwery, jednak nie otrzymywała odpowiedzi.

W logach pojawiały się komunikaty:

```text
Timed out waiting for reply from 162.159.200.123:123
Timed out waiting for reply from 216.239.35.4:123
```

Wniosek: problem nie dotyczył już DNS, lecz braku odpowiedzi NTP przez UDP na porcie 123. Prawdopodobnym powodem były ograniczenia sieci eduroam, choć nie potwierdzono tego bezpośrednio u administratora sieci.

## 4. Rozwiązanie — HTPdate

Zdecydowano się wykorzystać HTPdate, który może pobierać informacje o czasie z odpowiedzi serwerów HTTPS.

Instalacja:

```bash
sudo apt install htpdate
```

Konfiguracja:

```bash
sudo nano /etc/default/htpdate
```

Ustawienia:

```bash
HTP_SERVERS="https://www.google.com"
HTP_OPTIONS="-D -s -c"
```

Znaczenie opcji:

- `-D` — uruchomienie programu jako demona.
- `-s` — ustawienie czasu podczas pierwszej udanej synchronizacji.
- `-c` — weryfikacja certyfikatu HTTPS.

Wyłączono wcześniej używaną usługę NTP:

```bash
sudo systemctl disable --now systemd-timesyncd
```

Zrestartowano HTPdate:

```bash
sudo systemctl restart htpdate
```

Po udanej synchronizacji uzyskano komunikaty:

```text
Setting 362.000 seconds
Set time: Sun Nov 29 20:32:14 2026
```

## 5. Problem po ponownym uruchomieniu Raspberry

Po restarcie HTPdate uruchamiał się automatycznie, lecz zanim Raspberry połączyło się z eduroam.

Komunikaty:

```text
www.google.com host or service unavailable
No server suitable for synchronization found
```

Mimo statusu `active (running)` czas pozostawał nieaktualny.

Problem wynikał z kolejności uruchamiania usług: HTPdate rozpoczynał pracę przed uzyskaniem działającego połączenia internetowego.

## 6. Rozwiązanie — NetworkManager Dispatcher

Utworzono skrypt reagujący na aktywację interfejsu Wi-Fi.

Plik:

`/etc/NetworkManager/dispatcher.d/90-htpdate-wlan0`

Zawartość:

```bash
#!/bin/sh

if [ "$1" = "wlan0" ] && [ "$2" = "up" ]; then
    sleep 5
    /usr/bin/systemctl restart htpdate
fi
```

Nadano uprawnienia:

```bash
sudo chown root:root /etc/NetworkManager/dispatcher.d/90-htpdate-wlan0
sudo chmod 755 /etc/NetworkManager/dispatcher.d/90-htpdate-wlan0
```

Działanie:

1. Raspberry uruchamia system.
2. NetworkManager nawiązuje połączenie z eduroam.
3. Po aktywacji `wlan0` uruchamiany jest skrypt.
4. Skrypt odczekuje 5 sekund.
5. HTPdate jest restartowany i ponownie próbuje pobrać czas.

## 7. Test po restarcie

Wykonano restart Raspberry i sprawdzono logi:

```bash
sudo journalctl -u htpdate -b --no-pager
date
```

Wynik:

```text
www.google.com host or service unavailable
No server suitable for synchronization found
```

Następnie nastąpił automatyczny restart HTPdate, zgodny z działaniem skryptu Dispatcher.

Uzyskano:

```text
Setting 817.375 seconds
Set time: Sun Nov 29 20:36:30 2026
```

Oznacza to, że zegar został skorygowany o 817,375 sekundy, czyli około 13 minut i 37 sekund.

**Test zakończony pomyślnie.** Po restarcie Raspberry automatycznie uzyskało prawidłowy czas, bez ręcznego uruchamiania synchronizacji.

## 8. Przydatne polecenia diagnostyczne

```bash
# Aktualna data i godzina
date

# Strefa czasowa
timedatectl

# Stan usługi HTPdate
systemctl status htpdate --no-pager

# Logi z obecnego uruchomienia
sudo journalctl -u htpdate -b --no-pager

# Status interfejsów sieciowych
nmcli device status

# Weryfikacja DNS
getent ahostsv4 www.google.com

# Test ręczny skryptu Dispatcher
sudo /etc/NetworkManager/dispatcher.d/90-htpdate-wlan0 wlan0 up
```

Uwaga: `timedatectl` może pokazywać `System clock synchronized: no` mimo udanego ustawienia zegara przez HTPdate. Weryfikacja powinna obejmować logi HTPdate oraz aktualną datę.

## 9. Znaczenie dla projektu IoT

InfluxDB zapisuje pomiary wraz ze znacznikami czasu. Nieprawidłowy zegar Raspberry może prowadzić do zapisywania wartości z błędną datą.

Obecnie HTPdate synchronizuje zegar automatycznie po uzyskaniu łączności internetowej.

**Do dalszej realizacji:** przed uruchomieniem ciągłego monitoringu z fizycznych czujników należy zadbać o to, aby przesyłanie pomiarów do InfluxDB rozpoczynało się dopiero po uzyskaniu wiarygodnego czasu systemowego.

## 10. Status

- [x] Zdiagnozowano problem z DNS i NTP.
- [x] Sprawdzono alternatywne serwery NTP.
- [x] Zainstalowano HTPdate.
- [x] Skonfigurowano synchronizację przez HTTPS.
- [x] Dodano automatyczny restart po połączeniu Wi-Fi.
- [x] Potwierdzono działanie po restarcie Raspberry.
- [ ] Dodanie zabezpieczenia przed zapisem pomiarów z błędnym czasem.
