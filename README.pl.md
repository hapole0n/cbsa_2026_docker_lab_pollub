[English](README.md) | **Polski**

# Laboratorium cyberbezpieczeństwa w Dockerze

![Skan z 4 grudnia 2026 jako film: skaner wysyła zapytania przez sieć Dockera, 19 portów celu zapala się w kolorze najgorszego wyniku z pliku, lista zapełnia się 504 wynikami z pliku](docs/assets/banner.gif)

[![CI](https://github.com/hapole0n/cbsa_2026_docker_lab_pollub/actions/workflows/ci.yml/badge.svg)](https://github.com/hapole0n/cbsa_2026_docker_lab_pollub/actions/workflows/ci.yml)
[![Kod: MIT](https://img.shields.io/badge/kod-MIT-000080)](LICENSE-CODE)
[![Sprawozdanie: wszelkie prawa zastrzeżone](https://img.shields.io/badge/sprawozdanie-wszelkie%20prawa%20zastrze%C5%BCone-808080)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-008080)](pyproject.toml)

W grudniu 2026 postawiłem na potrzeby studiów laboratorium bezpieczeństwa w Dockerze, w maszynie wirtualnej na własnym komputerze: Metasploitable2, czyli maszynę celowo podatną na ataki, Kali Linux, dwie podatne aplikacje webowe i skaner Greenbone. Jeden skan Metasploitable2 trwał godzinę i naliczył **601 wyników**. Program `gvmreport` z tego repozytorium porządkuje taki raport. W wyeksportowanym pliku najpierw znajduje lukę: filtr eksportu odciął 97 wyników najgorszej klasy. Z pozostałych 504 zostawia **55 różnych i pewnych**, a 310 różnych podatności z pliku układa w 12 napraw.

Film na górze odtwarza prawdziwą godzinę skanu: każdy wynik z pliku pojawia się w chwili zapisanej w raporcie, a procenty pochodzą z logu. Dla 97 utraconych wyników nie ma żadnej godziny, znana jest tylko ich liczba.

![Osiem zrzutów ekranu z grudnia 2026 otwieranych po kolei: Kali przez VNC, DVWA, WordPress, panel Greenbone, cel, trwający skan, 255 z 601 wyników, Juice Shop](docs/assets/tour.webp)

## Od 601 wyników do 12 napraw

![601 kolorowych kafelków, po jednym na wynik, spada do czterech pudełek; pozostałe 55 układa się w rzędy według napraw](docs/assets/sieve.gif)

| Krok | Zostaje | Co odpada |
|---|---:|---|
| Naliczone przez skan | 601 | |
| W wyeksportowanym pliku | 504 | 97 wyników klasy Critical, bo filtr eksportu `levels=hmlg` nie ma dla nich litery |
| Podatności | 352 | 152 wyniki klasy Log, które mówią tylko, co działa na maszynie |
| Różne | 310 | 35 powtórzonych dla drugiej nazwy hosta i 7 dla drugiej kopii jQuery |
| Pewne | 55 | 255 z jakością wykrycia poniżej 70 %, czyli domyślnego progu skanera |

Tych 97 wyników Critical brakuje w obu wyeksportowanych plikach. Na stronie skanera 14 z nich przeszło próg 70 %, więc trzeba by je obejrzeć w pierwszej kolejności. Program ich nie odzyska, ale ostrzega o luce, a nowe `make scan` pobiera wszystkie klasy.

## Na ile skaner jest pewny

![Wyniki według jakości wykrycia: 254 z 310 opiera się na wersji podanej przez usługę](docs/assets/evidence.png)

Każdy wynik ma dwie liczby. Ocena CVSS mówi, jak groźna byłaby podatność, a jakość wykrycia (QoD), skąd skaner o niej wie. W pliku wszystkie 17 wyników z oceną powyżej 8,1 ma QoD 30 %: skaner odczytał wersję usługi i sprawdził ją na liście. Dystrybucje często naprawiają starą wersję i zostawiają jej numer, dlatego takie wyniki trzeba najpierw sprawdzić na maszynie.

W grudniowym sprawozdaniu wszystko od 70 % nazwałem "potwierdzonym aktywnie". Według skali skanera znaczy to dopiero 95 % i więcej, a takich wyników jest 20 z 55.

## Kolejność pracy

![Dwanaście napraw i liczba wyników, które zamyka każda z nich](docs/assets/plan.png)

To kolejność dla tego, co jest w pliku. Wcześniej trzeba zająć się tym, co wiadomo z innych źródeł: Distributed Ruby na porcie 8787 i TWiki na porcie 80, oba z oceną 10,0 na [zrzucie ekranu](zrzuty/faza13_report_results.png), oraz otwartą powłoką roota na porcie 1524 z [listy nmap](logi/faza06_full.txt). Na prawdziwym serwerze otwarta powłoka roota oznacza postawienie maszyny od nowa.

Dalej idą naprawy, które zamykają pewny wynik klasy High, a po nich decyduje liczba pewnych wyników. Nowa konfiguracja TLS w dwóch usługach zamyka 21 pewnych wyników. Aktualizacja PHP zamyka 103 wyniki, ale pewny jest z nich tylko jeden. Ustawienia dla każdej naprawy i lista 55 wyników są w pliku [docs/FIXES.md](docs/FIXES.md) (po angielsku).

Te liczby są policzone z jednej listy. Metasploitable2 to maszyna do ćwiczeń i nikt jej nie naprawiał, więc nie ma drugiego skanu ani wykresu przed i po. Dla prawdziwego serwera `gvmreport diff przed.xml po.xml` pokazuje, co jest nowe, co zniknęło i co się zmieniło. Mówi też, kiedy dwóch plików nie da się porównać, tak jak tych z grudnia, które pochodzą z jednego skanu:

![Polecenia summary, plan i diff w terminalu z ich prawdziwym wynikiem](docs/assets/console.gif)

## Godzina skanu

![Wyniki według klas przez 60 minut i postęp z logu](docs/assets/hour.png)

Pierwsza podatność pojawiła się po 9 minutach. W ciągu siedmiu minut, od 25. minuty, skaner zapisał 330 z 504 wyników, a po 33. minucie już tylko 27. Trzy testy przekroczyły limit czasu. Jeden z nich szuka backdoora na porcie 1524, a na grudniowej liście nmap ten port odpowiada znakiem zachęty powłoki roota. `gvmreport summary` wypisuje takie testy jako NOT TESTED.

## Laboratorium

```mermaid
flowchart TB
    YOU["twoja przeglądarka, tylko 127.0.0.1"] --> WEB
    subgraph GB["sieć Greenbone"]
        WEB["strona, port 443"] --> GVMD["gvmd: zadania i raporty"]
        GVMD --> DB[("baza danych")]
    end
    GVMD -- gniazdo --> OSPD["ospd-openvas: skaner"]
    subgraph LAB["cbsa-lab: sieć wewnętrzna i izolowana, bez otwartych portów"]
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

- Cele mają przypięte skróty (digest). To te same obrazy co w grudniu, test porównuje skróty z logami.
- Sieć `cbsa-lab` jest wewnętrzna, więc nie ma wyjścia do internetu ani do sieci lokalnej. To za mało: komputer, na którym działa Docker, zachowuje w takiej sieci swój adres i cel mógłby sięgnąć do jego usług. Tryb bramy `isolated` usuwa ten adres. Wymaga Docker Engine 28, a przy starszym `make up` się zatrzymuje.
- W dwóch sieciach naraz jest tylko skaner `ospd-openvas`, a na czas działania `make view` także dwa małe kontenery pośredniczące. Plik compose od Greenbone jest pobierany z ustalonego commita ich dokumentacji, a jego suma kontrolna jest sprawdzana przed użyciem.
- Obrazy nie mają własnego healthchecka. Kontener `probe` pyta wszystkie trzy cele przez sieć, więc `docker compose up --wait` kończy się, gdy odpowiedzą.
- Polecenie skanu zna tylko trzy cele z tego laboratorium. Każdy inny adres odrzuca przed wysłaniem polecenia.

## Co poszło nie tak i co się zmieniło

| Gdzie | Co się stało | Teraz |
|---|---|---|
| Eksport raportu | `levels=hmlg` pominął 97 wyników Critical | `make scan` pobiera `chmlg`, a `summary`, `plan` i `diff` ostrzegają o brakujących klasach |
| Sieci z grudnia | `docker network create` bez `--internal`: podatne maszyny miały dostęp do internetu | `internal: true`, pilnuje tego test |
| Pierwsza wersja nowej sieci | samo `internal`: cel mógł sięgnąć do komputera, na którym działa Docker | tryb bramy `isolated`, `make up` wymaga Docker Engine 28 |
| Otwarte porty | `-p 80:80` wystawiło DVWA na wszystkich adresach maszyny, WordPress tak samo na 8080 | żaden cel nie ma otwartego portu, `make view` udostępnia dwie strony na 127.0.0.1 |
| nmap | bez `-p-` sprawdza 1000 portów: zabrakło 3632, 6697 i 8787, a skaner ma wyniki dla wszystkich trzech | `make inventory` sprawdza wszystkie 65535 |
| WordPress z grudnia | obrazy `latest`, hasła w pliku, WordPress startuje, zanim baza jest gotowa | [lab/wordpress.yaml](lab/wordpress.yaml): ustalone wersje, losowe hasła w `lab/.env`, healthchecki |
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

Laboratorium wymaga Docker Engine 28 lub nowszego z Compose i programu make.

> [!WARNING]
> Te trzy systemy są specjalnie podatne na ataki. Uruchamiaj je w maszynie wirtualnej, tak jak w grudniu, nigdy na serwerze ani na komputerze, z którego korzystają inni. Nie wystawiaj żadnego ich portu i nie łącz `cbsa-lab` z inną siecią. Kontenery mają wspólne jądro z komputerem, na którym działają. Skanuj tylko własne maszyny.

```bash
make up          # trzy cele i probe
make inventory   # nmap na wszystkich portach, out/nmap.xml
make scanner     # Greenbone: 19 obrazów, 8,7 GB, w grudniu pierwsze ładowanie trwało półtorej godziny
make scan        # w grudniu godzina, raport trafia do out/
make report      # tabele i wykresy najnowszego raportu
make down
```

**Co nie było uruchomione.** Przy tej wersji nie było serwera Dockera, tylko jego wiersz poleceń. Pliki compose sprawdziło `docker compose config`, pliki Dockerfile hadolint, a skrypt shellcheck. Skrypt i polecenia skanu sprawdzają testy, w których atrapa polecenia `docker` odpowiada jak serwer. Żaden kontener z `lab/` nie był jeszcze uruchomiony: któryś healthcheck może potrzebować więcej czasu, niż dostał, a tryb `isolated` pochodzi z dokumentacji Dockera. Workflow [Laboratory](.github/workflows/lab.yml) uruchamia cele na GitHubie, gdy ktoś go włączy. Polecenia z grudnia były uruchomione, ich wynik jest w `logi/`.

## Struktura

```text
src/gvmreport/   parse, model, plan, compare, ports, charts, scan, wiersz poleceń
tests/           102 testy, większość na dwóch wyeksportowanych raportach
lab/             pliki compose, skrypt, obraz probe
docs/FIXES.md    dwanaście napraw z ustawieniami i lista 55 pewnych wyników
logi/            wyniki poleceń i dwa raporty XML, od 4 do 14 grudnia 2026
zrzuty/          21 zrzutów ekranu
sprawozdanie/    sprawozdanie: PDF, 38 stron, i program, który je tworzy
docker/ compose/ pliki Dockerfile i plik WordPressa z grudnia, bez zmian
tools/           results.json, wykresy i filmy
```

Liczby z tej strony są w [results.json](results.json), zapisuje go `python tools/results.py`. Obrazki wymagają `pip install -e ".[pictures]"` i `make pictures`.

## Ograniczenia

- To jeden skan jednej maszyny. Metasploitable2 pochodzi z 2012 roku i ma dużo więcej otwartych usług niż zwykły serwer.
- Reguły, które łączą wyniki z naprawami, powstały dla tego raportu. W innym więcej wyników może trafić pod "Look at it one by one".
- Podatność liczy się raz na port. Dwie kopie tej samej starej biblioteki na jednym serwerze WWW to jeden wynik.
- Ustawienia w `docs/FIXES.md` pochodzą z raportu i z dokumentacji programów. Nie były sprawdzone na celu.
- Sprawozdanie pokazuje, jak potwierdzono cztery podatności Metasploitable2 i dwie w Juice Shop na własnych celach. W nowej części nie ma poleceń ataku.

Pomysły na później: drugi skan po naprawach na maszynie, którą da się naprawić, obrazy Greenbone przypięte skrótami (`make lock` jest gotowe), skan wszystkich trzech celów.

## O projekcie

Przedmiot Cyberbezpieczeństwo systemów automatyki, Politechnika Lubelska, jesień 2026. Ćwiczenie opiera się na książce K. Godzisza *Laboratorium cyberbezpieczeństwa w Dockerze. Zrób to sam*. [Sprawozdanie](sprawozdanie/CBSA_IZIwE_IP_2.3_Kropyva_Sroda_0800.pdf) jest po polsku.

Wszystko działało w maszynie wirtualnej (VirtualBox) na moim komputerze, a skan odbył się wieczorem 4 grudnia 2026. Logi, zrzuty ekranu, pliki Dockerfile i tekst sprawozdania trafiły do repozytorium od 5 do 14 grudnia 2026. Pakiet, pliki w `lab/`, filmy i wykresy są z 27 grudnia 2026, z poprawkami z 1 stycznia 2027. Tego dnia PDF został zbudowany od nowa, z krótszą stroną tytułową i listingiem 16.1 opisanym słowami.

Sprawozdanie, logi i zrzuty ekranu pozostają na warunkach z pliku [LICENSE](LICENSE), wszelkie prawa zastrzeżone. Nowy kod jest na [licencji MIT](LICENSE-CODE), a czcionki w `tools/style/fonts` na licencji [SIL Open Font License](tools/style/fonts/OFL.txt). Obrazy Dockera i programy widoczne na zrzutach należą do swoich autorów.

Kontakt: mail@kropyva.com
