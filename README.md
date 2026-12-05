<a id="readme-top"></a>

<div align="center">

[![Sprawozdanie: PDF, 24 strony](https://img.shields.io/badge/sprawozdanie-PDF%2C_24_strony-8A2B0E?style=for-the-badge)](sprawozdanie/CBSA_IZIwE_IP_2.3_Kropyva_Sroda_0800.pdf)
![Politechnika Lubelska: WEiI](https://img.shields.io/badge/Politechnika_Lubelska-WEiI-1C2F7A?style=for-the-badge)
![CBSA 2026/2027](https://img.shields.io/badge/CBSA-2026%2F2027-2F6F6F?style=for-the-badge)
![Grupa IZIwE IP 2.3](https://img.shields.io/badge/grupa-IZIwE_IP_2.3-1C2F7A?style=for-the-badge)
[![Licencja: wszelkie prawa zastrzeżone](https://img.shields.io/badge/licencja-wszelkie_prawa_zastrze%C5%BCone-lightgrey?style=for-the-badge)](LICENSE)

</div>

<br />
<div align="center">
  <img src="docs/readme/banner.png" alt="CBSA — Laboratorium cyberbezpieczeństwa w Dockerze" width="860">

  <p align="center">
    <strong>Sprawozdanie z laboratorium Cyberbezpieczeństwo systemów automatyki: od instalacji silnika Docker, przez obrazy, sieci i woluminy, po skaner podatności Greenbone i analizę celowo podatnych systemów i aplikacji — razem z logami konsoli, plikami Dockerfile i zrzutami ekranu.</strong>
    <br />
    <br />
    <a href="sprawozdanie/CBSA_IZIwE_IP_2.3_Kropyva_Sroda_0800.pdf"><strong>Otwórz sprawozdanie (PDF) »</strong></a>
    <br />
    <br />
    <a href="docker">Pliki Dockerfile</a>
    &nbsp;|&nbsp;
    <a href="compose/compose.yaml">compose.yaml</a>
    &nbsp;|&nbsp;
    <a href="logi">Logi konsoli</a>
    &nbsp;|&nbsp;
    <a href="zrzuty">Zrzuty ekranu</a>
  </p>
</div>

<details>
  <summary><strong>Spis treści</strong></summary>
  <ol>
    <li><a href="#szybki-start">Szybki start</a></li>
    <li>
      <a href="#o-projekcie">O projekcie</a>
      <ul>
        <li><a href="#najwazniejsze-wyniki">Najważniejsze wyniki</a></li>
        <li><a href="#zbudowano-z">Zbudowano z</a></li>
      </ul>
    </li>
    <li><a href="#zakres-cwiczenia">Zakres ćwiczenia</a></li>
    <li><a href="#przyklady">Przykłady (zrzuty ekranu)</a></li>
    <li><a href="#struktura-repozytorium">Struktura repozytorium</a></li>
    <li>
      <a href="#odtworzenie">Odtworzenie</a>
      <ul>
        <li><a href="#wymagania">Wymagania</a></li>
        <li><a href="#obrazy-i-kontenery">Obrazy i kontenery</a></li>
        <li><a href="#sprawozdanie-pdf">Sprawozdanie PDF</a></li>
      </ul>
    </li>
    <li><a href="#bezpieczenstwo">Bezpieczeństwo</a></li>
    <li><a href="#proces-rozwoju">Proces rozwoju</a></li>
    <li><a href="#zrealizowane-etapy">Zrealizowane etapy</a></li>
    <li><a href="#licencja">Licencja</a></li>
    <li><a href="#wykorzystane-zasoby">Wykorzystane zasoby</a></li>
    <li><a href="#kontakt">Kontakt</a></li>
  </ol>
</details>

<a id="szybki-start"></a>

### Szybki start

```bash
git clone https://github.com/hapole0n/cbsa_2026_docker_lab_pollub.git
cd cbsa_2026_docker_lab_pollub/compose
docker compose up -d        # WordPress + MySQL, instalator: http://localhost:8080
```

Sprawozdanie: [`sprawozdanie/CBSA_IZIwE_IP_2.3_Kropyva_Sroda_0800.pdf`](sprawozdanie/CBSA_IZIwE_IP_2.3_Kropyva_Sroda_0800.pdf). Budowanie pozostałych obrazów i samego PDF: rozdział [Odtworzenie](#odtworzenie).

<a id="o-projekcie"></a>

## O projekcie

![Podgląd sprawozdania: strona tytułowa, listingi instalacji Dockera, stos Greenbone i analiza podatności](docs/readme/podglad.png)

Ćwiczenie polegało na samodzielnym przejściu przez kolejne zagadnienia książki K. Godzisza *Laboratorium cyberbezpieczeństwa w Dockerze. Zrób to sam* i zbudowaniu na tej podstawie wydzielonego laboratorium do nauki cyberbezpieczeństwa. Rozdziały 2–14 książki odpowiadają sekcjom 4–16 sprawozdania, a dodatki A–C — sekcjom 17 i 18.

Wszystko działa w kontenerach na maszynie wirtualnej z Ubuntu 20.04.6 LTS i silnikiem Docker 28.1.1. Rolę celów pełnią systemy treningowe celowo pozbawione zabezpieczeń: **Metasploitable2** i **DVWA** w osobnej sieci użytkownika `nauka` oraz **OWASP Juice Shop** jako osobny kontener (port 3000). Stanowiskiem narzędziowym jest **Kali Linux** (również z pulpitem XFCE przez VNC), a podatności wyszukuje skaner **Greenbone Community Edition**. Nacisk położono na zrozumienie mechanizmów i obronę: podatności opisano według schematu *podatność → charakter → skutek → zalecana naprawa*.

<a id="najwazniejsze-wyniki"></a>

### Najważniejsze wyniki

- **Kontener to odizolowany proces, nie maszyna wirtualna:** wewnątrz kontenera Kali i na hoście widać to samo jądro `5.15.0-139-generic` (sekcja 6).
- **Własna sieć użytkownika** daje wbudowane rozwiązywanie nazw: `nmap` znajduje cel po nazwie, a WordPress łączy się z bazą po nazwie usługi (sekcje 8 i 13).
- **Inwentaryzacja usług** Metasploitable2 poleceniem `nmap -sV`: 21 otwartych portów, wiele przestarzałych wersji (sekcja 8).
- **Greenbone:** 196 390 testów NVT; na Metasploitable2 255 z 601 wyników przy filtrze `min_qod=70`, w tym 14 krytycznych, 14 wysokich, 66 średnich, 9 niskich i 152 informacyjne (Log); najwyższa ocena 10,0 (sekcje 14–15).
- **OWASP Juice Shop:** obejście logowania przez wstrzyknięcie SQL oraz DOM XSS w polu wyszukiwania — mechanizm i zalecana obrona (sekcja 16).
- **DockerHub:** własny obraz `cebularz2005/nmap` opublikowany i pobrany ponownie — skrót obrazu (digest) przy wysyłaniu i pobieraniu jest ten sam (sekcja 17).

<a id="zbudowano-z"></a>

### Zbudowano z

[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Docker Compose](https://img.shields.io/badge/Docker_Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docs.docker.com/compose/)
[![Ubuntu](https://img.shields.io/badge/Ubuntu_20.04-E95420?style=for-the-badge&logo=ubuntu&logoColor=white)](https://ubuntu.com/)
[![Kali Linux](https://img.shields.io/badge/Kali_Linux-557C94?style=for-the-badge&logo=kalilinux&logoColor=white)](https://www.kali.org/)
[![Greenbone](https://img.shields.io/badge/Greenbone_%28OpenVAS%29-66C430?style=for-the-badge)](https://greenbone.github.io/docs/latest/)
[![Metasploitable2](https://img.shields.io/badge/Metasploitable2-2A2A2A?style=for-the-badge)](https://docs.rapid7.com/metasploit/metasploitable-2/)
[![DVWA](https://img.shields.io/badge/DVWA-8A2B0E?style=for-the-badge)](https://github.com/digininja/DVWA)
[![OWASP Juice Shop](https://img.shields.io/badge/OWASP_Juice_Shop-000000?style=for-the-badge&logo=owasp&logoColor=white)](https://owasp.org/www-project-juice-shop/)
[![WordPress](https://img.shields.io/badge/WordPress-21759B?style=for-the-badge&logo=wordpress&logoColor=white)](https://wordpress.org/)
[![MySQL](https://img.shields.io/badge/MySQL-4479A1?style=for-the-badge&logo=mysql&logoColor=white)](https://www.mysql.com/)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![ReportLab](https://img.shields.io/badge/ReportLab-PDF-1C2F7A?style=for-the-badge)](https://www.reportlab.com/opensource/)

<p align="right">(<a href="#readme-top">powrót na górę</a>)</p>

<a id="zakres-cwiczenia"></a>

## Zakres ćwiczenia

| Rozdział książki | Sekcja sprawozdania | Materiały w repozytorium |
|---|:---:|---|
| 1. Czym jest Docker | 2 | — (wprowadzenie teoretyczne) |
| 2. Instalacja Dockera | 4 | `logi/faza02_*` |
| 3. Obrazy Dockera | 5 | `logi/faza03_full.txt` |
| 4. Kontenery | 6 | `logi/faza04_full.txt` |
| 5. Sieci kontenerowe | 7 | `logi/faza05_full.txt` |
| 6. Metasploitable2 w wydzielonej sieci | 8 | `logi/faza06_full.txt` |
| 7. DVWA — porty i kopiowanie plików | 9 | `logi/faza07_*`, `zrzuty/faza07_*` |
| 8. Kontener Kali z pulpitem graficznym | 10 | `logi/faza08_*`, `zrzuty/faza08_vnc.jpg` |
| 9. Własny obraz z pliku Dockerfile | 11 | [`docker/kali-my-image`](docker/kali-my-image/Dockerfile), `logi/faza09_*`, `zrzuty/faza09_apache.png` |
| 10. Woluminy | 12 | [`docker/nmap`](docker/nmap/Dockerfile), `logi/faza10.txt` |
| 11. Aplikacja wielokontenerowa (WordPress) | 13 | [`compose/compose.yaml`](compose/compose.yaml), `zrzuty/faza11_wordpress.png` |
| 12. Skaner podatności Greenbone | 14 | `logi/faza12_*`, `zrzuty/faza12_*` |
| 13. Raport GVM i analiza podatności | 15 | `logi/faza13_*`¹, `zrzuty/faza13_*` |
| 14. OWASP Juice Shop | 16 | `logi/faza14_*`, `zrzuty/faza14_*` |
| Dodatek A — DockerHub | 17 | `logi/faza15_*`, `sprawozdanie/rysunki/faza15_dockerhub_*` |
| Dodatki B i C — narzędzia i CTF | 18 | — |

¹ Raporty XML (`logi/faza13_report.xml`, `logi/faza13_report_full.xml`) wyeksportowano z filtrami `levels=hml` i `levels=hmlg`, czyli bez klasy Critical — nie ma w nich 14 wyników krytycznych. Pełny rozkład klas pokazuje `zrzuty/faza13_report_results.png` i tabela 15.1 sprawozdania.

Pełne zestawienie zgodności z książką i lista odstępstw od wersji książkowej (Ubuntu 20.04, klucz w `/etc/apt/keyrings`, aktualny plik Compose Greenbone, HTTPS i automatycznie tworzone konto admin w GSA, zapasowe lustro Kali, profil `seccomp`, test łączności `nmap` i `getent` zamiast `fping`) — sekcje 19 i 20 sprawozdania.

<p align="right">(<a href="#readme-top">powrót na górę</a>)</p>

<a id="przyklady"></a>

## Przykłady (zrzuty ekranu)

<table>
  <tr>
    <td width="50%" valign="top"><img src="zrzuty/faza13_report_results.png" alt="Widok Results w Greenbone"><br /><sub><b>Greenbone — widok Results:</b> rozkład klas ryzyka i najpoważniejsze podatności Metasploitable2</sub></td>
    <td width="50%" valign="top"><img src="zrzuty/faza08_vnc.jpg" alt="Pulpit Kali Linux udostępniony przez VNC"><br /><sub><b>Kali Linux w kontenerze:</b> pulpit XFCE udostępniony przez VNC</sub></td>
  </tr>
  <tr>
    <td width="50%" valign="top"><img src="zrzuty/faza14_scoreboard.png" alt="Score Board w OWASP Juice Shop"><br /><sub><b>OWASP Juice Shop:</b> ukryta tablica postępu Score Board</sub></td>
    <td width="50%" valign="top"><img src="zrzuty/faza11_wordpress.png" alt="Instalator WordPress"><br /><sub><b>Docker Compose:</b> instalator WordPress z bazą MySQL (port 8080)</sub></td>
  </tr>
</table>

Wszystkie zrzuty ekranu w katalogu [`zrzuty/`](zrzuty):

| Plik | Co pokazuje | W sprawozdaniu |
|---|---|:---:|
| `faza07_login.png`, `faza07_main.png` | DVWA: ekran logowania i strona główna aplikacji | rys. 9.1 |
| `faza07_setup.png` | DVWA: Setup Check — funkcja `allow_url_include` wyłączona | rys. 9.2 |
| `faza08_vnc.jpg` | pulpit Kali Linux (XFCE) udostępniony przez VNC | rys. 10.1 |
| `faza09_apache.png` | domyślna strona Apache z obrazu `kali-my-image` (port 8080) | rys. 11.1 |
| `faza11_wordpress.png` | instalator WordPress uruchomiony przez Docker Compose (port 8080) | rys. 13.1 |
| `faza12_login.png`, `faza12_dashboard.png` | Greenbone Security Assistant: logowanie i panel NVTs by Severity Class | rys. 14.2 |
| `faza12_target_form.png`, `faza12_task_form.png` | definicja celu (New Target) i zadania skanowania (New Task) | rys. 14.3 |
| `faza12_task_running.png` | lista zadań — skan celu w trakcie wykonywania | rys. 14.4 |
| `faza12_target_list.png`, `faza12_task_list.png` | listy celów i zadań w GSA | rys. 14.5 |
| `faza13_report_info.png`, `faza13_report_os.png` | podsumowanie raportu i rozpoznany system celu (Ubuntu 8.04) | rys. 15.1 |
| `faza13_report_results.png` | widok Results — rozkład klas ryzyka | rys. 15.2 |
| `faza14_katalog.png`, `faza14_scoreboard.png` | Juice Shop: katalog sklepu i tablica Score Board | rys. 16.1 |
| `faza14_login.png` | Juice Shop: ekran logowania (cel wstrzyknięcia SQL) | rys. 16.2 |
| `faza14_sqli.png`, `faza14_xss.png` | skutek wstrzyknięcia SQL i wykonany skrypt DOM XSS | rys. 16.3 |

<p align="right">(<a href="#readme-top">powrót na górę</a>)</p>

<a id="struktura-repozytorium"></a>

## Struktura repozytorium

```
.
├── sprawozdanie/
│   ├── CBSA_IZIwE_IP_2.3_Kropyva_Sroda_0800.pdf   # sprawozdanie (24 strony)
│   ├── generuj_sprawozdanie.py                    # treść sprawozdania
│   ├── uklad.py                                   # układ strony, listingi, tabele i schematy
│   └── rysunki/                                   # zrzuty ekranu po kadrowaniu i logo WEiI
├── docker/                                        # Dockerfile: kali-my-image, nmap, apache-ubuntu
├── compose/compose.yaml                           # WordPress + MySQL
├── logi/                                          # surowe logi konsoli i raporty GVM (XML)
├── zrzuty/                                        # pełne zrzuty ekranu interfejsów webowych i pulpitu Kali
├── docs/readme/                                   # grafiki do tego README
└── CHANGELOG.md                                   # dziennik rozwoju projektu (etapy)
```

<p align="right">(<a href="#readme-top">powrót na górę</a>)</p>

<a id="odtworzenie"></a>

## Odtworzenie

<a id="wymagania"></a>

### Wymagania

- Docker Engine z wtyczką Compose (w ćwiczeniu: Docker 28.1.1 na Ubuntu 20.04.6 LTS);
- do zbudowania PDF: Python 3 z pakietami `reportlab` i `pillow`.

<a id="obrazy-i-kontenery"></a>

### Obrazy i kontenery

```bash
docker build -t kali-my-image docker/kali-my-image/   # Kali z narzędziami i serwerem Apache (sekcja 11)
docker build -t nmap docker/nmap/                     # jednorazowy skaner nmap (sekcje 12 i 17)
cd compose && docker compose up -d                    # WordPress + MySQL na porcie 8080 (sekcja 13)
```

Obraz `kali-my-image` korzysta z zapasowego lustra Kali — w czasie ćwiczenia oficjalne lustra zwracały błąd HTTP 503 (szczegóły w komentarzu w pliku Dockerfile). Plik `docker/apache-ubuntu/Dockerfile` to dodatkowy obraz Ubuntu z serwerem Apache, nieopisany w sprawozdaniu.

<a id="sprawozdanie-pdf"></a>

### Sprawozdanie PDF

```bash
pip install reportlab pillow
cd sprawozdanie
python generuj_sprawozdanie.py      # na Linuksie i macOS: python3 → CBSA_IZIwE_IP_2.3_Kropyva_Sroda_0800.pdf
```

Czcionki: Times New Roman i Courier New (Windows, macOS); na Linuksie zastępczo Liberation Serif i Liberation Mono (pakiet `fonts-liberation`).

<p align="right">(<a href="#readme-top">powrót na górę</a>)</p>

<a id="bezpieczenstwo"></a>

## Bezpieczeństwo

- Metasploitable2, DVWA i OWASP Juice Shop są **celowo podatne** — należy je uruchamiać wyłącznie w odizolowanej sieci laboratoryjnej, bez portów wystawionych do internetu.
- Hasła w `compose/compose.yaml` i w logach (baza WordPressa, domyślne konta Metasploitable2) to **hasła laboratoryjne**, używane tylko w ćwiczeniu.
- Skany i ćwiczenia ataków kierowano wyłącznie do kontenerów uruchomionych w maszynie wirtualnej laboratorium (wewnętrzne sieci Dockera); żadnych systemów zewnętrznych nie skanowano. Analiza podatności ma charakter edukacyjny i skupia się na obronie (sekcje 15–16).

<p align="right">(<a href="#readme-top">powrót na górę</a>)</p>

<a id="proces-rozwoju"></a>

## Proces rozwoju

Projekt realizowano **etapami**, dokumentując każdy krok — od podstaw konteneryzacji, przez cele treningowe i skaner Greenbone, aż po gotowe sprawozdanie. Pełny dziennik rozwoju, z kolejnymi kamieniami milowymi i zakresem każdego z nich, zawiera plik [`CHANGELOG.md`](CHANGELOG.md).

Każdy etap potwierdzają materiały w repozytorium: surowe logi konsoli (`logi/`), zrzuty ekranu (`zrzuty/`), pliki `Dockerfile` i `compose.yaml` oraz źródła generatora sprawozdania — praca prowadzona była krok po kroku, a nie jednorazowo.

<p align="right">(<a href="#readme-top">powrót na górę</a>)</p>

<a id="zrealizowane-etapy"></a>

## Zrealizowane etapy

- [x] Instalacja silnika Docker z oficjalnego repozytorium i praca bez uprawnień administratora
- [x] Obrazy, cykl życia kontenerów, sieci i woluminy
- [x] Metasploitable2 i DVWA w wydzielonej sieci użytkownika
- [x] Kali Linux z pulpitem XFCE udostępnionym przez VNC
- [x] Własne obrazy z plików Dockerfile i aplikacja WordPress w Docker Compose
- [x] Greenbone Community Edition: synchronizacja feedów, skan celu i raport
- [x] OWASP Juice Shop: wstrzyknięcie SQL i DOM XSS — mechanizm i obrona
- [x] Publikacja obrazu `cebularz2005/nmap` w DockerHub
- [ ] Test łączności narzędziem `fping` — nieudana doinstalacja w obrazie Kali (sekcja 7); rozwiązywanie nazw potwierdzono narzędziami `nmap` i `getent` (sekcje 8 i 13)

<p align="right">(<a href="#readme-top">powrót na górę</a>)</p>

<a id="licencja"></a>

## Licencja

**Licencja projektu:** [`LICENSE`](LICENSE) — Copyright © 2026 Oleh Kropyva, wszelkie prawa zastrzeżone; materiały udostępniono wyłącznie do wglądu i oceny w ramach przedmiotu „Cyberbezpieczeństwo systemów automatyki”. Obrazy Dockera i aplikacje zewnętrzne (Kali Linux, Metasploitable2, DVWA, OWASP Juice Shop, Greenbone, WordPress, MySQL) podlegają licencjom swoich autorów; logo WEiI jest własnością Politechniki Lubelskiej.

<p align="right">(<a href="#readme-top">powrót na górę</a>)</p>

<a id="wykorzystane-zasoby"></a>

## Wykorzystane zasoby

- K. Godzisz, *Laboratorium cyberbezpieczeństwa w Dockerze. Zrób to sam* — rozdziały 1–14 i dodatki A–C.
- Dokumentacja Dockera: [instalacja na Ubuntu](https://docs.docker.com/engine/install/ubuntu/), [Docker Compose](https://docs.docker.com/compose/).
- [Greenbone Community Edition — dokumentacja](https://greenbone.github.io/docs/latest/).
- [OWASP Juice Shop](https://owasp.org/www-project-juice-shop/), [DVWA](https://github.com/digininja/DVWA), [Metasploitable2](https://docs.rapid7.com/metasploit/metasploitable-2/).
- [Oficjalne obrazy Kali Linux dla Dockera](https://www.kali.org/docs/containers/official-kalilinux-docker-images/).
- **Układ tego README:** [Best-README-Template](https://github.com/othneildrew/Best-README-Template).

<p align="right">(<a href="#readme-top">powrót na górę</a>)</p>

<a id="kontakt"></a>

## Kontakt

- **Autor:** Oleh Kropyva — grupa IZIwE IP 2.3, Wydział Elektrotechniki i Informatyki, Politechnika Lubelska
- **Prowadzący:** dr hab. inż. A. Smolarz
- **Repozytorium:** [github.com/hapole0n/cbsa_2026_docker_lab_pollub](https://github.com/hapole0n/cbsa_2026_docker_lab_pollub)

<p align="right">(<a href="#readme-top">powrót na górę</a>)</p>
