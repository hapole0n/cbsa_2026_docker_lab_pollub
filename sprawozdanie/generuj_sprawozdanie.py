# -*- coding: utf-8 -*-
"""Sprawozdanie CBSA — Laboratorium cyberbezpieczeństwa w Dockerze.
Składanie przez ReportLab (uklad.py). Uruchom:  python3 generuj_sprawozdanie.py
Wynik: CBSA_IZIwE_IP_2.3_Kropyva_Sroda_0800.pdf
Rysunki/listingi/tabele numerowane numerem sekcji: Rysunek <sekcja>.<n>."""
from collections import defaultdict
import uklad as u
from uklad import (P, Naglowek, punkty,
                   SchematVM, SchematWarstwy, SchematSiec, SchematGreenbone)
from reportlab.platypus import Spacer, CondPageBreak

META = dict(
    TYTUL_PDF="Sprawozdanie — Laboratorium cyberbezpieczeństwa w Dockerze",
    TYTUL_TYT="Laboratorium Cyberbezpieczeństwo systemów automatyki",
    TYP_DOKUMENTU="Sprawozdanie z laboratorium",
    AUTOR="Oleh Kropyva",
    GRUPA="IZIwE IP 2.3",
    ROK_AKADEMICKI="2026/2027",
    PRZEDMIOT="Cyberbezpieczeństwo systemów automatyki",
    NAGL_GRUPA="IZIwE - grupa IP 2.3",
    NAZWISKA_NAGL="O. Kropyva",
    PROWADZACY="dr hab. inż. A. Smolarz",
)
LOGO = "rysunki/weii.png"
REPO = "https://github.com/hapole0n/cbsa_2026_docker_lab_pollub"
RYS = "rysunki/"

# -------- liczniki numeracji (per sekcja, osobno rysunki / tabele / listingi)
_R, _T, _L = defaultdict(int), defaultdict(int), defaultdict(int)
def rn(s): _R[s] += 1; return f"{s}.{_R[s]}"
def tn(s): _T[s] += 1; return f"{s}.{_T[s]}"
def ln(s): _L[s] += 1; return f"{s}.{_L[s]}"

def fig(s, t, p, w=360, zr="opracowanie własne (zrzut ekranu)."): return u.rysunek(rn(s), t, RYS + p, w, zr)
def fig2(s, t, a, b, w=225): return u.rysunek2(rn(s), t, RYS + a, RYS + b, w)
def sch(s, t, o): return u.schemat(rn(s), t, o)
def lst(s, k, o, m=86, przed=()): return u.listing(k, ln(s), o, m, przed=przed)
def tbl(s, t, d, k, **kw): return u.tabela(tn(s), t, d, k, **kw)
def H1(n, t): return [Naglowek(n, t, 1)]
def H2(n, t): return [Naglowek(n, t, 2)]
def sp(h=4): return [Spacer(1, h)]


