[English](README.md) | **Polski**

# Laboratorium cyberbezpieczeństwa w Dockerze

![Skan z 4 grudnia 2026 jako film: skaner wysyła zapytania przez sieć Dockera, 19 portów celu zapala się w kolorze najgorszego znalezionego problemu, lista zapełnia się 504 prawdziwymi wynikami](docs/assets/banner.gif)

[![CI](https://github.com/hapole0n/cbsa_2026_docker_lab_pollub/actions/workflows/ci.yml/badge.svg)](https://github.com/hapole0n/cbsa_2026_docker_lab_pollub/actions/workflows/ci.yml)
[![Kod: MIT](https://img.shields.io/badge/kod-MIT-000080)](LICENSE-CODE)
[![Sprawozdanie: wszelkie prawa zastrzeżone](https://img.shields.io/badge/sprawozdanie-wszelkie%20prawa%20zastrze%C5%BCone-808080)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-008080)](pyproject.toml)

W grudniu 2026 postawiłem na zajęcia laboratorium bezpieczeństwa w Dockerze: Metasploitable2, czyli maszynę celowo podatną na ataki, Kali Linux, dwie podatne aplikacje webowe i skaner Greenbone. Jeden skan Metasploitable2 trwał godzinę i naliczył **601 wyników**. Program `gvmreport` z tego repozytorium porządkuje taki raport. W pliku z zajęć najpierw znajduje lukę: filtr eksportu odciął 97 wyników najgorszej klasy. Z pozostałych 504 zostawia **55 różnych i pewnych**, a wszystkie podatności układa w 12 napraw w kolejności pracy.

Film na górze odtwarza prawdziwą godzinę skanu: każdy wynik pojawia się w chwili zapisanej w raporcie, a procenty pochodzą z logu.

![Osiem zrzutów ekranu z zajęć otwieranych po kolei: Kali przez VNC, DVWA, WordPress, panel Greenbone, cel, trwający skan, 255 z 601 wyników, Juice Shop](docs/assets/tour.webp)

## Od 601 wyników do 12 napraw

![601 kolorowych kafelków, po jednym na wynik, spada do czterech pudełek; pozostałe 55 układa się w rzędy według napraw](docs/assets/sieve.gif)

| Krok | Zostaje | Co odpada |
|---|---:|---|
| Naliczone przez skan | 601 | |
| W wyeksportowanym pliku | 504 | 97 wyników klasy Critical, bo filtr eksportu `levels=hmlg` nie ma dla nich litery |
| Podatności | 352 | 152 wyniki klasy Log, które mówią tylko, co działa na maszynie |
| Różne | 310 | 35 powtórzonych dla drugiej nazwy hosta i 7 dla drugiej kopii jQuery |
| Pewne | 55 | 255 z jakością wykrycia poniżej 70 %, czyli domyślnego progu skanera |

Tych 97 wyników Critical brakuje w obu plikach z zajęć. Na stronie skanera 14 z nich przeszło próg 70 %, więc trzeba by je obejrzeć w pierwszej kolejności. Program ich nie odzyska, ale ostrzega o luce, a nowe `make scan` pobiera wszystkie klasy.

## Na ile skaner jest pewny

![Wyniki według jakości wykrycia: 254 z 310 opiera się na wersji podanej przez usługę](docs/assets/evidence.png)

Każdy wynik ma dwie liczby. Ocena CVSS mówi, jak groźna byłaby podatność, a jakość wykrycia (QoD), skąd skaner o niej wie. W tym raporcie wszystkie 17 wyników z oceną powyżej 8,1 ma QoD 30 %: skaner odczytał wersję usługi i sprawdził ją na liście. Dystrybucje często naprawiają starą wersję i zostawiają jej numer, dlatego takie wyniki trzeba najpierw sprawdzić na maszynie.

W sprawozdaniu z zajęć wszystko od 70 % nazwałem "potwierdzonym aktywnie". Według skali skanera znaczy to dopiero 95 % i więcej, a takich wyników jest 20 z 55.

## Kolejność pracy

![Dwanaście napraw i liczba wyników, które zamyka każda z nich](docs/assets/plan.png)

Najpierw idą naprawy, które zamykają pewny wynik klasy High, dalej decyduje liczba pewnych wyników. Nowa konfiguracja TLS w dwóch usługach zamyka 21 pewnych wyników. Aktualizacja PHP zamyka ich 103, ale pewny jest tylko jeden. Ustawienia dla każdej naprawy i lista 55 wyników są w pliku [docs/FIXES.md](docs/FIXES.md) (po angielsku).

Te liczby są policzone z jednej listy. Metasploitable2 to maszyna do ćwiczeń i nikt jej nie naprawiał, więc nie ma drugiego skanu ani wykresu przed i po. Dla prawdziwego serwera `gvmreport diff przed.xml po.xml` pokazuje, co jest nowe, co zniknęło i co się zmieniło. Mówi też, kiedy dwóch plików nie da się porównać, tak jak tych z zajęć, które pochodzą z jednego skanu:

![Polecenia summary, plan i diff w terminalu z ich prawdziwym wynikiem](docs/assets/console.gif)

## Godzina skanu

![Wyniki według klas przez 60 minut i postęp z logu](docs/assets/hour.png)

Pierwsza podatność pojawiła się po 9 minutach. W ciągu siedmiu minut, od 25. minuty, skaner zapisał 330 z 504 wyników, a po 33. minucie już tylko 27. Trzy testy przekroczyły limit czasu. Jeden z nich szuka backdoora na porcie 1524, a na liście nmap z zajęć ten port odpowiada znakiem zachęty powłoki roota. `gvmreport summary` wypisuje takie testy jako NOT TESTED.

## Laboratorium

```mermaid
flowchart TB
    YOU["twoja przeglądarka, tylko 127.0.0.1"] --> WEB
    subgraph GB["sieć Greenbone"]
        WEB["strona, port 443"] --> GVMD["gvmd: zadania i raporty"]
        GVMD --> DB[("baza danych")]
    end
    GVMD -- gniazdo --> OSPD["ospd-openvas: skaner"]
    subgraph LAB["cbsa-lab: sieć wewnętrzna, bez wyjścia i bez otwartych portów"]
        MS["metasploitable"]
        DVWA["dvwa"]
        JS["juice-shop"]
        PROBE["probe: nmap, healthcheck"]
    end
    OSPD -- zapytania --> MS
    PROBE --> MS
    PROBE --> DVWA
    PROBE --> JS
```

- Cele mają przypięte skróty (digest). To te same obrazy co na zajęciach, test porównuje skróty z logami.
- Sieć `cbsa-lab` jest wewnętrzna: kontenery widzą tylko siebie nawzajem.
- W obu sieciach jest tylko `ospd-openvas`. Plik compose od Greenbone jest pobierany z ustalonego commita ich dokumentacji, a jego suma kontrolna jest sprawdzana przed użyciem.
- Stare obrazy nie mają narzędzi do healthchecka. Kontener `probe` pyta wszystkie trzy cele przez sieć, więc `docker compose up --wait` kończy się, gdy odpowiedzą.
- Polecenie skanu zna tylko trzy cele z tego laboratorium. Każdy inny adres odrzuca przed wysłaniem polecenia.

## Co poszło nie tak i co się zmieniło

| Gdzie | Co się stało | Teraz |
|---|---|---|
| Eksport raportu | `levels=hmlg` pominął 97 wyników Critical | `make scan` pobiera `chmlg`, a `summary` i `diff` ostrzegają o brakujących klasach |
| Sieci z zajęć | `docker network create` bez `--internal`: podatne maszyny miały dostęp do internetu | `internal: true`, pilnuje tego test |
| Otwarte porty | `-p 80:80` wystawiło DVWA na wszystkich adresach maszyny, WordPress tak samo na 8080 | żaden cel nie ma otwartego portu, `make view` udostępnia dwie strony na 127.0.0.1 |
| nmap | bez `-p-` sprawdza 1000 portów: zabrakło 3632, 6697 i 8787, a skaner ma wyniki dla wszystkich trzech | `make inventory` sprawdza wszystkie 65535 |
| WordPress z zajęć | obrazy `latest`, hasła w pliku, WordPress startuje, zanim baza jest gotowa | [lab/wordpress.yaml](lab/wordpress.yaml): ustalone wersje, losowe hasła w `lab/.env`, healthchecki |
| Liczenie | plik wymienia 352 podatności, z tego 42 po raz drugi | każda podatność raz: adres, port i numer testu |
| Nowy czytnik wyników nmap | usługa bez wersji zabierała następny wiersz i znikały porty 513, 1099 i 2121. Wyszło to przy porównaniu ze skanerem | test oczekuje wszystkich 21 portów |

## Uruchomienie

Do raportu wystarczy Python:

```bash
git clone https://github.com/hapole0n/cbsa_2026_docker_lab_pollub.git
cd cbsa_2026_docker_lab_pollub
python3 -m venv .venv && . .venv/bin/activate
pip install -e ".[test,charts]"
gvmreport summary logi/faza13_report_full.xml
gvmreport plan logi/faza13_report_full.xml --steps
gvmreport ports logi/faza06_full.txt logi/faza13_report_full.xml
pytest
```

Pozostałe polecenia to `list`, `cves`, `hosts`, `json` i `charts`. Z opcją `--markdown` tabele są gotowe do wklejenia w Markdown, a `--min-qod 70` zostawia tylko pewne wyniki.

Laboratorium wymaga Dockera z Compose i programu make:

```bash
make up          # trzy cele i probe
make inventory   # nmap na wszystkich portach, out/nmap.xml
make scanner     # Greenbone: 19 obrazów, na zajęciach 8,7 GB, pierwsze ładowanie trwało półtorej godziny
make scan        # na zajęciach godzina, raport trafia do out/
make report      # tabele i wykresy najnowszego raportu
make down
```

**Co nie było uruchomione.** Przy tej wersji nie było Dockera. Pliki compose sprawdziło `docker compose config`, pliki Dockerfile hadolint, a skrypt shellcheck. Skrypt i polecenia skanu sprawdzają testy, w których atrapa polecenia `docker` odpowiada jak serwer. Żaden kontener z `lab/` nie był jeszcze uruchomiony, więc któryś healthcheck może potrzebować więcej czasu, niż dostał. Workflow [Laboratory](.github/workflows/lab.yml) uruchamia cele na GitHubie, gdy ktoś go włączy. Polecenia z zajęć były uruchomione, ich wynik jest w `logi/`.

## Struktura

```text
src/gvmreport/   parse, model, plan, compare, ports, charts, scan, wiersz poleceń
tests/           86 testów, większość na dwóch raportach z zajęć
lab/             pliki compose, skrypt, obraz probe
docs/FIXES.md    dwanaście napraw z ustawieniami i lista 55 pewnych wyników
logi/            wyniki poleceń i dwa raporty XML, od 4 do 14 grudnia 2026
zrzuty/          21 zrzutów ekranu
sprawozdanie/    sprawozdanie z zajęć: PDF, 38 stron, i program, który je tworzy
docker/ compose/ pliki Dockerfile i plik WordPressa z zajęć, bez zmian
tools/           results.json, wykresy i filmy
```

Liczby z tej strony są w [results.json](results.json), zapisuje go `python tools/results.py`. Obrazki wymagają `pip install -e ".[pictures]"` i `make pictures`.

## Ograniczenia

- To jeden skan jednej maszyny. Metasploitable2 pochodzi z 2012 roku i ma dużo więcej otwartych usług niż zwykły serwer.
- Reguły, które łączą wyniki z naprawami, powstały dla tego raportu. W innym więcej wyników może trafić pod "Look at it one by one".
- Podatność liczy się raz na port. Dwie kopie tej samej starej biblioteki na jednym serwerze WWW to jeden wynik.
- Ustawienia w `docs/FIXES.md` pochodzą z raportu i z dokumentacji programów. Nie były sprawdzone na celu.
- Sprawozdanie z zajęć pokazuje, jak potwierdzono cztery podatności na własnym celu. W nowej części nie ma poleceń ataku.

Pomysły na później: drugi skan po naprawach na maszynie, którą da się naprawić, obrazy Greenbone przypięte skrótami (`make lock` jest gotowe), skan wszystkich trzech celów.

## O projekcie

Przedmiot Cyberbezpieczeństwo systemów automatyki, Politechnika Lubelska, jesień 2026. Ćwiczenie opiera się na książce K. Godzisza *Laboratorium cyberbezpieczeństwa w Dockerze. Zrób to sam*. [Sprawozdanie](sprawozdanie/CBSA_IZIwE_IP_2.3_Kropyva_Sroda_0800.pdf) jest po polsku.

Logi, zrzuty ekranu, pliki Dockerfile i sprawozdanie trafiły do repozytorium od 5 do 14 grudnia 2026. Cała reszta jest z 27 grudnia 2026, czyli z dnia, w którym powstała.

Podatne obrazy należy uruchamiać tylko w zamkniętej sieci i skanować wyłącznie własne maszyny.

Sprawozdanie, logi i zrzuty ekranu pozostają na warunkach z pliku [LICENSE](LICENSE), wszelkie prawa zastrzeżone. Nowy kod jest na [licencji MIT](LICENSE-CODE), a czcionki w `tools/style/fonts` na licencji [SIL Open Font License](tools/style/fonts/OFL.txt). Obrazy Dockera i programy widoczne na zrzutach należą do swoich autorów.

Kontakt: mail@kropyva.com
