# Dziennik rozwoju projektu

Laboratorium cyberbezpieczeństwa w Dockerze — przedmiot *Cyberbezpieczeństwo systemów
automatyki*, grupa IZIwE IP 2.3, rok akademicki 2026/2027.

Projekt powstawał etapami — od podstaw konteneryzacji po skaner podatności i gotowe
sprawozdanie. Poniżej kolejne kamienie milowe w porządku, w jakim były realizowane.

---

## Etap 1 — Środowisko i instalacja Dockera
- przygotowanie maszyny wirtualnej (Ubuntu 20.04.6 LTS, jądro 5.15.0-139-generic);
- instalacja silnika Docker z oficjalnego repozytorium (klucz GPG w `/etc/apt/keyrings`);
- konfiguracja pracy bez uprawnień administratora (grupa `docker`).

## Etap 2 — Obrazy, kontenery, sieci i woluminy
- pobieranie, przeglądanie i usuwanie obrazów; pełny cykl życia kontenerów;
- własne sieci użytkownika i rozwiązywanie nazw; woluminy nazwane i `bind mount`.

## Etap 3 — Cele treningowe w wydzielonej sieci
- Metasploitable2 i DVWA uruchomione w osobnej sieci użytkownika `nauka`;
- inwentaryzacja usług celu poleceniem `nmap -sV`; modyfikacja `php.ini` (DVWA).

## Etap 4 — Własne obrazy i aplikacja wielokontenerowa
- obraz `kali-my-image` z pliku `Dockerfile` (narzędzia + serwer Apache);
- kontener Kali z pulpitem XFCE przez VNC; obraz `nmap` jako jednorazowe narzędzie;
- aplikacja WordPress + MySQL przez `docker compose`.

## Etap 5 — Skaner Greenbone i analiza podatności
- wdrożenie stosu Greenbone Community Edition (19 obrazów), synchronizacja feedów;
- definicja celu i zadania w GSA, pełny skan Metasploitable2;
- analiza raportu GVM według schematu *podatność → charakter → skutek → naprawa*.

## Etap 6 — Aplikacja webowa i publikacja obrazu
- OWASP Juice Shop: wstrzyknięcie SQL i DOM XSS (mechanizm i obrona);
- publikacja własnego obrazu `nmap` w rejestrze DockerHub (push/pull, zgodność `digest`).

## Etap 7 — Sprawozdanie (ReportLab) i dokumentacja
- generator PDF (`uklad.py` + `generuj_sprawozdanie.py`) w układzie wzoru uczelni:
  strona tytułowa, spis treści, ciemne listingi konsoli, czarno-białe schematy;
- treść sekcji 1–22, tabele podatności i odstępstw, załączniki (Dockerfile / compose);
- README w układzie Best-README-Template, baner, licencja; publikacja repozytorium.

## Rozszerzenie sprawozdania
- przeprojektowana strona tytułowa (podtytuł, odniesienie do książki, prowadzący);
- dodatkowe listingi z surowych logów (parametry maszyny, repozytorium Docker, VNC,
  uruchomienie stosu i sieć skanu Greenbone, potwierdzenie podatności);
- tabele poleceń Dockera, obrazów Greenbone i zawartości repozytorium;
- dodatkowe zrzuty ekranu (listy Targets/Tasks w GSA, logowanie Juice Shop);
- objętość sprawozdania wzrosła z 20 do 24 stron.

## Rozszerzenie — listingi z logów, schematy i pogłębiona analiza raportu GVM
- nowe schematy czarno-białe: cykl życia kontenera, warstwy obrazu `kali-my-image`
  według pliku `Dockerfile`, wolumin nazwany a `bind mount`, mapa całego laboratorium;
- nowe tabele: usługi Metasploitable2 z `nmap -sV` (21 portów), zalecenia utwardzania
  usług, mapowanie portów usług, parametry skanu w GSA, słownik kluczowych pojęć;
- pogłębiona analiza raportu GVM z eksportu XML: dalsze podatności klasy High oraz
  podatności potwierdzone aktywnie (z uwzględnieniem pewności wykrycia QoD);
- dodatkowe listingi z surowych logów: przebieg budowy obrazu (`buildkit`), pełny wykaz
  19 obrazów stosu Greenbone, szczegóły publikacji obrazu (`Mounted from`, `digest`);
- wyjaśnienia „co to daje / dlaczego tak" w rozdziałach teoretycznych i praktycznych;
- schemat przepływu danych skanowania Greenbone oraz schemat „od powierzchni ataku do obrony w głąb";
- tabela wpływu progu pewności wykrycia (QoD) na rozkład klas ryzyka;
- akapity analityczne o bezpieczeństwie: warstwowy model obrony, higiena obrazów, podatności warstwy
  aplikacyjnej, priorytetyzacja napraw, cykliczność skanowania i higiena rejestru obrazów;
- objętość sprawozdania wzrosła z 24 do 34 stron (treść, bez powiększania zrzutów).

## Uzupełnienie — brakujące punkty książki
- pozostałe metody instalacji Dockera wykonane realnie, każda w osobnym kontenerze
  dystrybucji: oficjalne repozytorium (Debian, Fedora, Rocky Linux), pakiet `docker.io`,
  instalacja „z paczki" (`dpkg`/`rpm`) oraz pliki binarne (statyczne archiwum);
- typowe błędy instalacji (rozdz. 2.8) odtworzone i udokumentowane: brak uruchomionej
  usługi, zduplikowane repozytorium, brak uprawnień do gniazda — wraz z naprawą;
- podrozdział opisowy „Obrazy linuksowe a obrazy Windows" (rozdz. 3.4);
- test łączności `fping` wykonany pomyślnie — kontener odnaleziony po nazwie w sieci
  użytkownika (adnotacja o niepowodzeniu usunięta, odstępstwo zawężone do lustra Kali);
- punkt reCAPTCHA w DVWA (rozdz. 7.4): lokalizacja i stan pól klucza w `config.inc.php`;
- przebieg ataków obok dotychczasowego skutku: moduły i ładunki Metasploitable2
  (sekcja 15) oraz ładunki Juice Shop — SQL injection i DOM XSS (sekcja 16);
- tabela zgodności (19.1) i zestawienie odstępstw (20) zaktualizowane;
- objętość sprawozdania wzrosła z 34 do 38 stron.