def tresc():
    f = []

    # ===================================================== 1. Cel
    f += H1("1", "Cel ćwiczenia")
    f += [P("Celem ćwiczenia było praktyczne opanowanie konteneryzacji w narzędziu Docker oraz zbudowanie "
            "na jej podstawie wydzielonego laboratorium do nauki cyberbezpieczeństwa. Zadanie polegało na "
            "samodzielnym zrealizowaniu, krok po kroku, kolejnych zagadnień opisanych w książce "
            "K.&nbsp;Godzisza <i>Laboratorium cyberbezpieczeństwa w Dockerze. Zrób to sam</i>: od instalacji "
            "silnika Docker, przez pracę z obrazami, kontenerami, sieciami i woluminami, aż po uruchomienie "
            "celowo podatnych systemów treningowych i profesjonalnego skanera podatności Greenbone.")]
    f += [P("Zakres ćwiczenia obejmował w szczególności:")]
    f += punkty([
        "instalację silnika Docker z oficjalnego repozytorium i pracę bez uprawnień administratora;",
        "pobieranie, przeglądanie i usuwanie obrazów oraz zarządzanie cyklem życia kontenerów;",
        "tworzenie własnych sieci kontenerowych i badanie łączności oraz rozwiązywania nazw;",
        "budowanie własnych obrazów na podstawie pliku <i>Dockerfile</i> i trwałe przechowywanie danych w woluminach;",
        "uruchomienie aplikacji wielokontenerowej (WordPress) z użyciem <i>docker&nbsp;compose</i>;",
        "wdrożenie skanera podatności Greenbone i wykonanie pełnego skanu celu treningowego;",
        "edukacyjną analizę wykrytych podatności (na lokalnych celach Metasploitable2 i OWASP Juice Shop) "
        "w ujęciu: podatność&nbsp;→ charakter&nbsp;→ skutek&nbsp;→ zalecana naprawa;",
        "opublikowanie własnego obrazu w serwisie DockerHub.",
    ])
    f += [P("Wszystkie czynności wykonano w maszynie wirtualnej z systemem Linux; polecenia oraz ich "
            "wyniki udokumentowano listingami konsoli i zrzutami ekranu. Nacisk położono na zrozumienie "
            "mechanizmów oraz na aspekt obronny — kontener traktowany jest tutaj jako jednorazowe, odtwarzalne "
            "i odseparowane środowisko, w którym można badać zagrożenia przy ograniczonym ryzyku dla systemu "
            "gospodarza i sieci zewnętrznej.")]

    # ===================================================== 2. Teoria
    f += H1("2", "Wprowadzenie teoretyczne")
    f += H2("2.1", "Konteneryzacja a wirtualizacja")
    f += [P("Wirtualizacja i konteneryzacja rozwiązują ten sam problem — uruchamianie wielu odizolowanych "
            "środowisk na jednym komputerze — lecz robią to na różnych poziomach (rysunek&nbsp;2.1). W klasycznej wirtualizacji "
            "hiperwizor udostępnia każdej maszynie wirtualnej zestaw emulowanego sprzętu, na którym pracuje "
            "<i>pełny, własny system operacyjny wraz z jądrem</i>. Daje to silną izolację, ale ma swoją cenę: każda "
            "maszyna zajmuje gigabajty miejsca, potrzebuje własnej pamięci i startuje kilkadziesiąt sekund.")]
    f += sch(2, "Porównanie architektury wirtualizacji i konteneryzacji", SchematVM())
    f += [P("Kontener działa inaczej. Nie uruchamia własnego jądra — <i>współdzieli jądro systemu gospodarza</i>, "
            "a izolację procesów, sieci i systemu plików oraz kontrolę zasobów zapewniają mechanizmy jądra Linux: przestrzenie nazw "
            "(<i>namespaces</i>) oraz grupy kontrolne (<i>cgroups</i>). Kontener jest więc w istocie zwykłym, lecz "
            "odgrodzonym procesem. Skutki są praktyczne: obraz zajmuje megabajty zamiast gigabajtów, kontener "
            "startuje w ułamku sekundy, a na jednej maszynie można ich uruchomić dziesiątki. Ceną jest słabsza "
            "izolacja niż w maszynie wirtualnej — wszystkie kontenery dzielą to samo jądro, więc jego luka może "
            "dotknąć ich wszystkich. Z tego powodu w laboratorium podatności kontenery dodatkowo zamyka się we "
            "własnej, odseparowanej sieci.")]
    f += [P("Izolacja kontenera opiera się na dwóch mechanizmach. <b>Przestrzenie nazw</b> (<i>namespaces</i>) "
            "dają procesowi własny, odrębny widok wybranego zasobu systemu — osobną listę procesów (PID), własny "
            "stos sieciowy, własny punkt montowania systemu plików czy własny zestaw użytkowników — dzięki czemu "
            "proces w kontenerze „nie widzi” reszty systemu. <b>Grupy kontrolne</b> (<i>cgroups</i>) z kolei "
            "ograniczają i rozliczają zasoby (czas procesora, pamięć, wejście-wyjście), tak aby jeden kontener nie "
            "zagłodził pozostałych. Oba mechanizmy należą do jądra Linux — i właśnie dlatego kontener może "
            "obejść się bez własnego jądra.")]
    f += [P("Najważniejsze różnice między obydwoma rozwiązaniami podsumowuje tabela&nbsp;2.1.")]
    f += tbl(2, "Konteneryzacja a wirtualizacja — najważniejsze różnice",
             [["Cecha", "Maszyna wirtualna", "Kontener"],
              ["Jądro systemu", "własne jądro systemu gościa", "współdzielone jądro gospodarza"],
              ["Izolacja", "pełna (sprzętowa, hiperwizor)", "procesowa (namespaces, cgroups)"],
              ["Rozmiar", "gigabajty", "megabajty"],
              ["Czas startu", "kilkadziesiąt sekund", "ułamek sekundy"],
              ["Narzut zasobów", "wysoki", "niski"]],
             [2.2, 3, 3], wyrownanie=["L", "L", "L"])

    f += H2("2.2", "Docker: obraz, kontener, rejestr")
    f += [P("Docker to platforma, która standaryzuje budowanie, dystrybucję i uruchamianie kontenerów. Składa się "
            "z usługi działającej w tle (demon <i>dockerd</i>) oraz klienta wiersza poleceń <i>docker</i>, "
            "który przekazuje jej polecenia. Dwa kluczowe pojęcia to obraz i kontener.")]
    f += [P("<b>Obraz</b> to niezmienny szablon tylko do odczytu: spakowany system plików wraz z metadanymi "
            "mówiącymi, co i jak uruchomić. Obrazy mają budowę warstwową — każda instrukcja w pliku "
            "<i>Dockerfile</i> dokłada kolejną warstwę, a warstwy są współdzielone między obrazami, co "
            "oszczędza miejsce i czas pobierania. <b>Kontener</b> to uruchomiona instancja obrazu: na jego "
            "niezmienne warstwy nakładana jest cienka, zapisywalna warstwa, w której odkładają się zmiany "
            "wprowadzone w trakcie pracy (rysunek&nbsp;2.2). Usunięcie kontenera usuwa tę warstwę — stąd potrzeba "
            "woluminów, gdy dane mają przetrwać. Gotowe obrazy przechowuje i udostępnia <b>rejestr</b> (domyślnie "
            "publiczny DockerHub); rozróżnia się obrazy oficjalne (np.&nbsp;<i>ubuntu</i>) od obrazów "
            "użytkowników (np.&nbsp;<i>kalilinux/kali-rolling</i>).")]
    f += sch(2, "Warstwowa budowa obrazu i zapisywalna warstwa kontenera", SchematWarstwy())

    f += H2("2.3", "Sieci kontenerowe")
    f += [P("Docker po instalacji tworzy trzy domyślne sieci. Pierwsza z nich, <b>bridge</b>, to prywatna sieć wirtualna, w której "
            "kontenery otrzymują adresy z własnej podsieci i wychodzą na zewnątrz przez NAT (tryb domyślny). "
            "Sieć <b>host</b> rezygnuje z izolacji sieciowej — kontener używa wprost stosu sieciowego gospodarza. "
            "Sieć <b>none</b> całkowicie odcina kontener od sieci. W rozbudowanych wdrożeniach spotyka się też "
            "sterowniki <i>overlay</i> (sieć rozpięta między wieloma hostami) i <i>macvlan</i>.")]
    f += [P("Istotną zaletą utworzenia <i>własnej</i> sieci użytkownika jest wbudowane rozwiązywanie nazw: "
            "kontenery w tej samej sieci widzą się po nazwach, a nie tylko po adresach IP, które po restarcie "
            "mogą się zmienić. Z punktu widzenia bezpieczeństwa własna sieć to także granica — pozwala zebrać "
            "cele treningowe w jednym, odseparowanym segmencie i ograniczyć do niego ruch testowy. Sieć użytkownika "
            "typu <i>bridge</i> nadal pozwala kontenerom łączyć się z siecią zewnętrzną przez NAT; pełne odcięcie "
            "segmentu zapewnia dopiero opcja <i>--internal</i>.")]

    f += H2("2.4", "Woluminy — trwałość danych")
    f += [P("Ponieważ zapisywalna warstwa kontenera znika razem z nim, dane trwałe lub współdzielone umieszcza "
            "się w woluminach. <b>Wolumin nazwany</b> jest zarządzany przez Dockera i może być podłączony do "
            "kilku kontenerów jednocześnie. <b>Montowanie katalogu hosta</b> (<i>bind mount</i>) podpina istniejący "
            "katalog gospodarza do wnętrza kontenera — jest to wygodne przy wymianie plików: kontener wykonuje zadanie, "
            "a wynik pojawia się wprost w katalogu użytkownika, nawet jeśli kontener zostanie od razu usunięty.")]

    f += H2("2.5", "Znaczenie dla bezpieczeństwa")
    f += [P("Konteneryzacja jest w tym ćwiczeniu nie celem samym w sobie, lecz narzędziem budowy bezpiecznego "
            "poligonu. Celowo podatne systemy (Metasploitable2, DVWA, OWASP Juice Shop) oraz skaner Greenbone "
            "uruchamia się jako kontenery w wydzielonej sieci laboratoryjnej. Zapewnia to powtarzalność "
            "(środowisko odtwarza się jednym poleceniem), jednorazowość (po ćwiczeniu całość usuwa się bez "
            "śladu) oraz separację (skany i ćwiczenia ataków kierowane są wyłącznie do celów w laboratorium). Należy pamiętać, że izolacja "
            "kontenera jest słabsza niż maszyny wirtualnej — dlatego podatnych usług nie wystawia się do sieci "
            "publicznej, a dostęp ogranicza do wydzielonego segmentu.")]

    # ===================================================== 3. Środowisko
    f += H1("3", "Środowisko testowe")
    f += [P("Ćwiczenie wykonano w maszynie wirtualnej VirtualBox z systemem Linux, uruchomionej na komputerze "
            "osobistym. Parametry środowiska zestawiono w tabeli&nbsp;3.1. Docker nie był wstępnie zainstalowany "
            "— jego instalacja stanowi pierwszy praktyczny krok ćwiczenia (sekcja&nbsp;4).")]
    f += tbl(3, "Parametry środowiska testowego",
             [["Element", "Wartość"],
              ["System operacyjny", "Ubuntu 20.04.6 LTS (jądro 5.15.0-139-generic)"],
              ["Wirtualizacja", "VirtualBox (maszyna wirtualna)"],
              ["Procesor / pamięć", "4 rdzenie, 7,8 GiB RAM"],
              ["Dysk", "78 GB, w tym ok. 62 GB wolnej przestrzeni"],
              ["Silnik Docker", "28.1.1 (instalowany w sekcji 4)"]],
             [2.2, 5], wyrownanie=["L", "L"])
    f += [P("Ruch testowy (skany, komunikacja z celami) kierowano wyłącznie do kontenerów uruchomionych w tej "
            "maszynie wirtualnej, w wewnętrznych sieciach Dockera; skanom nie poddawano żadnych systemów zewnętrznych.")]
    f += [P("Parametry odczytane w maszynie bezpośrednio przed instalacją Dockera zestawia listing&nbsp;3.1. "
            "Potwierdzają one wersję systemu i jądra oraz dostępne zasoby; polecenie <i>docker</i> nie jest "
            "jeszcze rozpoznawane, ponieważ silnik instalowany jest dopiero w kolejnym kroku (sekcja&nbsp;4).")]
    f += lst(3,
             "$ lsb_release -a\n"
             "Distributor ID: Ubuntu\n"
             "Description:    Ubuntu 20.04.6 LTS\n"
             "Release:        20.04\n"
             "Codename:       focal\n"
             "$ uname -r\n"
             "5.15.0-139-generic\n"
             "$ nproc\n"
             "4\n"
             "$ free -h | head -2\n"
             "              total        used        free      available\n"
             "Mem:          7,8Gi       1,8Gi       3,2Gi       5,7Gi\n"
             "$ df -h / | tail -1\n"
             "/dev/sda5        78G   13G   62G  18% /\n"
             "$ docker --version   # przed instalacją (sekcja 4)\n"
             "docker: polecenie nie znalezione",
             "Weryfikacja parametrów maszyny wirtualnej przed instalacją Dockera.")

    # ===================================================== 4. Instalacja (rozdz. 2)
    f += H1("4", "Instalacja Dockera (rozdział 2 książki)")
    f += [P("Dockera zainstalowano z <b>oficjalnego repozytorium Docker</b> — ta droga daje najnowszą dla danego "
            "wydania systemu wersję silnika oraz wtyczkę <i>docker&nbsp;compose</i> potrzebną w dalszej części "
            "(sekcje&nbsp;13–14). Instalację poprzedziło usunięcie ewentualnych starszych pakietów oraz "
            "przygotowanie repozytorium: klucz GPG Dockera zapisano w katalogu <i>/etc/apt/keyrings</i>, "
            "dodano podpisany nim wpis źródła i odświeżono listę pakietów (listing&nbsp;4.1).")]
    f += lst(4,
             "$ sudo apt-get remove docker docker-engine docker.io containerd runc   # porządki\n"
             "E: Unable to locate package docker-engine\n"
             "$ sudo apt-get install -y ca-certificates curl gnupg lsb-release\n"
             "gnupg is already the newest version (2.2.19-3ubuntu2.5).\n"
             "# klucz GPG repozytorium Docker zapisany w keyring:\n"
             "$ curl -fsSL https://download.docker.com/linux/ubuntu/gpg | \\\n"
             "    sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg\n"
             "# wpis źródła podpisany tym kluczem (sources.list.d):\n"
             "deb [arch=amd64 signed-by=/etc/apt/keyrings/docker.gpg] \\\n"
             "    https://download.docker.com/linux/ubuntu focal stable\n"
             "$ sudo apt-get update\n"
             "Get:7 https://download.docker.com/linux/ubuntu focal/stable amd64 Packages [59,9 kB]\n"
             "Fetched 118 kB in 1s (159 kB/s)",
             "Przygotowanie repozytorium Docker: klucz GPG w keyring i wpis źródła.")
    f += [P("Następnie zainstalowano pakiety silnika. Poprawność instalacji potwierdził uruchomiony kontener "
            "<i>hello-world</i>, który Docker samodzielnie pobrał z rejestru (listing&nbsp;4.2).")]
    f += lst(4,
             "$ sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin\n"
             "Setting up docker-ce (5:28.1.1-1~ubuntu.20.04~focal) ...\n"
             "$ sudo docker run hello-world\n"
             "Unable to find image 'hello-world:latest' locally\n"
             "Status: Downloaded newer image for hello-world:latest\n"
             "Hello from Docker!\n"
             "This message shows that your installation appears to be working correctly.\n"
             "$ docker --version\n"
             "Docker version 28.1.1, build 4eba377",
             "Instalacja silnika Docker i uruchomienie pierwszego kontenera.")
    f += [P("<b>Praca bez uprawnień administratora (podrozdział 2.9 książki).</b> Domyślnie gniazdo Dockera dostępne jest tylko dla "
            "roota, więc każde polecenie wymagałoby <i>sudo</i>. Konto użytkownika dodano zatem do grupy "
            "<i>docker</i>; ponieważ przynależność do grupy odświeża się przy nowym logowaniu, do "
            "weryfikacji „na gorąco” użyto <i>sg&nbsp;docker</i> — kontener <i>hello-world</i> "
            "wystartował już bez <i>sudo</i>.")]
    f += [P("<b>Pozostałe metody instalacji (poglądowo).</b> Ćwiczenie wykonano na Ubuntu z repozytorium Dockera; "
            "pozostałe warianty opisane w książce przedstawiono bez uruchamiania:")]
    f += punkty([
        "<b>Debian / Fedora / CentOS</b> — analogiczne dodanie oficjalnego repozytorium (<i>apt</i> albo "
        "<i>dnf</i>/<i>yum</i>) i instalacja pakietów <i>docker-ce</i>;",
        "<b>pakiet dystrybucyjny <i>docker.io</i></b> — szybsza instalacja z repozytorium systemu, lecz "
        "zwykle starsza wersja silnika;",
        "<b>pliki binarne „z paczki”</b> — ręczne pobranie archiwum z plikami wykonywalnymi i samodzielna "
        "konfiguracja usługi (bez menedżera pakietów).",
    ])

    f += [P("Weryfikację pracy bez uprawnień administratora pokazuje listing&nbsp;4.3 — po dodaniu konta do grupy "
            "<i>docker</i> kontener uruchamia się bez <i>sudo</i>.")]
    f += lst(4,
             "$ getent group docker || sudo groupadd docker\n"
             "docker:x:998:\n"
             "$ sudo usermod -aG docker $USER\n"
             "# nowa sesja z grupą docker (sg docker) — polecenia już bez sudo:\n"
             "$ sg docker -c 'docker run hello-world'\n"
             "Hello from Docker!\n"
             "$ sg docker -c 'docker --version'\n"
             "Docker version 28.1.1, build 4eba377",
             "Praca z Dockerem bez uprawnień administratora (grupa <i>docker</i>).")
    f += [P("<b>Uwaga (odstępstwo).</b> Książka w części przykładów korzysta ze starszego mechanizmu "
            "<i>apt-key</i>; zastosowano aktualnie zalecaną metodę z kluczem w katalogu "
            "<i>/etc/apt/keyrings</i> (polecenie <i>apt-key</i> jest wycofywane). Zainstalowano silnik "
            "w wersji 28.1.1. Zmianę sposobu dodawania klucza odnotowano w sekcji&nbsp;20.")]

    # ===================================================== 5. Obrazy (rozdz. 3)
    f += H1("5", "Obrazy Dockera (rozdział 3 książki)")
    f += [P("Zapoznano się z pobieraniem, przeglądaniem i usuwaniem obrazów. Pobrano obraz oficjalny "
            "(<i>ubuntu</i>, także archiwalne znaczniki 17.10 i 19.04) oraz obraz użytkownika "
            "(<i>kalilinux/kali-rolling</i>). Polecenie <i>docker&nbsp;images</i> pokazuje lokalne "
            "obrazy wraz z identyfikatorem i rozmiarem (listing&nbsp;5.1).")]
    f += lst(5,
             "$ docker pull ubuntu\n"
             "Status: Downloaded newer image for ubuntu:latest\n"
             "$ docker pull kalilinux/kali-rolling   # obraz użytkownika (nie oficjalny)\n"
             "Status: Downloaded newer image for kalilinux/kali-rolling:latest\n"
             "$ docker images\n"
             "REPOSITORY               TAG       IMAGE ID       CREATED        SIZE\n"
             "kalilinux/kali-rolling   latest    208ba76a7893   5 days ago     124MB\n"
             "hello-world              latest    e2ac70e7319a   8 months ago   10.1kB\n"
             "ubuntu                   19.04     c88ac1f841b7   6 years ago    70MB\n"
             "ubuntu                   17.10     e211a66937c6   8 years ago    100MB\n"
             "ubuntu                   latest    5460c829cde1   56 years ago   102MB",
             "Pobranie obrazów i lista lokalnych obrazów.")
    f += [P("Przećwiczono usuwanie obrazów po nazwie ze znacznikiem oraz po identyfikatorze (<i>IMAGE&nbsp;ID</i>), "
            "a także wyszukiwanie w rejestrze — kolumna <i>OFFICIAL</i> odróżnia obraz oficjalny od obrazów "
            "społeczności (listing&nbsp;5.2).")]
    f += lst(5,
             "$ docker rmi ubuntu:17.10   # usuwanie po NAZWIE:TAG\n"
             "Deleted: sha256:4f7e114f884bc8bbd2101e433e5fea3e6a29773801eb72015f4f44e769db458c\n"
             "# usuwanie po IMAGE ID:\n"
             "$ ID=$(docker images ubuntu:19.04 --format '{{.ID}}'); echo $ID; docker rmi $ID\n"
             "ID=c88ac1f841b7\n"
             "Deleted: sha256:f7968871e4c6f0b9babd441ec117f6d7e43dd6a0ef75459170e84ca66707fe7b\n"
             "$ docker search ubuntu   # (fragment)\n"
             "NAME           DESCRIPTION                                     STARS   OFFICIAL\n"
             "ubuntu         Ubuntu is a Debian-based Linux operating sys…   17884   [OK]\n"
             "ubuntu/squid   Squid is a caching proxy for the Web. Long-t…   133\n"
             "ubuntu/nginx   Nginx, a high-performance reverse proxy & we…   143",
             "Usuwanie obrazów po nazwie i po ID oraz wyszukiwanie w rejestrze.")
    f += [P("Z listingów&nbsp;5.1 i&nbsp;5.2 wynika praktyczna zasada: obraz należy wskazywać jednoznacznie — nazwą ze "
            "znacznikiem albo identyfikatorem <i>IMAGE&nbsp;ID</i>, ponieważ sama nazwa oznacza znacznik "
            "<i>latest</i>. Rozmiary pokazują też koszt warstw dodawanych w <i>Dockerfile</i>: bazowy obraz Kali zajmuje "
            "124&nbsp;MB, a własny obraz <i>kali-my-image</i> z doinstalowanymi narzędziami — "
            "3,5&nbsp;GB (listing&nbsp;11.1).")]

    # ===================================================== 6. Kontenery (rozdz. 4)
    f += H1("6", "Kontenery (rozdział 4 książki)")
    f += [P("Prześledzono pełny cykl życia kontenera: <i>create</i> (utworzenie bez uruchomienia), "
            "<i>run</i> (= <i>create</i>&nbsp;+&nbsp;<i>start</i>), <i>start</i>/"
            "<i>stop</i>, usuwanie po ID oraz zbiorcze <i>container&nbsp;prune</i>. Pokazano też, że "
            "polecenie do wykonania można określić już przy tworzeniu kontenera (listing&nbsp;6.1).")]
    f += lst(6,
             "$ docker create kalilinux/kali-rolling   # tworzy kontener, nie uruchamia\n"
             "e63269dcdd3f3707cc54809521337e0478e314e28fb5c17aefaae202c64894c7\n"
             "$ docker ps -a   # status Created (fragment, wybrane kolumny)\n"
             "CONTAINER ID   IMAGE                    COMMAND   STATUS    NAMES\n"
             "e63269dcdd3f   kalilinux/kali-rolling   \"bash\"    Created   crazy_ganguly\n"
             "# usuwanie kontenera po ID:\n"
             "$ docker rm e63269dcdd3f3707cc54809521337e0478e314e28fb5c17aefaae202c64894c7\n"
             "e63269dcdd3f3707cc54809521337e0478e314e28fb5c17aefaae202c64894c7\n"
             "$ docker container prune -f   # usuwa wszystkie zatrzymane kontenery\n"
             "Deleted Containers:\n"
             "e5d4822d8fa0424f377a6bf0ddecbcf922baaa4015bb01d3aac93488b98dd472\n"
             "aa2eb68d97b4b4ce83fe1348ef687c8be9ed07179918a45a4cce5692c4705f66\n"
             "f5c6397addd1d6b236ce03f511cf29baeec77b8ae4eb4d4edfbfb2af435ffc17\n"
             "$ docker run --name kontener hello-world   # run = create + start\n"
             "Hello from Docker!\n"
             "$ docker create kalilinux/kali-rolling echo 'Ucze sie dockera'\n"
             "c78bd0c0b5b5594e2ba3b87fc6aa230b43aa18670ac749085219b748818ce3a6\n"
             "$ docker start -i <ID>   # wykonuje polecenie podane przy tworzeniu\n"
             "Ucze sie dockera",
             "Cykl życia kontenera: tworzenie, usuwanie i uruchamianie.")
    f += [P("Utworzono kontener Kali z opcjami <i>--tty --interactive</i> (dzięki nim powłoka nie kończy "
            "działania) i poleceniem <i>docker&nbsp;exec</i> wykonano w nim polecenia diagnostyczne. Potwierdziło "
            "to kluczową własność konteneryzacji: wersja jądra widoczna wewnątrz kontenera jest <i>identyczna</i> "
            "z wersją jądra gospodarza (<i>5.15.0-139-generic</i>) — kontener współdzieli jądro hosta "
            "(listing&nbsp;6.2).")]
    f += lst(6,
             "$ docker create --tty --interactive --name kali-cli kalilinux/kali-rolling\n"
             "$ docker start kali-cli\n"
             "kali-cli\n"
             "# polecenia w kontenerze (interaktywnie: docker exec -it kali-cli /bin/bash):\n"
             "$ docker exec kali-cli bash -c '...'\n"
             "PRETTY_NAME=\"Kali GNU/Linux Rolling\"\n"
             "uzytkownik: root\n"
             "jadro: 5.15.0-139-generic\n"
             "# dla porównania — na hoście (Ubuntu):\n"
             "$ uname -r\n"
             "5.15.0-139-generic",
             "Kontener Kali — ta sama wersja jądra w kontenerze i na hoście.")

    f += [P("Najczęściej używane w ćwiczeniu polecenia Dockera — od pracy z obrazami po aplikacje "
            "wielokontenerowe — zestawia dla przejrzystości tabela&nbsp;6.1.")]
    f += tbl(6, "Wybrane polecenia Dockera używane w ćwiczeniu",
             [["Polecenie", "Działanie"],
              ["docker pull / images / rmi", "pobranie, lista i usunięcie obrazów"],
              ["docker create / run / start / stop", "utworzenie i sterowanie cyklem życia kontenera"],
              ["docker ps / ps -a", "lista kontenerów uruchomionych / wszystkich"],
              ["docker exec", "wykonanie polecenia w działającym kontenerze"],
              ["docker build", "zbudowanie obrazu z pliku <i>Dockerfile</i>"],
              ["docker network / volume", "zarządzanie sieciami i woluminami"],
              ["docker compose up -d", "uruchomienie aplikacji wielokontenerowej w tle"],
              ["docker login / push / pull", "logowanie do rejestru, wysłanie i pobranie obrazu"]],
             [2.4, 4.1], wyrownanie=["L", "L"], rozmiar=8.4)

    # ===================================================== 7. Sieci (rozdz. 5)
    f += H1("7", "Sieci kontenerowe (rozdział 5 książki)")
    f += [P("Obejrzano trzy domyślne sieci (<i>bridge</i>, <i>host</i>, <i>none</i>), utworzono "
            "własną sieć użytkownika i podłączono do niej kontenery, a także odłączono je od sieci domyślnej "
            "(listing&nbsp;7.1). Operacje <i>network&nbsp;connect</i>/<i>disconnect</i> pozwalają "
            "umieścić kontener w dowolnym, wydzielonym segmencie.")]
    f += lst(7,
             "$ docker network ls\n"
             "NETWORK ID     NAME      DRIVER    SCOPE\n"
             "2a1e5b999b0b   bridge    bridge    local\n"
             "833bbbabd828   host      host      local\n"
             "dd8ecd3754df   none      null      local\n"
             "$ docker network create mojasiec\n"
             "e5f4ea8325a83603fd439feee93c90d3e21b56c66bffc52ecc26632f831e4184\n"
             "$ docker network connect mojasiec kali1   # kali1 w dwóch sieciach naraz:\n"
             "bridge (172.17.0.2)  mojasiec (172.18.0.2)\n"
             "$ docker network disconnect bridge kali1\n"
             "$ docker network connect mojasiec kali2 ; docker network disconnect bridge kali2\n"
             "# stan końcowy — oba kontenery wyłącznie w sieci mojasiec:\n"
             "kali1: mojasiec\n"
             "kali2: mojasiec",
             "Domyślne sieci, utworzenie własnej sieci i przeniesienie do niej kontenerów.")
    f += [P("Planowany test łączności narzędziem <i>fping</i> nie doszedł do skutku: narzędzia nie ma w bazowym "
            "obrazie Kali, a próba jego doinstalowania w kontenerze nie powiodła się (wywołanie zwróciło komunikat "
            "<i>fping: command not found</i>). Zaletę własnej sieci — <b>wbudowane rozwiązywanie nazw</b> — "
            "potwierdzono w kolejnych krokach innymi narzędziami: skaner <i>nmap</i> odnalazł cel po nazwie "
            "w sieci <i>nauka</i> (listing&nbsp;8.1), a serwer WordPress łączył się z bazą po nazwie usługi "
            "(listing&nbsp;13.1). Odstępstwo odnotowano w sekcji&nbsp;20.")]

    # ===================================================== 8. Metasploitable2 (rozdz. 6)
    f += H1("8", "Metasploitable2 w wydzielonej sieci (rozdział 6 książki)")
    f += [P("Metasploitable2 to <b>celowo podatny</b> system treningowy — maszyna z dużą liczbą przestarzałych "
            "i źle skonfigurowanych usług, służąca wyłącznie do nauki rozpoznawania i naprawy luk. Uruchomiono "
            "go jako kontener we własnej sieci użytkownika <i>nauka</i>, wspólnie z Kali, tak aby ruch testowy "
            "(skanowanie celu) odbywał się wyłącznie w obrębie tej sieci (rysunek&nbsp;8.1).")]
    f += sch(8, "Topologia sieci laboratorium — wydzielona sieć użytkownika", SchematSiec())
    f += [P("Z kontenera Kali wykonano inwentaryzację usług celu poleceniem <i>nmap&nbsp;-sV</i> "
            "(adresowanie po nazwie dzięki sieci użytkownika). Skan ujawnił 21 otwartych portów i — co "
            "istotne — <b>wersje</b> oprogramowania, które pozwalają ocenić podatność (listing&nbsp;8.1).")]
    f += lst(8,
             "$ docker exec kali nmap -sV metasploitable\n"
             "Nmap scan report for metasploitable (172.18.0.3)\n"
             "rDNS record for 172.18.0.3: metasploitable.nauka\n"
             "Not shown: 979 closed tcp ports (reset)\n"
             "# (fragment: 7 z 21 otwartych portów)\n"
             "PORT     STATE SERVICE     VERSION\n"
             "21/tcp   open  ftp         vsftpd 2.3.4                <-- podatna wersja (backdoor)\n"
             "23/tcp   open  telnet      Linux telnetd               <-- protokół nieszyfrowany\n"
             "445/tcp  open  netbios-ssn Samba smbd 3.X - 4.X (workgroup: WORKGROUP)\n"
             "513/tcp  open  login                                   <-- rlogin (usługi r-*)\n"
             "1524/tcp open  ingreslock?                             <-- backdoor (bind shell)\n"
             "5432/tcp open  postgresql  PostgreSQL DB 8.3.0 - 8.3.7 <-- słabe/domyślne hasło\n"
             "6667/tcp open  irc         UnrealIRCd                  <-- podatny (backdoor)\n"
             "Nmap done: 1 IP address (1 host up) scanned in 153.09 seconds",
             "Inwentaryzacja usług celu (<i>nmap -sV</i>) — wersje istotne dla bezpieczeństwa.")
    f += [P("<b>Wniosek obronny.</b> Celem tej części nie jest „atak”, lecz zrozumienie, jak rozpoznać "
            "powierzchnię ataku i jak ją ograniczyć: aktualizować oprogramowanie, wyłączać zbędne i przestarzałe "
            "usługi (telnet, r-usługi), wymuszać protokoły szyfrowane (SSH zamiast telnetu i rloginu) oraz ograniczać "
            "dostęp sieciowy do niezbędnego minimum. Pogłębioną analizę wybranych podatności zawiera sekcja&nbsp;15 "
            "(raport Greenbone).")]

    # ===================================================== 9. DVWA (rozdz. 7)
    f += H1("9", "DVWA — porty i kopiowanie plików (rozdział 7 książki)")
    f += [P("Uruchomiono aplikację treningową DVWA z przekierowaniem portu (<i>-p&nbsp;80:80</i>), zalogowano "
            "się domyślnymi poświadczeniami i zainicjowano bazę (<i>Create / Reset Database</i>). Interfejs "
            "logowania i stronę główną pokazuje rysunek&nbsp;9.1.")]
    f += fig2(9, "DVWA — ekran logowania (po lewej) i strona główna aplikacji (po prawej)",
              "faza07_login.png", "faza07_main.png", 218)
    f += [P("Strona kontrolna DVWA (<i>Setup Check</i>) pokazuje stan wyjściowy konfiguracji PHP: funkcja "
            "<i>allow_url_include</i>, potrzebna do ćwiczeń z dołączania plików, jest wyłączona "
            "(rysunek&nbsp;9.2).")]
    f += fig(9, "Strona Setup Check DVWA — funkcja allow_url_include wyłączona (stan wyjściowy)",
             "faza07_setup.png", 280)
    f += [P("Przećwiczono dwie drogi modyfikacji pliku <i>php.ini</i>. Przy edycji <b>wewnątrz</b> kontenera "
            "odczytano wartość parametru przed zmianą i po niej — po restarcie serwera Apache zmieniła się z "
            "<i>Off</i> na <i>On</i>. Droga <b>poza</b> kontenerem wykorzystuje "
            "<i>docker&nbsp;cp</i>: plik skopiowano na hosta (zawierał już nową wartość), sprawdzono go i "
            "skopiowano z powrotem, po czym ponownie uruchomiono serwer (listing&nbsp;9.1).")]
    f += lst(9,
             "# edycja WEWNĄTRZ kontenera — odczyt parametru przed zmianą i po niej:\n"
             "$ docker exec dvwa grep -n allow_url_include /etc/php/7.0/apache2/php.ini   # PRZED\n"
             "824:allow_url_include = Off\n"
             "# (zmiana wartości Off -> On w pliku php.ini)\n"
             "$ docker exec dvwa service apache2 restart\n"
             "$ docker exec dvwa grep -n allow_url_include /etc/php/7.0/apache2/php.ini   # PO\n"
             "824:allow_url_include = On\n"
             "# edycja POZA kontenerem — docker cp tam i z powrotem:\n"
             "$ docker cp dvwa:/etc/php/7.0/apache2/php.ini ./php.ini\n"
             "$ grep -n allow_url_include php.ini   # plik skopiowany na hosta\n"
             "824:allow_url_include = On\n"
             "$ docker cp php.ini dvwa:/etc/php/7.0/apache2/php.ini && docker exec dvwa service apache2 restart",
             "Modyfikacja <i>php.ini</i> wewnątrz kontenera i przez <i>docker cp</i>.")

    # ===================================================== 10. Kali GUI (rozdz. 8)
    f += H1("10", "Kontener Kali z pulpitem graficznym (rozdział 8 książki)")
    f += [P("Uruchomiono kontener Kali z pełnym środowiskiem graficznym XFCE i serwerem VNC "
            "(<i>tightvncserver</i>), a następnie połączono się z pulpitem i wykonano jego zrzut "
            "(rysunek&nbsp;10.1). Pokazuje to, że w kontenerze można uruchomić nie tylko pojedyncze narzędzie "
            "wiersza poleceń, lecz także całe graficzne środowisko pracy.")]
    f += fig(10, "Pulpit Kali Linux (XFCE) uruchomiony w kontenerze i udostępniony przez VNC",
             "faza08_vnc.jpg", 260)
    f += [P("Działanie środowiska graficznego potwierdzono również od strony kontenera (listing&nbsp;10.1): "
            "serwer <i>tightvncserver</i> uruchomił wirtualny pulpit, port VNC <i>5900</i> nasłuchiwał "
            "połączeń, a wśród procesów widoczne były serwer <i>Xtightvnc</i> i sesja <i>xfce4-session</i>.")]
    f += lst(10,
             "$ tightvncserver :0 -geometry 1366x768 -depth 24\n"
             "New 'X' desktop is c8cf981f8882:0\n"
             "Starting applications specified in /root/.vnc/xstartup\n"
             "Log file is /root/.vnc/c8cf981f8882:0.log\n"
             "$ ls /root/.vnc\n"
             "c8cf981f8882:0.log  c8cf981f8882:0.pid  passwd  xstartup\n"
             "$ ss -ltn | grep 5900   # nasłuch portu VNC w kontenerze\n"
             "LISTEN 0      5            0.0.0.0:5900      0.0.0.0:*\n"
             "$ ps -e | grep -E 'Xtightvnc|xfce'   # procesy pulpitu\n"
             "  Xtightvnc\n"
             "  xfce4-session",
             "Serwer VNC i procesy pulpitu XFCE widoczne wewnątrz kontenera.")
    f += [P("<b>Uwaga (odstępstwo).</b> Przy starcie środowiska graficznego menedżer sesji zgłaszał błąd związany "
            "z domyślnym profilem <i>seccomp</i> Dockera. Świadomie <b>nie wyłączano</b> tego zabezpieczenia "
            "(osłabiłoby to izolację kontenera) — komponenty pulpitu uruchomiono bezpośrednio, co pozwoliło "
            "poprawnie wyrenderować pulpit. Szczegóły w zestawieniu odstępstw (sekcja&nbsp;20).")]

    # ===================================================== 11. Dockerfile (rozdz. 9)
    f += H1("11", "Własny obraz z pliku Dockerfile (rozdział 9 książki)")
    f += [P("Zbudowano własny obraz <i>kali-my-image</i> na podstawie pliku <i>Dockerfile</i> "
            "(załącznik&nbsp;A): obraz bazowy Kali rozszerzono o zestaw narzędzi bezpieczeństwa oraz serwer "
            "Apache uruchamiany automatycznie przy starcie (<i>CMD</i>). Po uruchomieniu kontenera serwer "
            "odpowiadał kodem <i>200&nbsp;OK</i> (rysunek&nbsp;11.1), a wbudowane narzędzia były dostępne (listing&nbsp;11.1). "
            "Potwierdzono też działanie flagi <i>--rm</i> — kontener jednorazowy usuwa się automatycznie "
            "po zakończeniu.")]
    f += lst(11,
             "$ docker build -t kali-my-image docker/kali-my-image/\n"
             "#7 naming to docker.io/library/kali-my-image done\n"
             "$ docker images kali-my-image\n"
             "REPOSITORY      TAG       IMAGE ID       CREATED              SIZE\n"
             "kali-my-image   latest    8aae7dd0f6e8   About a minute ago   3.5GB\n"
             "$ docker run -itd --name kali --net nauka -p 8080:80 kali-my-image\n"
             "$ curl -sI http://localhost:8080 | head -3   # apache2 z CMD obrazu\n"
             "HTTP/1.1 200 OK\n"
             "Date: Fri, 04 Dec 2026 18:06:30 GMT\n"
             "Server: Apache/2.4.71 (Debian)\n"
             "# test obecności narzędzi: nmap, msfconsole, bettercap, hydra, sqlmap,\n"
             "# netdiscover, ettercap, apache2, ssh — OK; metasploit-framework 6.5.9-0kali1\n"
             "$ docker run --rm --name kali-tymczasowy --net nauka kali-my-image bash -c '...'\n"
             "kontener tymczasowy dziala\n"
             "$ docker ps -a --filter name=kali-tymczasowy   # pusto => kontener auto-usunięty\n"
             "CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES",
             "Budowa własnego obrazu, weryfikacja serwera Apache i kontener jednorazowy (<i>--rm</i>).")
    f += fig(11, "Domyślna strona serwera Apache w kontenerze ze zbudowanego obrazu (port 8080)",
             "faza09_apache.png", 288)
    f += [P("Omówiono też najważniejsze instrukcje pliku <i>Dockerfile</i> (tabela&nbsp;11.1).")]
    f += tbl(11, "Najważniejsze instrukcje pliku Dockerfile",
             [["Instrukcja", "Znaczenie"],
              ["FROM", "obraz bazowy, od którego zaczyna się budowa"],
              ["LABEL", "metadane obrazu (np. autor, wersja)"],
              ["RUN", "wykonanie polecenia w trakcie budowy (instalacja pakietów)"],
              ["CMD", "domyślne polecenie uruchamiane przy starcie; można nadpisać w <i>docker run</i>"],
              ["ENTRYPOINT", "stały program startowy; CMD staje się jego argumentem"],
              ["COPY / ADD", "kopiowanie plików do obrazu (ADD dodatkowo rozpakowuje archiwa i pobiera pliki z adresów URL)"],
              ["EXPOSE", "deklaracja portu, na którym nasłuchuje aplikacja"]],
             [1.6, 5.4], wyrownanie=["L", "L"])

    # ===================================================== 12. Woluminy (rozdz. 10)
    f += H1("12", "Woluminy — trwałe dane kontenerów (rozdział 10 książki)")
    f += [P("Utworzono wolumin nazwany i podłączono go do dwóch kontenerów jednocześnie: tekst zapisany w "
            "jednym kontenerze był natychmiast widoczny w drugim, a fizycznie plik znajdował się na hoście w "
            "katalogu woluminu. Zademonstrowano także <i>bind mount</i> — podpięcie katalogu hosta do wnętrza "
            "kontenera (listing&nbsp;12.1).")]
    f += lst(12,
             "$ docker volume create shared\n"
             "shared\n"
             "$ docker run -id --name kali-wolumin  -v shared:/root kalilinux/kali-rolling\n"
             "$ docker run -id --name kali-wolumin2 -v shared:/root kalilinux/kali-rolling\n"
             "# w kontenerze kali-wolumin dopisano tekst do pliku /root/text\n"
             "$ docker exec kali-wolumin2 cat /root/text   # odczyt z DRUGIEGO kontenera\n"
             "To jest tekst zapisany w kontenerze o nazwie kali-wolumin\n"
             "$ docker volume inspect shared | grep Mountpoint\n"
             "        \"Mountpoint\": \"/var/lib/docker/volumes/shared/_data\",\n"
             "$ sudo ls /var/lib/docker/volumes/shared/_data   # (fragment)\n"
             "-rw-r--r-- 1 root root    58 gru  4 19:09 text\n"
             "# bind mount: katalog hosta $HOME/storage podpięty jako /root w kali-wolumin3\n"
             "$ docker exec kali-wolumin3 cat /root/plik   # plik z HOSTA widoczny w kontenerze\n"
             "tekst z hosta",
             "Wolumin nazwany współdzielony przez dwa kontenery oraz <i>bind mount</i>.")
    f += [P("Zastosowanie praktyczne (podrozdział 10.6 książki) pokazano na własnym obrazie <i>nmap</i> "
            "(załącznik&nbsp;B): kontener "
            "uruchomiony z flagą <i>--rm</i> i podpiętym katalogiem hosta wykonał skan, a <b>raport "
            "pozostał na hoście</b> mimo natychmiastowego usunięcia kontenera (listing&nbsp;12.2) — to typowy "
            "wzorzec jednorazowego narzędzia w kontenerze.")]
    f += lst(12,
             "$ docker build -t nmap docker/nmap/\n"
             "#7 naming to docker.io/library/nmap done\n"
             "$ docker run --rm -v $HOME/storage:/root nmap nmap localhost -oN scan-result\n"
             "Starting Nmap 7.95 ( https://nmap.org ) at 2026-12-04 18:10 UTC\n"
             "Nmap done: 1 IP address (1 host up) scanned in 0.08 seconds\n"
             "$ cat $HOME/storage/scan-result   # raport na hoście, choć kontener --rm zniknął\n"
             "# Nmap 7.95 scan initiated Fri Dec  4 18:10:13 2026 as: nmap -oN scan-result localhost\n"
             "Nmap scan report for localhost (127.0.0.1)",
             "Trwałość danych na hoście mimo jednorazowego kontenera (<i>--rm</i>).")

    # ===================================================== 13. WordPress (rozdz. 11)
    f += H1("13", "Aplikacja wielokontenerowa — WordPress (rozdział 11 książki)")
    f += [P("Za pomocą <i>docker&nbsp;compose</i> uruchomiono dwukontenerową aplikację WordPress: bazę "
            "MySQL i serwer CMS opisane jednym plikiem <i>compose.yaml</i> (załącznik&nbsp;C). Compose "
            "samodzielnie utworzył dedykowaną sieć i woluminy, a kontenery uruchomił w kolejności wynikającej z zależności "
            "(<i>depends_on</i>). Instalator WordPress odpowiadał na porcie&nbsp;8080 (rysunek&nbsp;13.1).")]
    f += fig(13, "Instalator WordPress uruchomiony przez docker compose (port 8080)",
             "faza11_wordpress.png", 180)
    f += [P("Potwierdzono działanie wbudowanego rozwiązywania nazw w sieci Compose — serwer CMS łączy się z bazą "
            "po nazwie usługi <i>database</i>, a nie po adresie IP (listing&nbsp;13.1).")]
    f += lst(13,
             "$ cd compose && docker compose up -d\n"
             " Network compose_wordpress-network  Created\n"
             " Volume  compose_database_data      Created\n"
             " Volume  compose_wordpress_files    Created\n"
             " Container database_mysql  Started\n"
             " Container wordpress_cms   Started\n"
             "$ docker exec wordpress_cms getent hosts database   # DNS sieci Compose\n"
             "172.19.0.2   database",
             "Uruchomienie stosu przez Compose i rozwiązywanie nazwy bazy w jego sieci.")

    # ===================================================== 14. Greenbone (rozdz. 12)
    f += H1("14", "Skaner podatności Greenbone (rozdział 12 książki)")
    f += [P("Greenbone Vulnerability Management (GVM) to otwarty system skanowania podatności zbudowany wokół "
            "silnika OpenVAS. Działa w oparciu o regularnie aktualizowane bazy (<i>feedy</i>): testy podatności "
            "(NVT), dane SCAP (m.in.&nbsp;CVE) i biuletyny CERT. Wersja społecznościowa wdrażana jest jako zestaw "
            "współpracujących kontenerów (rysunek&nbsp;14.1).")]
    f += sch(14, "Składniki stosu Greenbone Community Edition", SchematGreenbone())
    f += [P("Wersję społecznościową wdraża się poleceniem <i>docker&nbsp;compose</i> na podstawie gotowego pliku "
            "z dokumentacji Greenbone. Polecenie <i>docker&nbsp;compose&nbsp;pull</i> pobiera cały stos — 19 obrazów: "
            "silnik skanujący, menedżer zadań, interfejs webowy, bazy danych oraz kontenery feedów (podatności, "
            "SCAP, CERT). Najważniejsze z nich wraz z rozmiarami zestawia tabela&nbsp;14.1 — same feedy zajmują "
            "kilka gigabajtów, co pokazuje skalę baz podatności.")]
    f += tbl(14, "Główne obrazy stosu Greenbone Community Edition (docker compose pull)",
             [["Obraz", "Rola w stosie", "Rozmiar"],
              ["openvas-scanner + ospd-openvas", "silnik skanujący", "544 MB + 835 MB"],
              ["gvmd", "menedżer zadań i raportów", "744 MB"],
              ["gsad + gsa", "interfejs webowy (GSA)", "122 MB + 14 MB"],
              ["pg-gvm (PostgreSQL) + redis", "baza danych i pamięć robocza", "510 MB + 139 MB"],
              ["vulnerability-tests", "feed testów podatności (NVT)", "2,55 GB"],
              ["scap-data", "feed danych SCAP (m.in. CVE)", "1,81 GB"],
              ["cert-bund-data + dfn-cert-data", "feedy biuletynów CERT", "138 MB + 65 MB"]],
             [2.6, 2.9, 1.5], wyrownanie=["L", "L", "L"], rozmiar=8.2)
    f += [P("Cały stos uruchamia jedno polecenie <i>docker&nbsp;compose&nbsp;up&nbsp;-d</i>: Compose tworzy "
            "dedykowaną sieć i woluminy, a następnie startuje kontenery w kolejności wynikającej z ich "
            "zależności i stanu zdrowia (<i>healthcheck</i>) — listing&nbsp;14.1. Kontener konfiguracyjny "
            "<i>gvm-config</i> wykonuje swoje zadanie jednorazowo i kończy pracę (stan <i>Exited</i>), co jest "
            "zachowaniem prawidłowym.")]
    f += lst(14,
             "$ cd greenbone-community-edition && docker compose up -d\n"
             " Network greenbone-community-edition_default        Created\n"
             " Volume  ...gvmd_data_vol / ...vt_data_vol / ...     Created\n"
             " Container ...-pg-gvm-1             Healthy\n"
             " Container ...-gvmd-1               Started\n"
             " Container ...-ospd-openvas-1       Started\n"
             " Container ...-openvasd-1           Started\n"
             " Container ...-gsad-1               Started\n"
             " Container ...-gsa-1                Healthy\n"
             " Container ...-nginx-1              Started\n"
             " Container ...-gvm-config-1         Exited    # zadanie jednorazowe",
             "Uruchomienie stosu Greenbone poleceniem docker compose up -d.")
    f += [P("Po starcie stos pobiera i przetwarza feedy — to proces długotrwały; w tym wdrożeniu pełna "
            "synchronizacja (SCAP, CERT, testy podatności) trwała około półtorej godziny i zakończyła się "
            "kompletem baz (listing&nbsp;14.2).")]
    f += lst(14,
             "# stan synchronizacji feedów sprawdzany co ok. 90 s (fragment dziennika):\n"
             "=== feedwatch start 2026-12-04 20:43:51 ===\n"
             "2026-12-04 20:43:51  scap=0 cert=1 vt_gvmd=0 vt_ospd=0\n"
             "2026-12-04 20:45:22  scap=0 cert=1 vt_gvmd=0 vt_ospd=1\n"
             "...\n"
             "2026-12-04 22:11:34  scap=1 cert=1 vt_gvmd=0 vt_ospd=1\n"
             "2026-12-04 22:13:04  scap=1 cert=1 vt_gvmd=2 vt_ospd=1\n"
             "=== FEED SYNC DONE 2026-12-04 22:13:05 (iter 60) ===",
             "Dziennik synchronizacji baz podatności Greenbone (fragment).")
    f += [P("Dostęp do interfejsu GSA różni się od opisu książkowego: w aktualnej wersji włączone jest "
            "generowanie certyfikatu TLS, więc aplikacja jest dostępna przez HTTPS, a konto <i>admin</i> tworzone "
            "jest automatycznie przy pierwszym starcie (szczegóły w sekcji&nbsp;20). Ekran logowania oraz panel pulpitu "
            "z liczbą zsynchronizowanych testów podatności (196&nbsp;390 NVT) pokazuje rysunek&nbsp;14.2.")]
    f += fig2(14, "Greenbone Security Assistant — logowanie (po lewej) i panel NVTs by Severity Class na pulpicie (po prawej)",
              "faza12_login.png", "faza12_dashboard.png", 185)
    f += [P("Aby skaner mógł zbadać Metasploitable2 po nazwie, utworzono dodatkową sieć laboratoryjną i "
            "podłączono do niej skaner (<i>ospd-openvas</i>) oraz cel. Skuteczność tego połączenia potwierdza "
            "listing&nbsp;14.3: skaner rozwiązuje nazwę celu <i>metasploitable</i> i widzi jego otwarte porty.")]
    f += lst(14,
             "$ docker network create laboratorium\n"
             "$ docker network connect laboratorium metasploitable\n"
             "$ docker network connect laboratorium greenbone-...-ospd-openvas-1\n"
             "# skaner rozwiązuje nazwę celu (wspólna sieć użytkownika):\n"
             "$ docker exec ...ospd-openvas-1 getent hosts metasploitable\n"
             "172.20.0.2      metasploitable\n"
             "# i widzi otwarte porty celu (test łączności TCP):\n"
             "port 21 OPEN      # vsftpd\n"
             "port 80 OPEN      # Apache\n"
             "port 3306 OPEN    # MySQL",
             "Podłączenie celu i skanera do wspólnej sieci oraz test łączności po nazwie.")
    f += [P("W interfejsie GSA zdefiniowano następnie <i>Target</i> (host celu, lista "
            "portów <i>All IANA assigned TCP</i>, test żywotności <i>Consider Hosts as Alive</i>) oraz <i>Task</i> (skaner OpenVAS "
            "Default, konfiguracja <i>Full and fast</i>) — fragmenty obu formularzy pokazuje rysunek&nbsp;14.3.")]
    f += fig2(14, "Definicja celu (New Target, po lewej) i zadania skanowania (New Task, po prawej) w GSA",
              "faza12_target_form.png", "faza12_task_form.png", 218)
    f += [P("Uruchomione zadanie skanowało cel około godziny; jego status śledzono na liście zadań "
            "(rysunek&nbsp;14.4). Wynik — raport z listą podatności — omówiono w sekcji&nbsp;15.")]
    f += fig(14, "Lista zadań GSA — skan celu w trakcie wykonywania", "faza12_task_running.png", 330)
    f += [P("Zdefiniowany cel i zadanie widoczne są też na listach <i>Targets</i> i <i>Tasks</i> interfejsu "
            "GSA (rysunek&nbsp;14.5), z których zarządza się skanowaniem i śledzi jego stan.")]
    f += fig2(14, "Lista celów (Targets, po lewej) i lista zadań (Tasks, po prawej) w GSA",
              "faza12_target_list.png", "faza12_task_list.png", 222)

    # ===================================================== 15. Raport GVM (rozdz. 13)
    f += H1("15", "Raport GVM i analiza podatności (rozdział 13 książki)")
    f += [P("Po zakończeniu skanu (czas trwania ok.&nbsp;godziny) Greenbone wygenerował raport dostępny w GSA. "
            "Raport grupuje wyniki w zakładki (<i>Results</i>, <i>Hosts</i>, <i>Ports</i>, <i>Operating "
            "Systems</i>, <i>CVEs</i> i inne) — rysunek&nbsp;15.1.")]
    f += fig2(15, "Podsumowanie raportu (po lewej) i rozpoznany system celu — Ubuntu 8.04 (po prawej)",
              "faza13_report_info.png", "faza13_report_os.png", 218)
    f += [P("Skaner wykrył na maszynie Metasploitable2 bardzo wiele słabości. W widoku domyślnym (jakość "
            "wykrycia <i>min_qod=70</i>) rozkład według klas ryzyka przedstawia tabela&nbsp;15.1, a "
            "graficznie — rysunek&nbsp;15.2. Najwyższa ocena ryzyka wyniosła <b>10,0 (Critical)</b>. Parametr "
            "QoD (<i>Quality of Detection</i>) to pewność wykrycia w procentach — filtr <i>min_qod=70</i> pomija "
            "wyniki o pewności poniżej 70% (tu 346 z 601).")]
    f += tbl(15, "Rozkład wyników skanu według klas ryzyka (min_qod=70)",
             [["Klasa ryzyka", "Liczba", "Uwagi"],
              ["Critical (krytyczne)", "14", "najwyższa ocena 10,0 (m.in. TWiki, dRuby)"],
              ["High (wysokie)", "14", "—"],
              ["Medium (średnie)", "66", "—"],
              ["Low (niskie)", "9", "—"],
              ["Log (informacyjne)", "152", "—"],
              ["Razem (min_qod=70 / bez filtra)", "255 / 601", "w tym 103 wyniki poza klasą Log"]],
             [2.6, 1.2, 4], wyrownanie=["L", "C", "L"])
    f += fig(15, "Widok Results — rozkład klas ryzyka i najpoważniejsze wykryte podatności",
             "faza13_report_results.png", 320)
    f += [P("<b>Czym jest CVE.</b> CVE (<i>Common Vulnerabilities and Exposures</i>) to publiczny, ujednolicony "
            "katalog znanych podatności; każdej przypisany jest unikalny identyfikator (np.&nbsp;"
            "<i>CVE-2007-2447</i>), co pozwala jednoznacznie powiązać wynik skanera, opis techniczny i "
            "zalecaną naprawę pochodzące z różnych źródeł. Dotkliwość podatności wyraża natomiast ocena CVSS "
            "(<i>Common Vulnerability Scoring System</i>) w skali 0–10, od której zależy klasa ryzyka: Low "
            "0,1–3,9, Medium 4,0–6,9, High 7,0–8,9, Critical 9,0–10,0; klasa Log obejmuje wyniki czysto "
            "informacyjne.")]
    f += [P("<b>Analiza wybranych podatności.</b> Zgodnie z zasadami ćwiczenia analizę prowadzono <b>wyłącznie na "
            "lokalnej maszynie Metasploitable2</b> w wydzielonej sieci laboratoryjnej. Celem jest zrozumienie mechanizmu i "
            "obrony, a nie tworzenie gotowego „przepisu” na atak. Każdą podatność opisano według schematu "
            "<i>podatność&nbsp;→ charakter&nbsp;→ skutek&nbsp;→ zalecana naprawa</i> "
            "(tabela&nbsp;15.2).")]
    f += tbl(15, "Wybrane podatności Metasploitable2 — charakter, skutek i zalecana naprawa",
             [["Podatność (CVE)", "Charakter", "Skutek w laboratorium", "Zalecana naprawa"],
              ["Usługi r-* — rlogin/rsh (CVE-1999-0651)",
               "nieszyfrowane usługi oparte na zaufaniu",
               "dostęp z uprawnieniami roota bez podania hasła",
               "wyłączyć usługi r-*; zastąpić je SSH z uwierzytelnianiem kluczem; usunąć wpisy zaufania"],
              ["Samba „username map script” (CVE-2007-2447)",
               "wstrzyknięcie polecenia w parametr usługi",
               "wykonanie poleceń z uprawnieniami roota",
               "aktualizacja Samby (≥ 3.0.25); usunięcie podatnej opcji; ograniczenie dostępu"],
              ["distcc (CVE-2004-2687)",
               "brak kontroli dostępu do demona",
               "wykonanie poleceń jako użytkownik usługi",
               "ograniczyć dostęp (opcja allow, zapora); nie wystawiać poza zaufaną sieć"],
              ["PostgreSQL — słabe/domyślne hasło",
               "domyślne poświadczenia (postgres:postgres)",
               "dostęp do bazy bez ataku siłowego",
               "silne, unikalne hasła; restrykcyjny pg_hba.conf; brak nasłuchu publicznego"]],
             [2.4, 2.2, 2.3, 2.9], rozmiar=8.0)
    f += [P("<b>Potwierdzenie realności podatności.</b> Aby sprawdzić, że ostrzeżenia skanera nie są fałszywe, "
            "cztery podatności z tabeli&nbsp;15.2 zweryfikowano na lokalnej maszynie Metasploitable2 w izolowanej "
            "sieci laboratoryjnej. Listing&nbsp;15.1 pokazuje wyłącznie <b>skutek</b> — uzyskany poziom dostępu — "
            "bez szczegółów technicznych ataku. Wynik (dostęp roota bez hasła) jednoznacznie potwierdza, że luki "
            "są rzeczywiste i wymagają pilnej naprawy.")]
    f += lst(15,
             "# weryfikacja w izolowanej sieci; cel: metasploitable (wyłącznie lokalny)\n"
             "# 1) usługi r-* — rlogin/rsh (CVE-1999-0651)\n"
             "    -> id: uid=0(root)          # dostęp roota bez podania hasła\n"
             "# 2) Samba username map script (CVE-2007-2447)\n"
             "    -> id: uid=0(root)          # wykonanie poleceń jako root\n"
             "# 3) distcc (CVE-2004-2687)\n"
             "    -> id: uid=1(daemon)        # wykonanie poleceń z uprawnieniami usługi\n"
             "# 4) PostgreSQL — domyślne hasło (postgres:postgres)\n"
             "    -> PostgreSQL 8.3.1         # dostęp do bazy bez ataku siłowego",
             "Skutek weryfikacji podatności — uzyskany poziom dostępu (bez szczegółów ataku).")
    f += [P("<b>Wspólny wniosek obronny.</b> Większość tych podatności wynika z przestarzałego, "
            "nieaktualizowanego oprogramowania i słabej konfiguracji. Podstawą obrony są więc: regularne "
            "aktualizacje, wyłączanie zbędnych usług, silne uwierzytelnianie oraz segmentacja sieci ograniczająca "
            "zasięg ewentualnego naruszenia. Raport skanera służy przy tym jako lista priorytetów: w pierwszej "
            "kolejności usuwa się luki krytyczne dostępne zdalnie bez uwierzytelnienia, a po wprowadzeniu "
            "poprawek skan powtarza się, aby potwierdzić ich skuteczność.")]

    # ===================================================== 16. Juice Shop (rozdz. 14)
    f += H1("16", "OWASP Juice Shop — podatności aplikacji webowej (rozdział 14 książki)")
    f += [P("OWASP Juice Shop to nowoczesna aplikacja webowa z celowo wprowadzonymi licznymi podatnościami, służąca do nauki "
            "bezpieczeństwa aplikacji. Uruchomiono ją jako kontener (port&nbsp;3000) i odnaleziono ukrytą tablicę "
            "postępu <i>Score Board</i> (rysunek&nbsp;16.1). Dalszą pracę prowadzono wyłącznie na tym lokalnym "
            "celu, w ujęciu edukacyjnym — z naciskiem na mechanizm podatności i sposób obrony.")]
    f += fig2(16, "OWASP Juice Shop — katalog sklepu (po lewej) i tablica postępu Score Board (po prawej)",
              "faza14_katalog.png", "faza14_scoreboard.png", 218)
    f += [P("Punktem wejścia pierwszej z omawianych podatności jest zwykły formularz logowania aplikacji "
            "(rysunek&nbsp;16.2) — to w jego polach dane użytkownika trafiają do zapytania SQL.")]
    f += fig(16, "Ekran logowania OWASP Juice Shop — formularz będący celem wstrzyknięcia SQL",
             "faza14_login.png", 300)
    f += [P("Zademonstrowano dwie klasyczne podatności warstwy aplikacyjnej: obejście logowania przez "
            "wstrzyknięcie SQL oraz Cross-Site Scripting typu DOM (rysunek&nbsp;16.3). Ich charakter i zalecaną "
            "obronę zestawiono w tabeli&nbsp;16.1 — z naciskiem na mechanizm podatności i sposób obrony, a nie "
            "na technikę ataku.")]
    f += fig2(16, "Skutek wstrzyknięcia SQL — zalogowanie jako administrator (po lewej) i wykonany skrypt DOM XSS (po prawej)",
              "faza14_sqli.png", "faza14_xss.png", 218)
    f += tbl(16, "Podatności Juice Shop — mechanizm, skutek i zalecana obrona",
             [["Podatność", "Mechanizm", "Skutek w laboratorium", "Zalecana obrona"],
              ["Wstrzyknięcie SQL (logowanie)",
               "dane z formularza trafiają do zapytania SQL bez parametryzacji, zmieniając jego logikę",
               "obejście logowania — dostęp do konta administratora",
               "zapytania parametryzowane (prepared statements); walidacja danych; zasada najmniejszych uprawnień"],
              ["Cross-Site Scripting (DOM XSS)",
               "treść od użytkownika wstawiana do DOM bez odkażania",
               "wykonanie skryptu w przeglądarce ofiary",
               "odkażanie i kodowanie danych wyjściowych; polityka CSP; brak zaufania do surowych danych"]],
             [2.1, 3.2, 2.4, 3.1], rozmiar=8.0)
    f += [P("Obie podatności to podręcznikowe przykłady z listy OWASP Top&nbsp;10; w obu przypadkach obrona sprowadza się do "
            "poprawnego traktowania danych pochodzących od użytkownika — nie wolno im ufać ani na wejściu "
            "(zapytania), ani na wyjściu (renderowanie).")]

    # ===================================================== 17. Dodatek A — DockerHub
    f += H1("17", "Dodatek A — publikacja własnego obrazu w DockerHub")
    f += [P("Opublikowano zbudowany obraz <i>nmap</i> w publicznym rejestrze DockerHub (konto "
            "<i>cebularz2005</i>). Po zalogowaniu do rejestru (<i>docker&nbsp;login</i>) "
            "obraz oznaczono nazwą konta, wysłano (<i>push</i>), usunięto "
            "lokalnie, a następnie pobrano z rejestru (<i>pull</i>) i uruchomiono — zgodność skrótu "
            "(<i>digest</i>) przy wysyłaniu i pobieraniu potwierdza, że to ten sam obraz (listing&nbsp;17.1).")]
    f += lst(17,
             "$ docker tag nmap cebularz2005/nmap\n"
             "$ docker image push cebularz2005/nmap:latest\n"
             "5d24496f3829: Pushed            # tylko warstwa z nmap faktycznie wysłana\n"
             "latest: digest: sha256:d5f6918fad2b...aecc5 size: 947\n"
             "$ docker rmi nmap:latest cebularz2005/nmap:latest    # usunięcie lokalne\n"
             "$ docker pull cebularz2005/nmap:latest\n"
             "Digest: sha256:d5f6918fad2b...aecc5    # ten sam skrót co przy push\n"
             "$ docker run --rm cebularz2005/nmap nmap --version\n"
             "Nmap version 7.95 ( https://nmap.org )",
             "Oznaczenie, wysłanie, ponowne pobranie i uruchomienie obrazu z DockerHub.")
    f += [P("Istnienie i publiczny charakter repozytorium potwierdza także strona serwisu DockerHub "
            "(rysunek&nbsp;17.1): widoczny jest obraz typu <i>Image</i>, pojedynczy znacznik <i>latest</i> "
            "dla architektury <i>linux/amd64</i>, rozmiar skompresowany ok.&nbsp;73&nbsp;MB oraz ten sam "
            "skrót co w konsoli.")]
    f += fig2(17, "Repozytorium cebularz2005/nmap w DockerHub — przegląd (po lewej) i znacznik latest (po prawej)",
              "faza15_dockerhub_overview.png", "faza15_dockerhub_tags.png", 222,
              )

    # ===================================================== 18. Dodatki B i C
    f += H1("18", "Dodatki B i C — narzędzia i źródła dalszej nauki")
    f += [P("Dodatek&nbsp;B książki zbiera narzędzia bezpieczeństwa, które można uruchomić w kontenerach; wybrane "
            "z nich zestawia tabela&nbsp;18.1 (ujęcie opisowe, bez uruchamiania). Dodatek&nbsp;C wskazuje "
            "platformy wyzwań <i>Capture the Flag</i> (CTF) jako naturalny kierunek dalszego, samodzielnego "
            "doskonalenia zdobytych umiejętności.")]
    f += tbl(18, "Wybrane narzędzia bezpieczeństwa uruchamiane w kontenerach (Dodatek B)",
             [["Narzędzie", "Kategoria", "Zastosowanie"],
              ["OWASP ZAP", "skaner aplikacji WWW", "wykrywanie podatności webowych, proxy przechwytujące"],
              ["WPScan", "skaner WordPress", "wykrywanie luk w motywach i wtyczkach WordPressa"],
              ["Suricata / Snort", "IDS/IPS", "wykrywanie i blokowanie ruchu sieciowego wg reguł"],
              ["Zeek", "analiza sieci", "pasywny monitoring i zapis metadanych ruchu"],
              ["Splunk", "SIEM / analiza logów", "zbieranie i korelacja zdarzeń bezpieczeństwa"],
              ["Chkrootkit", "wykrywanie rootkitów", "sprawdzanie systemu pod kątem śladów włamania"],
              ["Peepdf", "analiza plików PDF", "badanie potencjalnie złośliwych dokumentów"]],
             [1.5, 1.8, 4], wyrownanie=["L", "L", "L"])

    # ===================================================== 19. Zgodność z książką
    f += H1("19", "Zestawienie zgodności z zakresem książki")
    f += [P("Tabela&nbsp;19.1 potwierdza, że zrealizowano kolejne rozdziały i podrozdziały książki Godzisza, oraz "
            "wskazuje, gdzie w sprawozdaniu udokumentowano każdy etap.")]
    f += tbl(19, "Zgodność zrealizowanego zakresu z układem książki",
             [["Rozdz. książki", "Zakres", "Sekcja"],
              ["1. Czym jest Docker", "podstawy teoretyczne konteneryzacji", "2"],
              ["2. Instalacja Dockera (2.1–2.9)", "instalacja z repozytorium, praca bez sudo", "4"],
              ["3. Obrazy", "pobieranie, przeglądanie, usuwanie, wyszukiwanie", "5"],
              ["4. Kontenery", "pełny cykl życia, exec, współdzielone jądro", "6"],
              ["5. Sieci", "sieci domyślne i własne, connect/disconnect", "7"],
              ["6. Metasploitable2", "wydzielona sieć, inwentaryzacja usług (nmap -sV)", "8"],
              ["7. DVWA (7.3–7.5)", "porty, docker cp, modyfikacja php.ini", "9"],
              ["8. Kali z GUI", "środowisko XFCE i serwer VNC w kontenerze", "10"],
              ["9. Dockerfile (9.1–9.8)", "budowa własnego obrazu, instrukcje Dockerfile", "11"],
              ["10. Woluminy (10.1–10.7)", "wolumin nazwany, bind mount, trwałość danych", "12"],
              ["11. Aplikacja wielokontenerowa", "WordPress przez docker compose, sieć i DNS", "13"],
              ["12. Greenbone", "wdrożenie stosu, feedy, Target i Task, skan", "14"],
              ["13. Raport GVM", "analiza raportu, CVE, podatności i naprawa", "15"],
              ["14. Juice Shop (14.3–14.5)", "Score Board, SQL injection, DOM XSS", "16"],
              ["Dodatek A", "publikacja obrazu w DockerHub (push/pull)", "17"],
              ["Dodatki B, C", "narzędzia w kontenerach, CTF", "18"]],
             [2.4, 4.6, 0.9], wyrownanie=["L", "L", "C"], rozmiar=8.2)

    # ===================================================== 20. Odstępstwa
    f += H1("20", "Odstępstwa od wersji książkowej")
    f += [P("Od czasu wydania książki część jej poleceń uległa dezaktualizacji lub dotyczyła innej wersji "
            "oprogramowania. W takich miejscach wykonano aktualny, działający wariant i odnotowano różnicę "
            "(tabela&nbsp;20.1). Odstępstwa nie zmieniły merytorycznego przebiegu ćwiczenia.")]
    f += tbl(20, "Zestawienie odstępstw od wersji książkowej",
             [["Element", "Wersja książkowa", "Zastosowane rozwiązanie", "Powód"],
              ["System", "Ubuntu 24.04", "Ubuntu 20.04.6 LTS (repo focal)",
               "faktyczna wersja maszyny; dobór repozytorium Dockera"],
              ["Klucz repo Dockera", "apt-key", "keyring w /etc/apt/keyrings",
               "apt-key jest wycofywany"],
              ["Greenbone — plik Compose", "docker-compose-22.4.yml", "aktualny plik (feedy 24.10)",
               "zgodność z bieżącą dokumentacją Greenbone"],
              ["Dostęp do GSA", "http://localhost:9392", "https://127.0.0.1 (TLS)",
               "włączone generowanie certyfikatu w nowej wersji"],
              ["Konto admin GSA", "tworzone ręcznie", "tworzone automatycznie",
               "zmiana zachowania stosu Greenbone"],
              ["Lustro pakietów Kali", "oficjalne lustro", "lustro zapasowe (RWTH Aachen)",
               "chwilowa niedostępność luster oficjalnych (HTTP 503)"],
              ["Pulpit XFCE w kontenerze", "domyślny start", "bezpośredni start komponentów",
               "konflikt z profilem seccomp; nie osłabiano izolacji"],
              ["Test łączności (sekcja 7)", "fping po adresie i po nazwie", "nmap i getent (sekcje 8 i 13)",
               "nieudana doinstalacja fping w obrazie Kali"]],
             [1.5, 2.1, 2.6, 3.2], rozmiar=7.9)

    # ===================================================== 21. Wnioski
    f += H1("21", "Wnioski")
    f += [P("Ćwiczenie przeprowadzono w całości, przechodząc pełną drogę od instalacji silnika Docker, "
            "przez podstawowe pojęcia konteneryzacji, aż po rozbudowane narzędzia bezpieczeństwa. Taki układ "
            "pozwolił nie tylko poznać pojedyncze polecenia, lecz także zobaczyć, jak elementy Dockera łączą się w "
            "powtarzalne stanowisko laboratoryjne.")]
    f += [P("Potwierdzono w praktyce kluczową różnicę między konteneryzacją a wirtualizacją: kontenery "
            "współdzielą jądro gospodarza — co sprawdzono, odczytując tę samą wersję jądra "
            "(<i>5.15.0-139-generic</i>) wewnątrz kontenera i na hoście — dzięki czemu startują niemal "
            "natychmiast i są lekkie, a jednocześnie pozostają odseparowane przestrzeniami nazw. Prześledzono "
            "cykl życia obrazów i kontenerów, budowę własnych obrazów z pliku <i>Dockerfile</i>, trwałe "
            "przechowywanie danych w woluminach oraz komunikację usług w sieciach Dockera, w tym automatyczne "
            "rozwiązywanie nazw, na którym opiera się składanie aplikacji wielokontenerowych.")]
    f += [P("Druga część ćwiczenia pokazała, że Docker jest wygodnym i bezpiecznym środowiskiem do nauki "
            "cyberbezpieczeństwa. Skaner Greenbone — po pobraniu 19 obrazów i jednorazowej synchronizacji bazy "
            "196&nbsp;390 testów podatności — wykrył w maszynie Metasploitable2 liczne znane podatności: "
            "14&nbsp;krytycznych, 14&nbsp;wysokich, 66&nbsp;średnich i 9&nbsp;niskich (najwyższa ocena ryzyka "
            "10,0). Wybrane z nich omówiono według schematu <i>podatność&nbsp;→ charakter&nbsp;→ skutek"
            "&nbsp;→ naprawa</i>, a w aplikacji Juice Shop zademonstrowano typowe błędy warstwy aplikacyjnej "
            "(wstrzyknięcie SQL, Cross-Site Scripting) wraz ze sposobami obrony.")]
    f += [P("Najważniejszy wniosek praktyczny dotyczy samej metody: konteneryzacja daje <b>powtarzalne, "
            "jednorazowe i odseparowane</b> środowiska. Podatny cel czy sondę uruchamia się jednym "
            "poleceniem (skaner Greenbone wymaga jednorazowej, dłuższej synchronizacji baz) i usuwa bez śladu, a "
            "ćwiczenia ofensywne można zamknąć w lokalnej, wydzielonej sieci — przy ograniczonym ryzyku dla systemu "
            "gospodarza i sieci zewnętrznych. Dzięki temu Docker jest naturalnym narzędziem "
            "zarówno dydaktyki, jak i codziennej pracy w obszarze bezpieczeństwa. Zdobyte umiejętności stanowią "
            "podstawę do dalszego samodzielnego doskonalenia, np.&nbsp;w formule wyzwań CTF.")]

    # ===================================================== Załączniki
    f += H1("22", "Załączniki")
    f += [P("Poniżej zebrano pliki źródłowe wykorzystane do budowy własnych obrazów oraz aplikacji "
            "wielokontenerowej.")]
    f += lst(22,
             "FROM kalilinux/kali-rolling:latest\n"
             "LABEL Creator=\"Oleh Kropyva\"\n"
             "# Obejście chwilowej niedostępności oficjalnych luster Kali (HTTP 503) —\n"
             "# ustawienie działającego lustra zapasowego na czas budowy obrazu:\n"
             "RUN rm -f /etc/apt/sources.list.d/* && \\\n"
             "    echo \"deb http://ftp.halifax.rwth-aachen.de/kali kali-rolling main contrib non-free non-free-firmware\" \\\n"
             "    > /etc/apt/sources.list\n"
             "RUN apt-get update && apt-get install -y \\\n"
             "    net-tools netdiscover nmap dsniff bettercap metasploit-framework \\\n"
             "    apache2 ssh telnet ettercap-text-only sqlmap hydra netcat-traditional\n"
             "EXPOSE 80\n"
             "CMD [\"apachectl\",\"-D\",\"FOREGROUND\"]",
             "Plik Dockerfile obrazu kali-my-image (sekcja 11).",
             przed=H2("22.1", "Załącznik A — Dockerfile obrazu kali-my-image"))
    f += lst(22,
             "FROM debian\n"
             "RUN apt-get update && apt-get install -y nmap\n"
             "WORKDIR /root\n"
             "CMD [\"nmap\"]",
             "Plik Dockerfile obrazu nmap (sekcje 12 i 17).",
             przed=H2("22.2", "Załącznik B — Dockerfile obrazu nmap"))
    f += [P("Komplet materiałów z ćwiczenia — niniejsze sprawozdanie wraz ze źródłami generatora, pełne "
            "listingi konsoli, pliki <i>Dockerfile</i> i <i>compose.yaml</i> oraz zrzuty ekranu interfejsów "
            "webowych — udostępniono w publicznym repozytorium. Jego zawartość zestawia tabela&nbsp;22.1.")]
    f += tbl(22, "Zawartość repozytorium z materiałami ćwiczenia",
             [["Katalog", "Zawartość"],
              ["sprawozdanie/", "niniejszy dokument (PDF) oraz jego generator (ReportLab)"],
              ["logi/", "surowe listingi konsoli z kolejnych faz i raporty GVM (XML)"],
              ["docker/", "pliki <i>Dockerfile</i> obrazów kali-my-image i nmap"],
              ["compose/", "plik <i>compose.yaml</i> aplikacji WordPress"],
              ["zrzuty/", "pełne zrzuty ekranu interfejsów webowych i pulpitu Kali"]],
             [1.7, 5.3], wyrownanie=["L", "L"], rozmiar=8.4)
    f += lst(22,
             "services:\n"
             "  database:\n"
             "    image: mysql:latest\n"
             "    container_name: database_mysql\n"
             "    volumes:\n"
             "      - database_data:/var/lib/mysql\n"
             "    restart: always\n"
             "    environment:\n"
             "      MYSQL_ROOT_PASSWORD: uczymysiedokera\n"
             "      MYSQL_DATABASE: wordpress\n"
             "      MYSQL_USER: uzytkownik\n"
             "      MYSQL_PASSWORD: haslo\n"
             "    networks:\n"
             "      - wordpress-network\n"
             "  wordpress:\n"
             "    depends_on:\n"
             "      - database\n"
             "    image: wordpress:latest\n"
             "    container_name: wordpress_cms\n"
             "    volumes:\n"
             "      - wordpress_files:/var/www/html\n"
             "    restart: always\n"
             "    environment:\n"
             "      WORDPRESS_DB_HOST: database:3306\n"
             "      WORDPRESS_DB_USER: uzytkownik\n"
             "      WORDPRESS_DB_PASSWORD: haslo\n"
             "      WORDPRESS_DB_NAME: wordpress\n"
             "    ports:\n"
             "      - \"8080:80\"\n"
             "    networks:\n"
             "      - wordpress-network\n"
             "volumes:\n"
             "  database_data:\n"
             "  wordpress_files:\n"
             "networks:\n"
             "  wordpress-network:\n"
             "    driver: bridge",
             "Plik compose.yaml aplikacji WordPress (sekcja 13).",
             przed=H2("22.3", "Załącznik C — compose.yaml aplikacji WordPress"))
    f += [P(f'<b>Wszystkie materiały z ćwiczenia</b> są dostępne w publicznym repozytorium GitHub:<br/>'
            f'<a href="{REPO}">{REPO}</a>', u.S_RAMKA)]
    return f


if __name__ == "__main__":
    out = "CBSA_IZIwE_IP_2.3_Kropyva_Sroda_0800.pdf"
    u.zbuduj(out, META, LOGO, lambda: (_R.clear(), _T.clear(), _L.clear(), tresc())[-1])
    print("GOTOWE ->", out)
