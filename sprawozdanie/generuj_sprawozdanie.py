# -*- coding: utf-8 -*-
"""Sprawozdanie CBSA — Laboratorium cyberbezpieczeństwa w Dockerze.
Składanie przez ReportLab (uklad.py). Uruchom:  python3 generuj_sprawozdanie.py
Wynik: CBSA_IZIwE_IP_2.3_Kropyva_Sroda_0800.pdf
Rysunki/listingi/tabele numerowane numerem sekcji: Rysunek <sekcja>.<n>."""
from collections import defaultdict
import uklad as u
from uklad import (P, Naglowek, punkty,
                   SchematVM, SchematWarstwy, SchematSiec, SchematGreenbone,
                   SchematCykl, SchematObrazKali, SchematWolumin, SchematLab,
                   SchematPrzeplywGVM, SchematObronaWGlab)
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
    PROWADZACY="",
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
    f += [P("Wybór między obiema technologiami jest w istocie wyborem kompromisu. Tam, gdzie potrzebna jest "
            "najsilniejsza izolacja — uruchamianie kodu niezaufanego lub oddzielenie środowisk o różnych "
            "wymaganiach bezpieczeństwa — lepszym rozwiązaniem pozostaje maszyna wirtualna z własnym jądrem. "
            "Kontenery wybiera się tam, gdzie liczą się gęstość, szybkość i powtarzalność, a współdzielone jądro "
            "jest akceptowalnym ryzykiem. W praktyce obie technologie się łączy: kontenery uruchamia się "
            "<i>wewnątrz</i> maszyny wirtualnej — tak jak w niniejszym ćwiczeniu — co daje jednocześnie wygodę "
            "kontenerów i dodatkową warstwę izolacji od systemu gospodarza.")]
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

    f += [P("Skoro uruchomienie obrazu jest zaufaniem jego twórcy, integralność obrazów można dodatkowo "
            "weryfikować kryptograficznie. Rejestry udostępniają skróty (<i>digest</i>) jednoznacznie "
            "identyfikujące zawartość, a mechanizm podpisów (<i>Docker&nbsp;Content&nbsp;Trust</i>) pozwala "
            "sprawdzić, że obraz pochodzi od oczekiwanego wydawcy i nie został podmieniony. W połączeniu z "
            "pobieraniem wyłącznie z zaufanych źródeł jest to podstawowa obrona przed atakami na łańcuch dostaw "
            "oprogramowania.")]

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

    f += [P("Każdy port opublikowany na gospodarzu (opcja <i>-p</i>) powiększa powierzchnię ataku — udostępnia "
            "usługę kontenera poza jego siecią. Dlatego publikuje się tylko porty rzeczywiście potrzebne, a "
            "usługi pomocnicze (np.&nbsp;bazy danych) pozostawia się widoczne wyłącznie w sieci wewnętrznej. "
            "Zasadę tę zastosowano przy aplikacji WordPress, w której baza MySQL nie ma portu wystawionego na "
            "hosta (sekcja&nbsp;13).")]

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

    f += [P("Słabsza izolacja kontenera nie oznacza, że pozostaje się na niej samej — stosuje się warstwowy "
            "model obrony, w którym kilka niezależnych barier ogranicza skutki ewentualnego przełamania. Pierwszą "
            "warstwę stanowi w tym ćwiczeniu maszyna wirtualna z własnym jądrem, drugą — wydzielona sieć "
            "użytkownika zamykająca ruch testowy w jednym segmencie, a trzecią sama izolacja kontenera oparta na "
            "przestrzeniach nazw i grupach kontrolnych. Powierzchnię ataku samego kontenera można dodatkowo "
            "ograniczać mechanizmami jądra i Dockera: zawężeniem nadanych procesowi zdolności (capabilities), "
            "domyślnym profilem seccomp ograniczającym dostępne wywołania systemowe, uruchamianiem usługi bez "
            "uprawnień roota oraz uruchamianiem kontenera z systemem plików dostępnym tylko do odczytu. Każdy z "
            "tych środków zmniejsza to, co napastnik mógłby osiągnąć po opanowaniu procesu w kontenerze, w "
            "szczególności jego oddziaływanie na współdzielone jądro. Obowiązuje tu prosta zależność: im mniej "
            "nadanych uprawnień i otwartych dróg, tym mniejszy zasięg potencjalnego naruszenia. Żaden pojedynczy "
            "mechanizm nie jest przy tym uznawany za wystarczający — dopiero ich nałożenie daje izolację "
            "odpowiednią dla laboratorium badającego celowo podatne systemy.")]

    f += [P("Pojęcia używane w dalszej części sprawozdania zestawia dla porządku tabela&nbsp;2.2.")]
    f += tbl(2, "Kluczowe pojęcia używane w sprawozdaniu",
             [["Pojęcie", "Znaczenie"],
              ["Obraz / kontener", "niezmienny szablon tylko do odczytu / jego uruchomiona instancja"],
              ["Warstwa", "przyrostowa, współdzielona część obrazu tworzona przez instrukcję Dockerfile"],
              ["Rejestr / digest", "repozytorium obrazów (np. DockerHub) / skrót jednoznacznie identyfikujący obraz"],
              ["Wolumin / bind mount", "trwałe dane zarządzane przez Dockera / podpięty katalog hosta"],
              ["namespaces / cgroups", "mechanizmy jądra: izolacja widoku zasobów / ograniczanie zasobów"],
              ["Sieć bridge", "prywatna sieć wirtualna kontenerów z dostępem na zewnątrz przez NAT"],
              ["CVE", "identyfikator znanej podatności w publicznym katalogu (np. CVE-2007-2447)"],
              ["CVSS", "ocena dotkliwości podatności w skali 0–10"],
              ["QoD", "pewność wykrycia podatności przez skaner (Quality of Detection, w %)"],
              ["NVT / SCAP / feed", "test podatności OpenVAS / dane m.in. o CVE / regularnie aktualizowana baza"]],
             [1.9, 5.1], wyrownanie=["L", "L"], rozmiar=8.2)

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

    f += [P("Całościowy układ stanowiska — segmenty sieci Dockera i uruchomione w nich cele — przedstawia "
            "rysunek&nbsp;3.1. Poszczególne elementy (sieci użytkownika, aplikacje treningowe, skaner Greenbone) "
            "omówiono szczegółowo w kolejnych sekcjach; mapa służy jako orientacja w całości laboratorium.")]
    f += sch(3, "Mapa laboratorium — segmenty sieci Dockera i ich kontenery", SchematLab())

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
    f += [P("<b>Pozostałe metody instalacji — wykonanie.</b> Oprócz drogi podstawowej (Ubuntu z repozytorium "
            "Dockera) pozostałe warianty opisane w książce wykonano realnie, uruchamiając procedurę każdej "
            "dystrybucji w jej własnym kontenerze; zestawiono je w podrozdziale&nbsp;4.1.")]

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

    f += [P("<b>Konsekwencja dla bezpieczeństwa.</b> Dodanie konta do grupy <i>docker</i> jest wygodne, ale w "
            "praktyce zrównuje je w prawach z administratorem: kto może wydawać polecenia Dockerowi, ten może "
            "uruchomić kontener montujący cały system plików gospodarza i tą drogą przejąć nad nim pełną kontrolę. "
            "W laboratorium jest to akceptowalne, lecz na serwerze produkcyjnym dostęp do grupy <i>docker</i> "
            "traktuje się równie restrykcyjnie jak dostęp do konta <i>root</i>. Instalacja z oficjalnego, "
            "podpisanego repozytorium (klucz GPG w <i>keyring</i>) zapewnia natomiast integralność samego silnika "
            "— pakiety pochodzą z zaufanego źródła, a nie z przypadkowego lustra.")]

    f += [P("W środowiskach produkcyjnych coraz częściej stosuje się dodatkowo tryb <i>rootless</i>, w którym sam "
            "demon Dockera pracuje bez uprawnień administratora — ogranicza to skutki ewentualnego przełamania "
            "kontenera. W laboratorium pozostano przy trybie standardowym z grupą <i>docker</i>, który jest "
            "wystarczający do celów dydaktycznych, a zarazem dobrze ilustruje omówione wyżej ryzyko.")]

    # --- U1: pozostałe metody instalacji wykonane na żywo w kontenerach ---
    f += H2("4.1", "Pozostałe metody instalacji — wykonanie")
    f += [P("Metody instalacji opisane w rozdziale&nbsp;2 książki wykonano realnie, uruchamiając procedurę każdej "
            "dystrybucji w <b>jej własnym kontenerze</b> (<i>docker&nbsp;run&nbsp;--rm&nbsp;&lt;obraz&gt;</i>). "
            "W zwykłym kontenerze demon <i>dockerd</i> nie wystartuje bez trybu uprzywilejowanego — i nie taki jest "
            "cel: dokumentowana jest <b>poprawna instalacja pakietów oraz wersja binariów</b> zgodnie z procedurą "
            "książki, a nie uruchamianie zagnieżdżonego demona. Instalację z oficjalnego repozytorium Docker "
            "przeprowadzono na Debianie, Fedorze i Rocky&nbsp;Linuksie (odpowiedniku CentOS/RHEL) — listing&nbsp;4.4.")]
    f += lst(4,
             "# --- Debian 12 (2.1) ---   docker run --rm debian:12 bash -lc '...'\n"
             "$ apt-get install -y ca-certificates curl gnupg\n"
             "$ curl -fsSL https://download.docker.com/linux/debian/gpg \\\n"
             "    | gpg --dearmor -o /etc/apt/keyrings/docker.gpg\n"
             "# wpis źródła (bookworm stable) w /etc/apt/sources.list.d/docker.list\n"
             "$ apt-get update && apt-get install -y docker-ce docker-ce-cli containerd.io\n"
             "$ dockerd --version\n"
             "Docker version 29.10.2, build d47b472\n"
             "# --- Fedora 40 (2.3) ---   docker run --rm fedora:40 bash -lc '...'\n"
             "$ dnf -y install dnf-plugins-core\n"
             "$ dnf config-manager --add-repo https://download.docker.com/linux/fedora/docker-ce.repo\n"
             "$ dnf -y install docker-ce docker-ce-cli containerd.io\n"
             "$ dockerd --version\n"
             "Docker version 28.1.1, build 01f442b\n"
             "# --- CentOS/RHEL -> Rocky Linux 9 (2.4) ---   docker run --rm rockylinux:9 bash -lc '...'\n"
             "$ yum install -y yum-utils\n"
             "$ yum-config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo\n"
             "$ yum install -y docker-ce docker-ce-cli containerd.io\n"
             "$ docker --version\n"
             "Docker version 29.10.2, build 57d3ebd",
             "Instalacja z oficjalnego repozytorium Docker — Debian, Fedora, Rocky Linux (osobne kontenery).")
    f += [P("Na Fedorze&nbsp;40 użyto składni <i>dnf config-manager --add-repo</i> (dnf&nbsp;4); w najnowszych "
            "wydaniach z dnf&nbsp;5 równoważne polecenie to <i>dnf config-manager addrepo --from-repofile=…</i>. "
            "Na RHEL książka wskazuje też <b>Podman</b> jako domyślny, zgodny z Dockerem zamiennik silnika — "
            "w dystrybucjach Red&nbsp;Hata bywa on preferowany zamiast pakietów <i>docker-ce</i>. "
            "Alternatywne, nierepozytoryjne metody instalacji zestawia listing&nbsp;4.5.")]
    f += lst(4,
             "# --- pakiet dystrybucyjny docker.io (2.2.1) ---   docker run --rm ubuntu:20.04 bash -lc '...'\n"
             "$ apt-get update && apt-get install -y docker.io\n"
             "$ dockerd --version\n"
             "Docker version 26.1.3, build 26.1.3-0ubuntu1~20.04.1   # prostsza instalacja, starszy silnik\n"
             "# --- instalacja „z paczki” — pojedynczy pakiet + menedżer niskiego poziomu (2.5) ---\n"
             "$ curl -fsSLO .../docker-ce-cli_29.10.2-1~debian.12~bookworm_amd64.deb\n"
             "$ dpkg -i docker-ce-cli_29.10.2-1~debian.12~bookworm_amd64.deb   # Debian/Ubuntu\n"
             "Setting up docker-ce-cli (5:29.10.2-1~debian.12~bookworm) ...\n"
             "$ dnf install ./docker-ce-cli-28.1.1-1.fc40.x86_64.rpm            # Fedora (rpm -i / dnf)\n"
             "Docker version 28.1.1, build 4eba377\n"
             "# --- pliki binarne (2.6) — statyczne archiwum, bez menedżera pakietów ---\n"
             "$ curl -fsSLO https://download.docker.com/linux/static/stable/x86_64/docker-29.10.2.tgz\n"
             "$ tar xzvf docker-29.10.2.tgz   # -> docker/ (dockerd, docker, containerd, runc, ...)\n"
             "$ ./docker/dockerd --version\n"
             "Docker version 29.10.2, build d47b472",
             "Metody alternatywne — pakiet dystrybucyjny, instalacja „z paczki” i pliki binarne.")
    f += [P("Zestawienie potwierdza prawidłowość książkowego rozróżnienia metod. Repozytorium oficjalne daje "
            "najnowszy silnik (29.10.2) wraz z wtyczką <i>compose</i>; pakiet dystrybucyjny <i>docker.io</i> jest "
            "najprostszy, lecz dostarcza wersję starszą (26.1.3); instalacja „z paczki” menedżerem niskiego "
            "poziomu (<i>dpkg</i>/<i>rpm</i>) nie rozwiązuje zależności samodzielnie, a pliki binarne wymagają "
            "ręcznej konfiguracji usługi. Z punktu widzenia bezpieczeństwa preferowana jest droga repozytoryjna: "
            "pakiety są podpisane i aktualizowane wraz z systemem, podczas gdy ręcznie pobrane binaria trzeba "
            "śledzić i aktualizować samodzielnie.")]

    # --- U2: typowe błędy instalacji (rozdz. 2.8) ---
    f += H2("4.2", "Typowe błędy instalacji")
    f += [P("Zgodnie z podrozdziałem&nbsp;2.8 książki odtworzono trzy najczęstsze błędy pojawiające się przy "
            "instalacji i pierwszym uruchomieniu Dockera oraz pokazano ich naprawę (listing&nbsp;4.6).")]
    f += lst(4,
             "# 1) demon Docker nie jest uruchomiony — klient nie łączy się z gniazdem:\n"
             "$ docker ps\n"
             "Cannot connect to the Docker daemon at unix:///var/run/docker.sock. Is the docker daemon running?\n"
             "# naprawa:\n"
             "$ sudo systemctl start docker        # lub: sudo service docker start\n"
             "# 2) zduplikowane repozytorium — ten sam wpis źródła w dwóch plikach:\n"
             "$ apt-get update\n"
             "W: Target Packages (stable/binary-amd64/Packages) is configured multiple times in\n"
             "   /etc/apt/sources.list.d/docker-copy.list:1 and /etc/apt/sources.list.d/docker.list:1\n"
             "# naprawa: usunąć powielony plik źródła (jeden wpis dla danej wersji)\n"
             "# 3) brak uprawnień — użytkownik spoza grupy docker, bez sudo:\n"
             "$ docker ps\n"
             "permission denied while trying to connect to the docker API at unix:///var/run/docker.sock\n"
             "# naprawa (zob. sekcja 4): sudo usermod -aG docker $USER  + ponowne logowanie",
             "Trzy typowe błędy instalacji Dockera i ich naprawa (odtworzone w kontenerach).")
    f += [P("Wszystkie trzy błędy mają wspólny mianownik organizacyjny, nie tylko techniczny: pierwszy to kwestia "
            "poprawnego uruchomienia usługi, drugi — higieny konfiguracji źródeł pakietów (unikania powielonych "
            "wpisów, które zmuszają menedżer do rozstrzygania kolizji), a trzeci wiąże się wprost z omówionym w "
            "sekcji&nbsp;4 ryzykiem grupy <i>docker</i> — nadanie do niej dostępu usuwa komunikat o braku uprawnień, "
            "lecz równocześnie zrównuje konto w prawach z administratorem.")]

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

    f += [P("<b>Pochodzenie obrazu ma znaczenie.</b> Rejestr udostępnia zarówno obrazy oficjalne (oznaczone w "
            "kolumnie <i>OFFICIAL</i>), jak i obrazy dowolnych użytkowników, których nikt nie weryfikuje. "
            "Uruchomienie obrazu jest w istocie zaufaniem jego autorowi, dlatego pobiera się je ze znanych źródeł "
            "i przypina do konkretnego znacznika lub skrótu (<i>digest</i>), zamiast polegać na ruchomym "
            "<i>latest</i>. Widoczne na listingu&nbsp;5.1 odległe daty utworzenia wynikają z celowo wyzerowanego "
            "znacznika czasu w obrazach budowanych powtarzalnie — to przypomnienie, że metadanych obrazu nie "
            "należy mylić z jego faktyczną aktualnością, którą ocenia się po wersji zawartego oprogramowania.")]

    # --- U3: obrazy linuksowe a obrazy Windows (opisowo, rozdz. 3.4) ---
    f += H2("5.1", "Obrazy linuksowe a obrazy Windows")
    f += [P("Książka zaznacza (podrozdział&nbsp;3.4), że obrazy dzielą się na linuksowe i windowsowe, oraz że nie "
            "są one wymienne. Kontener współdzieli jądro systemu gospodarza, dlatego <b>obrazy i kontenery Windows "
            "działają wyłącznie na hoście Windows</b> (w wydaniu co najmniej Pro, z włączoną wirtualizacją "
            "Hyper-V) i nie uruchomią się na Linuksie ani na macOS. W odwrotną stronę obrazy linuksowe są "
            "przenośne: uruchamia się je na Linuksie wprost, a na Windowsie i macOS — poprzez lekką maszynę "
            "wirtualną z jądrem Linux, którą zapewnia Docker&nbsp;Desktop.")]
    f += [P("Z tego powodu w całym ćwiczeniu użyto <b>wyłącznie obrazów linuksowych</b> (Ubuntu, Debian, Kali, "
            "DVWA, WordPress, Metasploitable2, stos Greenbone, Juice Shop). Zapewnia to przenośność — ten sam "
            "zestaw obrazów działa niezależnie od tego, czy gospodarzem jest Linux, Windows czy macOS — i pozwala "
            "odtworzyć laboratorium na dowolnej platformie bez zmiany poleceń.")]
    f += [P("Rozróżnienie to ma również znaczenie praktyczne dla bezpieczeństwa i zgodności: przełączanie silnika "
            "między kontenerami linuksowymi a windowsowymi jest możliwe tylko na hoście Windows i wyklucza "
            "jednoczesne uruchamianie obu rodzajów. W laboratorium skupionym na usługach sieciowych i aplikacjach "
            "webowych naturalnym i wystarczającym wyborem pozostają obrazy linuksowe.")]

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

    f += sch(6, "Cykl życia kontenera — od obrazu do usunięcia", SchematCykl())
    f += [P("Zależności między tymi stanami podsumowuje rysunek&nbsp;6.1. Polecenie <i>run</i> jest skrótem na "
            "<i>create</i>&nbsp;+&nbsp;<i>start</i>, a zatrzymany kontener nie znika — nadal zajmuje miejsce na "
            "dysku i można go ponownie uruchomić albo usunąć (<i>rm</i>); zbiorczo porządkuje je "
            "<i>container&nbsp;prune</i>. Ta jawna granica między stanami „utworzony”, „działający” i "
            "„zatrzymany” jest podstawą traktowania kontenera jako zasobu jednorazowego: cel treningowy lub "
            "sondę powołuje się na czas zadania i kasuje bez śladu, nie pozostawiając zmian w systemie gospodarza.")]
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

    f += [P("Kontener uruchamia się w trybie dołączonym (wyjście widoczne na terminalu) lub odłączonym "
            "(<i>-d</i>, praca w tle). Do działającego kontenera można zajrzeć poleceniem <i>docker&nbsp;logs</i> "
            "albo wejść do jego powłoki przez <i>docker&nbsp;exec</i>. Ta obserwowalność ma znaczenie dla "
            "bezpieczeństwa — pozwala sprawdzić, co usługa faktycznie robi, i wprowadzić zmianę bez zatrzymywania "
            "jej pracy, co wykorzystano m.in. przy edycji konfiguracji PHP w sekcji&nbsp;9.")]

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
    f += [P("Zaletę własnej sieci — <b>wbudowane rozwiązywanie nazw</b> — potwierdzono testem łączności narzędziem "
            "<i>fping</i> (podrozdział&nbsp;5.5 książki). Narzędzia nie ma w bazowym obrazie Kali, więc najpierw je "
            "doinstalowano w uruchomionym kontenerze, a następnie wywołano wobec drugiego kontenera <b>po jego "
            "nazwie</b>; odpowiedź <i>is&nbsp;alive</i> potwierdza, że w sieci użytkownika kontenery odnajdują się "
            "po nazwie bez znajomości adresu IP (listing&nbsp;7.2).")]
    f += lst(7,
             "# fping brak w obrazie bazowym Kali — doinstalowano w kontenerze kali1:\n"
             "$ docker exec kali1 apt-get install -y fping\n"
             "$ docker exec kali1 fping -v\n"
             "fping: Version 5.5\n"
             "# test PO NAZWIE drugiego kontenera (zaleta sieci użytkownika — wbudowany DNS):\n"
             "$ docker exec kali1 fping kali2\n"
             "kali2 is alive\n"
             "# dla porównania — po adresie IP:\n"
             "$ docker exec kali1 fping 172.19.0.3\n"
             "172.19.0.3 is alive\n"
             "# potwierdzenie rozwiązywania nazwy w sieci „nauka”:\n"
             "$ docker exec kali1 getent hosts kali2\n"
             "172.19.0.3      kali2",
             "Test łączności <i>fping</i> — kontener odnaleziony po nazwie w sieci użytkownika.")
    f += [P("Wbudowane rozwiązywanie nazw potwierdziły także kolejne kroki ćwiczenia: skaner <i>nmap</i> odnalazł "
            "cel po nazwie w sieci <i>nauka</i> (listing&nbsp;8.1), a serwer WordPress łączył się z bazą po nazwie "
            "usługi (listing&nbsp;13.1). Oficjalne lustro pakietów Kali było przy tym chwilowo niedostępne "
            "(HTTP&nbsp;503), dlatego <i>fping</i> pobrano z działającego lustra zapasowego — różnicę odnotowano "
            "w sekcji&nbsp;20.")]

    f += [P("<b>Co to daje.</b> Przeniesienie celów do osobnej sieci użytkownika (w dalszych ćwiczeniach — sieci "
            "<i>nauka</i>) to nie tylko wygoda adresowania po nazwach, lecz przede wszystkim <b>ograniczenie "
            "zasięgu</b>: ruch skanera i podatne usługi zamykają się w jednym segmencie, odseparowanym od sieci "
            "domyślnej i pozostałych kontenerów. Dzięki temu ćwiczenia ofensywne nie wykraczają poza wyznaczony "
            "obszar, a całą sieć można po zajęciach usunąć jednym poleceniem. Jest to praktyczne zastosowanie "
            "segmentacji — jednej z podstawowych metod ograniczania skutków ewentualnego włamania.")]

    f += [P("Domyślna sieć <i>bridge</i> łączy ze sobą wszystkie podłączone do niej kontenery, co bywa "
            "niepożądane. Utworzenie osobnej sieci użytkownika dla każdej grupy usług wyznacza wyraźne granice "
            "między nimi, a opcja <i>--internal</i> pozwala dodatkowo odciąć segment od świata zewnętrznego, gdy "
            "cel ćwiczenia nie wymaga dostępu do internetu. Jest to prosty sposób na realizację zasady "
            "minimalnej łączności: usługi widzą tylko to, co muszą.")]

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
    f += [P("Pełną listę 21 otwartych portów wraz z rozpoznanymi usługami i ich wersjami zestawia "
            "tabela&nbsp;8.1 — to ona wyznacza powierzchnię ataku celu. Dla wielu usług skaner odczytał "
            "dokładną, przestarzałą wersję (np. <i>vsftpd&nbsp;2.3.4</i>, <i>Apache&nbsp;2.2.8</i>, "
            "<i>MySQL&nbsp;5.0.51a</i>), co bezpośrednio wskazuje znane podatności.")]
    f += tbl(8, "Usługi Metasploitable2 wykryte poleceniem nmap -sV (21 otwartych portów)",
             [["Port", "Usługa", "Wersja / uwagi"],
              ["21/tcp", "ftp", "vsftpd 2.3.4"],
              ["22/tcp", "ssh", "OpenSSH 4.7p1 Debian 8ubuntu1 (protocol 2.0)"],
              ["23/tcp", "telnet", "Linux telnetd"],
              ["25/tcp", "smtp", "Postfix smtpd"],
              ["80/tcp", "http", "Apache httpd 2.2.8 ((Ubuntu) DAV/2)"],
              ["111/tcp", "rpcbind", "2 (RPC #100000)"],
              ["139/tcp", "netbios-ssn", "Samba smbd 3.X - 4.X (workgroup: WORKGROUP)"],
              ["445/tcp", "netbios-ssn", "Samba smbd 3.X - 4.X (workgroup: WORKGROUP)"],
              ["512/tcp", "exec?", "—"],
              ["513/tcp", "login", "—"],
              ["514/tcp", "tcpwrapped", "—"],
              ["1099/tcp", "java-rmi", "GNU Classpath grmiregistry"],
              ["1524/tcp", "ingreslock?", "— (typowy port backdoora)"],
              ["2121/tcp", "ftp", "ProFTPD 1.3.1"],
              ["3306/tcp", "mysql", "MySQL 5.0.51a-3ubuntu5"],
              ["5432/tcp", "postgresql", "PostgreSQL DB 8.3.0 - 8.3.7"],
              ["5900/tcp", "vnc", "VNC (protocol 3.3)"],
              ["6000/tcp", "X11", "(access denied)"],
              ["6667/tcp", "irc", "UnrealIRCd"],
              ["8009/tcp", "ajp13", "Apache Jserv (Protocol v1.3)"],
              ["8180/tcp", "http", "Apache Tomcat/Coyote JSP engine 1.1"]],
             [0.9, 1.7, 3.8], wyrownanie=["L", "L", "L"], rozmiar=8.0)
    f += [P("Samo rozpoznanie wersji (<i>-sV</i>) jest tu kluczowe: to wersja, a nie numer portu, decyduje o "
            "podatności — ta sama usługa w nowszym wydaniu może być w pełni bezpieczna. Dlatego pierwszym krokiem "
            "obrony jest rzetelna inwentaryzacja usług: nie da się zabezpieczyć czegoś, o czym nie wiadomo, że "
            "działa i w jakiej wersji.")]
    f += [P("Konkretne zalecenia utwardzania (<i>hardening</i>) dla najważniejszych wykrytych usług zestawia "
            "tabela&nbsp;8.2 — w ujęciu „usługa&nbsp;→ dlaczego ryzykowna&nbsp;→ zalecenie”, niezależnie od "
            "pojedynczych identyfikatorów CVE (te analizuje sekcja&nbsp;15).")]
    f += tbl(8, "Zalecenia utwardzania dla usług wykrytych na celu",
             [["Usługa (port)", "Dlaczego ryzykowna", "Zalecenie utwardzania"],
              ["FTP — vsftpd, ProFTPD (21, 2121)",
               "przestarzałe wersje ze znanymi lukami",
               "zaktualizować lub wyłączyć; wymusić FTPS/SFTP"],
              ["Telnet (23)",
               "logowanie i dane przesyłane tekstem jawnym",
               "wyłączyć usługę; zastąpić ją SSH"],
              ["Usługi r-* — rlogin/rsh (513, 514)",
               "uwierzytelnianie oparte na zaufaniu, bez szyfrowania",
               "wyłączyć; zastąpić SSH z uwierzytelnianiem kluczem"],
              ["SMB / Samba (139, 445)",
               "stare wersje z podatnościami zdalnego wykonania kodu",
               "aktualizować; wyłączyć nieużywane udziały; ograniczyć dostęp"],
              ["HTTP / PHP — Apache 2.2.8 (80)",
               "przestarzały serwer i interpreter z licznymi CVE",
               "aktualizować; usunąć zbędne moduły i aplikacje (phpMyAdmin)"],
              ["Bazy danych — MySQL, PostgreSQL (3306, 5432)",
               "słabe lub domyślne hasła, nasłuch publiczny",
               "silne hasła; nie wystawiać portu na zewnątrz; restrykcyjny dostęp"],
              ["IRC — UnrealIRCd (6667)",
               "wersja z potwierdzonym backdoorem",
               "usunąć i zainstalować pakiet z zaufanego źródła"]],
             [2.1, 2.9, 3.0], rozmiar=7.8)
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

    f += [P("<b>Po co celowo podatna aplikacja.</b> DVWA zawiera wbudowane, włączane podatności oraz przełącznik "
            "poziomu bezpieczeństwa (<i>low/medium/high</i>), dzięki czemu tę samą lukę można obejrzeć w wersji "
            "podatnej i w wersji zabezpieczonej. Widoczny na stronie <i>Setup Check</i> parametr "
            "<i>allow_url_include</i> to przykład ustawienia PHP, które dopiero po włączeniu umożliwia ćwiczenia "
            "z dołączania plików (RFI) — stąd w stanie wyjściowym pozostaje wyłączone. Tak przygotowaną aplikację "
            "uruchamia się wyłącznie lokalnie, w wydzielonej sieci laboratorium; jej udostępnienie w sieci "
            "publicznej byłoby równoznaczne z zaproszeniem napastnika.")]

    f += [P("Polecenie <i>docker&nbsp;cp</i> kopiuje pliki między hostem a kontenerem w obie strony. Jest "
            "wygodne, ale pokazuje też wprost, że dostęp do Dockera oznacza dostęp do wnętrza każdego kontenera — "
            "kolejny argument za ścisłą kontrolą tego, kto należy do grupy <i>docker</i>. Do trwałego "
            "współdzielenia danych właściwszym narzędziem pozostają woluminy (sekcja&nbsp;12), a nie "
            "jednorazowe kopiowanie.")]

    f += [P("<b>Klucz reCAPTCHA (podrozdział&nbsp;7.4 książki).</b> Moduł DVWA „Insecure CAPTCHA” korzysta z usługi "
            "Google reCAPTCHA, której klucze przechowuje plik konfiguracyjny aplikacji "
            "<i>/var/www/html/config/config.inc.php</i> w polach <i>recaptcha_public_key</i> i "
            "<i>recaptcha_private_key</i>. W wyjściowej konfiguracji oba pola są puste (listing&nbsp;9.2).")]
    f += lst(9,
             "$ docker exec dvwa grep -n recaptcha /var/www/html/config/config.inc.php\n"
             "28:#   You'll need to generate your own keys at: https://www.google.com/recaptcha/admin/create\n"
             "29:$_DVWA[ 'recaptcha_public_key' ]  = '';\n"
             "30:$_DVWA[ 'recaptcha_private_key' ] = '';",
             "Pola kluczy reCAPTCHA w pliku konfiguracyjnym DVWA (stan wyjściowy — puste).")
    f += [P("Parę kluczy (publiczny i prywatny) pozyskuje się z panelu "
            "<i>https://www.google.com/recaptcha/admin/create</i>, rejestrując domenę aplikacji. W lokalnym "
            "laboratorium <b>nie jest to wymagane</b>: ćwiczenie nie jest wystawione w sieci publicznej, działa "
            "wyłącznie pod lokalnym adresem, więc moduł można przećwiczyć z pustymi kluczami. Puste pola są tu "
            "zatem świadomym stanem wyjściowym, a nie błędem konfiguracji.")]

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

    f += [P("<b>Co to daje i jaki ma koszt.</b> Uruchomienie pełnego pulpitu w kontenerze bywa potrzebne "
            "narzędziom wymagającym interfejsu graficznego, ale ma swoją cenę: powiększa obraz i rozszerza "
            "powierzchnię ataku o składniki środowiska graficznego oraz serwer VNC. W zastosowaniach, które tego "
            "nie wymagają, pozostaje się przy obrazach wyłącznie konsolowych — zgodnie z zasadą, że mniej "
            "zainstalowanych komponentów to mniej potencjalnych luk.")]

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
    f += [P("Szczegółowy przebieg samej budowy — kolejne instrukcje <i>Dockerfile</i> wykonywane przez "
            "<i>buildkit</i> — pokazuje listing&nbsp;11.2. Pojedyncza instrukcja <i>RUN</i> z instalacją narzędzi "
            "dołożyła 459 pakietów (ok.&nbsp;869&nbsp;MB archiwów, 3321&nbsp;MB na dysku), po czym warstwy "
            "wyeksportowano i zapisano jako nowy obraz.")]
    f += lst(11,
             "#1 [internal] load build definition from Dockerfile\n"
             "#1 transferring dockerfile: 662B done\n"
             "#4 [1/3] FROM docker.io/kalilinux/kali-rolling:latest\n"
             "#5 [2/3] RUN rm -f /etc/apt/sources.list.d/* &&     echo \"deb http://ftp.halifax.rwth-aachen.de/kali "
             "kali-rolling main contrib non-free non-free-firmware\"     > /etc/apt/sources.list\n"
             "#5 DONE 0.4s\n"
             "#6 [3/3] RUN apt-get update && apt-get install -y     net-tools netdiscover nmap dsniff bettercap "
             "metasploit-framework     apache2 ssh telnet ettercap-text-only sqlmap hydra netcat-traditional\n"
             "...\n"
             "#6 13.54 0 upgraded, 459 newly installed, 0 to remove and 4 not upgraded.\n"
             "#6 13.54 Need to get 869 MB of archives.\n"
             "#6 13.54 After this operation, 3321 MB of additional disk space will be used.\n"
             "...\n"
             "#6 DONE 507.6s\n"
             "#7 exporting to image\n"
             "#7 writing image sha256:8aae7dd0f6e84f41aab84e91906f353a1dbad535d455648e5e98fa7f251740b3 done\n"
             "#7 naming to docker.io/library/kali-my-image done",
             "Przebieg budowy obrazu kali-my-image (buildkit) — instrukcje Dockerfile krok po kroku.")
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

    f += sch(11, "Instrukcje pliku Dockerfile jako kolejne warstwy obrazu", SchematObrazKali())
    f += [P("Każda instrukcja <i>Dockerfile</i> tworzy osobną, niezmienną warstwę (rysunek&nbsp;11.2). Dzięki "
            "temu Docker może <i>buforować</i> warstwy: jeśli instrukcja i jej kontekst się nie zmieniają, przy "
            "kolejnej budowie wynik pobierany jest z pamięci podręcznej zamiast wykonywania od nowa — dlatego "
            "najrzadziej zmieniane instrukcje (obraz bazowy, instalacja pakietów) umieszcza się na początku "
            "pliku. Warstwy są też współdzielone między obrazami o wspólnej bazie, co oszczędza miejsce na dysku "
            "i czas pobierania.")]
    f += [P("Budowa własnego obrazu jest także decyzją o jego higienie i powierzchni ataku. Każdy doinstalowany "
            "pakiet dokłada kodu, który może zawierać luki, dlatego w obrazie umieszcza się wyłącznie składniki "
            "rzeczywiście potrzebne. Zbudowany tu obraz narzędziowy jest celowo rozbudowany — pojedyncza "
            "instrukcja instalacji dołożyła 459 pakietów i powiększyła obraz bazowy ze 124&nbsp;MB do 3,5&nbsp;GB "
            "— co jest uzasadnione dla kontenera Kali z kompletem narzędzi do nauki, lecz stanowi przeciwieństwo "
            "zasady obowiązującej przy obrazach usług produkcyjnych, gdzie dąży się do minimalnego zestawu "
            "pakietów i możliwie szczupłego obrazu bazowego. Obraz dziedziczy przy tym zaufanie dwóch źródeł — "
            "obrazu bazowego oraz repozytoriów, z których pobierane są pakiety — więc oba powinny pochodzić ze "
            "znanych i sprawdzonych luster. Istotna jest również świeżość budowy: ponowne zbudowanie obrazu "
            "pobiera aktualne wersje pakietów wraz z nałożonymi poprawkami, dlatego regularne odtwarzanie obrazu "
            "jest w praktyce sposobem utrzymania go w aktualnym stanie. Jest to bezpośredni wniosek z analizy "
            "celu Metasploitable2 (sekcja&nbsp;15) — to właśnie przestarzałe, nieaktualizowane oprogramowanie "
            "odpowiadało za większość wykrytych podatności.")]
    # ===================================================== 12. Woluminy (rozdz. 10)
    f += H1("12", "Woluminy — trwałe dane kontenerów (rozdział 10 książki)")
    f += [P("Utworzono wolumin nazwany i podłączono go do dwóch kontenerów jednocześnie: tekst zapisany w "
            "jednym kontenerze był natychmiast widoczny w drugim, a fizycznie plik znajdował się na hoście w "
            "katalogu woluminu. Zademonstrowano także <i>bind mount</i> — podpięcie katalogu hosta do wnętrza "
            "kontenera (listing&nbsp;12.1).")]
    f += sch(12, "Wolumin nazwany a montowanie katalogu hosta (bind mount)", SchematWolumin())
    f += [P("Obie metody trwałego przechowywania danych porównuje rysunek&nbsp;12.1. <b>Wolumin nazwany</b> jest "
            "w pełni zarządzany przez Dockera (katalog w <i>/var/lib/docker/volumes</i>) i nadaje się do "
            "współdzielenia danych między kontenerami oraz do danych, które mają przetrwać usunięcie kontenera. "
            "<b>Montowanie katalogu hosta</b> (<i>bind&nbsp;mount</i>) podpina konkretny katalog gospodarza — jest "
            "wygodne do wymiany plików z hostem (np. odbioru raportu ze skanu), ale wiąże kontener z układem "
            "katalogów danej maszyny. W obu przypadkach dane istnieją niezależnie od cyklu życia kontenera "
            "(rysunek&nbsp;6.1).")]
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

    f += [P("Woluminy ułatwiają też tworzenie kopii zapasowych: dane z woluminu nazwanego można skopiować na "
            "hosta pomocniczym kontenerem, który montuje jednocześnie wolumin i katalog gospodarza. To typowy "
            "sposób przenoszenia danych między środowiskami i zabezpieczania ich przed utratą — niezależny od "
            "losu samego kontenera usługi, który w każdej chwili można odtworzyć z obrazu.")]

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

    f += [P("<b>Co daje Compose.</b> Opisanie całej aplikacji w jednym pliku <i>compose.yaml</i> sprawia, że "
            "środowisko staje się <b>deklaratywne i powtarzalne</b>: jedno polecenie <i>up</i> tworzy sieć, "
            "woluminy i kontenery we właściwej kolejności (dzięki <i>depends_on</i>), a jedno <i>down</i> usuwa "
            "całość bez śladu. Baza danych nie jest wystawiana na port hosta — komunikuje się z serwerem CMS "
            "wyłącznie w wewnętrznej sieci stosu, co ogranicza jej powierzchnię ataku. Ten sam mechanizm posłużył "
            "później do wdrożenia wielokontenerowego skanera Greenbone (sekcja&nbsp;14).")]
    f += [P("Każdą usługę webową laboratorium udostępniono na wybranym porcie hosta, dzięki czemu można było "
            "korzystać z niej w przeglądarce maszyny gospodarza. Mapowania portów (port kontenera&nbsp;→ port "
            "hosta) zestawia tabela&nbsp;13.1; baza MySQL nie ma przypisanego portu hosta, ponieważ łączy się z "
            "nią wyłącznie serwer CMS w sieci wewnętrznej Compose.")]
    f += tbl(13, "Mapowanie portów usług laboratorium (port kontenera → port hosta)",
             [["Usługa", "Port w kontenerze", "Port hosta"],
              ["DVWA", "80", "80"],
              ["WordPress (CMS)", "80", "8080"],
              ["MySQL (baza WordPressa)", "3306", "— (tylko sieć wewnętrzna)"],
              ["OWASP Juice Shop", "3000", "3000"],
              ["kali-my-image / Apache", "80", "8080"],
              ["Greenbone GSA", "interfejs webowy", "HTTPS (nginx) — zob. sekcja 20"]],
             [2.5, 2.0, 2.3], wyrownanie=["L", "C", "L"], rozmiar=8.4)
    f += [P("Istotna uwaga dotyczy danych wrażliwych: hasła przekazuje się kontenerom przez zmienne środowiskowe "
            "lub dedykowany mechanizm <i>secrets</i>, nigdy nie wpisując ich na stałe do obrazu. Obraz bywa "
            "bowiem współdzielony i może trafić do rejestru (sekcja&nbsp;17), a wbudowane w niego poświadczenia "
            "stałyby się jawne dla każdego, kto go pobierze.")]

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
            "kilka gigabajtów, co pokazuje skalę baz podatności; pełny wykaz wszystkich 19 obrazów zawiera "
            "załącznik&nbsp;D (listing&nbsp;22.4). Przy pierwszym uruchomieniu Compose tworzy też "
            "dedykowaną sieć oraz 17 nazwanych woluminów — na trwałe bazy (PostgreSQL, feedy NVT/SCAP/CERT) i "
            "gniazda usług — dzięki czemu pobrane feedy nie giną po restarcie stosu.")]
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
             " Container ...-pg-gvm-1             Started\n"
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
    f += [P("Pełne zestawienie parametrów definiujących cel i zadanie skanowania zawiera tabela&nbsp;14.2.")]
    f += tbl(14, "Parametry skanu zdefiniowane w interfejsie GSA",
             [["Parametr", "Wartość", "Znaczenie"],
              ["Cel (Target)", "metasploitable", "skanowany host w sieci laboratoryjnej"],
              ["Lista portów", "All IANA assigned TCP", "pełny zakres portów TCP przypisanych przez IANA"],
              ["Test żywotności", "Consider Hosts as Alive", "host traktowany jako aktywny (bez wstępnego pingu)"],
              ["Skaner", "OpenVAS Default", "domyślny silnik skanujący"],
              ["Konfiguracja (Scan Config)", "Full and fast", "domyślny, zrównoważony zestaw testów"],
              ["Próg widoku", "min_qod = 70%", "pewność wykrycia odcinająca słabsze wyniki w podsumowaniu"]],
             [1.9, 2.3, 3.0], wyrownanie=["L", "L", "L"], rozmiar=8.1)
    f += [P("Uruchomione zadanie skanowało cel około godziny; jego status śledzono na liście zadań "
            "(rysunek&nbsp;14.4). Wynik — raport z listą podatności — omówiono w sekcji&nbsp;15.")]
    f += fig(14, "Lista zadań GSA — skan celu w trakcie wykonywania", "faza12_task_running.png", 330)
    f += [P("Zdefiniowany cel i zadanie widoczne są też na listach <i>Targets</i> i <i>Tasks</i> interfejsu "
            "GSA (rysunek&nbsp;14.5), z których zarządza się skanowaniem i śledzi jego stan.")]
    f += fig2(14, "Lista celów (Targets, po lewej) i lista zadań (Tasks, po prawej) w GSA",
              "faza12_target_list.png", "faza12_task_list.png", 222)

    f += [P("Drogę, jaką podczas skanu pokonują dane — od zlecenia zadania w GSA, przez silnik OpenVAS, po "
            "gotowy raport — przedstawia rysunek&nbsp;14.6.")]
    f += sch(14, "Przepływ danych skanowania Greenbone — od zadania w GSA przez silnik OpenVAS do raportu",
             SchematPrzeplywGVM())

    f += [P("<b>Dlaczego skaner złożono z wielu kontenerów.</b> Rozbicie systemu na osobne kontenery — silnik "
            "skanujący, menedżer zadań, interfejs webowy, bazy danych i feedy — upraszcza aktualizacje (każdy "
            "element można odświeżyć niezależnie) i pokazuje na realnym, złożonym przykładzie siłę woluminów oraz "
            "sieci Dockera. Dla jakości wyników rozstrzygająca jest aktualność feedów: skaner wykrywa wyłącznie "
            "podatności, które zna z baz, dlatego ich synchronizację powtarza się regularnie.")]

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
             "Skutek weryfikacji podatności — uzyskany poziom dostępu.")
    f += [P("<b>Przebieg eksploatacji.</b> Ponieważ weryfikację prowadzono na <b>lokalnym celu treningowym</b> "
            "Metasploitable2 w izolowanej sieci laboratorium, udokumentowanie użytych narzędzi i modułów jest "
            "częścią wykonanego zadania. Dla każdej z czterech podatności listing&nbsp;15.2 pokazuje użyty moduł "
            "lub narzędzie wraz z ładunkiem (<i>payload</i>) i uzyskanym wynikiem. Nacisk pozostaje obronny — "
            "zalecenia naprawy dla każdej pozycji zestawia tabela&nbsp;15.2.")]
    f += lst(15,
             "# cel: metasploitable (172.20.0.2), napastnik: Kali (172.20.0.4) — sieć izolowana\n"
             "# 1) rlogin/rsh (CVE-1999-0651)\n"
             "msf> use auxiliary/scanner/rservices/rsh_login   (USERNAME=root)\n"
             "[+] 172.20.0.2:514 - rsh 'root' from 'root' with no password.\n"
             "   session> id  ->  uid=0(root) gid=0(root)        # powłoka roota bez hasła\n"
             "# 2) Samba usermap_script (CVE-2007-2447)\n"
             "msf> use exploit/multi/samba/usermap_script       payload: cmd/unix/bind_perl\n"
             "   session> id  ->  uid=0(root) gid=0(root)        # wstrzyknięcie polecenia w pole logowania\n"
             "# 3) distcc (CVE-2004-2687)\n"
             "msf> use exploit/unix/misc/distcc_exec            payload: cmd/unix/bind_perl\n"
             "   session> id  ->  uid=1(daemon) gid=1(daemon)    # wykonanie poleceń jako usługa distcc\n"
             "# 4) PostgreSQL — domyślne hasło (postgres:postgres)\n"
             "$ PGPASSWORD=postgres psql -h metasploitable -U postgres -c 'select version();'\n"
             " PostgreSQL 8.3.1 on i486-pc-linux-gnu                # dostęp do bazy bez ataku siłowego",
             "Przebieg eksploatacji — użyty moduł/ładunek i uzyskany wynik dla każdej podatności.")
    f += [P("<b>Analiza surowego raportu (eksport XML).</b> Oprócz podsumowania z pulpitu GSA "
            "(tabela&nbsp;15.1) przeanalizowano raport wyeksportowany ze skanera w formacie XML. Eksport obejmuje "
            "klasy High–Log (filtr <i>levels=hmlg</i>, <i>min_qod=0</i>) i zawiera 504 wyniki o ocenie CVSS do "
            "8,8; klasa Critical (ujęta w podsumowaniu na pulpicie) nie jest w nim eksportowana. Dalsze wysokie "
            "podatności wykryte przez skaner — z portem, oceną CVSS, pewnością wykrycia (QoD) oraz "
            "identyfikatorami CVE, jeśli raport je podawał — zestawia tabela&nbsp;15.3.")]
    f += tbl(15, "Dalsze wysokie podatności z raportu GVM (eksport XML, klasa High)",
             [["Podatność (test NVT)", "Port", "CVSS", "QoD", "CVE"],
              ["PHP &lt; 8.1.30 / 8.2.24 / 8.3.12 — wiele podatności", "80/tcp", "8,8", "30", "CVE-2024-4577 i in."],
              ["PHP &lt; 7.4.30 / 8.0.20 / 8.1.7 — aktualizacja bezp.", "80/tcp", "8,8", "30", "CVE-2022-31625 i in."],
              ["PHP &lt; 5.6.36 / 7.0.30 / 7.1.17 / 7.2.5 — wiele podat.", "80/tcp", "8,8", "30", "CVE-2018-10546 i in."],
              ["ProFTPD &lt; 1.3.7 — wiele podatności", "general/tcp", "8,8", "30", "CVE-2020-9272, 9273"],
              ["Samba — zdalne wykonanie kodu (vfs_fruit)", "445/tcp", "8,8", "30", "CVE-2021-44142"],
              ["Samba — przepełnienie bufora (Kerberos)", "445/tcp", "8,8", "30", "CVE-2022-42898"],
              ["phpMyAdmin &lt; 4.9.4 / 5.0.1 — SQL injection", "80/tcp", "8,8", "30", "—"],
              ["PostgreSQL — wiele podatności (Mar 2015)", "5432/tcp", "8,8", "30", "—"],
              ["OpenSSH — wiele podatności", "22/tcp", "8,5", "30", "—"],
              ["PostgreSQL — wstrzyknięcie kodu i DoS", "5432/tcp", "8,3", "30", "—"]],
             [3.0, 1.0, 0.7, 0.6, 2.0], wyrownanie=["L", "L", "C", "C", "L"], rozmiar=7.6)
    f += [P("Wszystkie wpisy o najwyższej ocenie (8,3–8,8) mają niską pewność wykrycia (<i>QoD&nbsp;30</i>): "
            "skaner rozpoznał je po numerze wersji oprogramowania, bez aktywnego potwierdzenia. Osobną, w praktyce "
            "ważniejszą grupę stanowią podatności <b>potwierdzone aktywnie</b> (QoD&nbsp;70–95) — skaner nie tylko "
            "odczytał wersję, lecz faktycznie zaobserwował słabość. Choć ich ocena CVSS bywa nieco niższa, to "
            "właśnie je usuwa się w pierwszej kolejności (tabela&nbsp;15.4).")]
    f += tbl(15, "Podatności potwierdzone aktywnie przez skaner (QoD ≥ 70)",
             [["Podatność (test NVT)", "Port", "CVSS", "QoD", "Zalecana obrona"],
              ["UnrealIRCd — wykrycie backdoora (active check)", "6697/tcp", "7,5", "70",
               "usunąć podmieniony pakiet; instalować z zaufanych źródeł"],
              ["FTP — logowanie domyślnymi poświadczeniami", "21/tcp", "7,5", "95",
               "usunąć/zmienić konta domyślne; wymusić silne hasła"],
              ["rsh — nieszyfrowane logowanie (cleartext)", "514/tcp", "7,5", "80",
               "wyłączyć usługi r-*; zastąpić je SSH"],
              ["SSL/TLS — OpenSSL CCS (atak MitM)", "5432/tcp", "7,4", "70",
               "zaktualizować OpenSSL; wymusić aktualne wersje TLS"]],
             [2.3, 1.0, 0.7, 0.6, 2.9], wyrownanie=["L", "L", "C", "C", "L"], rozmiar=7.7)
    f += [P("<b>Od inwentaryzacji do podatności.</b> Zestawienie raportu GVM z wcześniejszym skanem <i>nmap</i> "
            "(tabela&nbsp;8.1) daje spójny obraz: dokładnie te usługi, które <i>nmap</i> rozpoznał jako "
            "przestarzałe — Samba, PHP/Apache, PostgreSQL, ProFTPD, UnrealIRCd — skaner podatności oznaczył "
            "następnie jako źródła większości wysokich i krytycznych ocen. Potwierdza to, że rozpoznanie wersji "
            "usług jest pierwszym krokiem, a skaner podatności dopasowuje je jedynie do baz znanych błędów. "
            "Wniosek obronny jest prosty: liczbę podatności najskuteczniej redukuje aktualizacja lub wyłączenie "
            "przestarzałych usług, a nie usuwanie pojedynczych luk.")]
    f += [P("<b>Powiązanie inwentaryzacji ze skanem — do poziomu pojedynczego wpisu.</b> Zestawienie z "
            "<i>nmap</i> można doprowadzić dalej niż do rodzin usług: pojedynczy otwarty port rozwija się u "
            "skanera w kilka wyników o różnej pewności. Portowi 445/tcp z inwentaryzacji (Samba smbd 3.X–4.X) "
            "odpowiada zarówno podatność potwierdzona aktywnie — wstrzyknięcie polecenia w parametr logowania "
            "(<i>CVE-2007-2447</i>), w laboratorium skutkujące dostępem na prawach roota — jak i dwa wpisy "
            "rozpoznane po wersji (<i>CVE-2021-44142</i>, <i>CVE-2022-42898</i>; CVSS&nbsp;8,8, QoD&nbsp;30). "
            "Podobnie porty 21/tcp (vsftpd 2.3.4) i 2121/tcp (ProFTPD 1.3.1) łączą potwierdzone logowanie "
            "domyślnymi poświadczeniami (7,5, QoD&nbsp;95) z wpisem wersyjnym ProFTPD&nbsp;&lt;&nbsp;1.3.7 "
            "(8,8, QoD&nbsp;30); port 5432/tcp (PostgreSQL 8.3) — potwierdzony atak MitM na OpenSSL (7,4, "
            "QoD&nbsp;70) z grupą wyników wersyjnych; a port 80/tcp (Apache 2.2.8) — liczne podatności PHP oraz "
            "wstrzyknięcie SQL w phpMyAdmin. Wniosek porządkujący pracę: tam, gdzie otwarty port z inwentaryzacji "
            "spotyka się z aktywnym potwierdzeniem skanera, dowód jest kompletny i naprawa nie wymaga dalszego "
            "sprawdzania; wpisy wersyjne z tego samego portu dołącza się do tej samej pozycji napraw, lecz "
            "dopiero po weryfikacji.")]
    f += [P("<b>Dwie miary pewności.</b> Skaner odróżnia podatności rozpoznane po numerze wersji (niska pewność, "
            "<i>QoD</i> ok.&nbsp;30) od potwierdzonych aktywnie (wysoka pewność, <i>QoD</i>&nbsp;70–95). "
            "Pierwsze bywają fałszywie dodatnie, gdy poprawkę nałożono bez zmiany numeru wersji; drugie skaner "
            "faktycznie zaobserwował. Różni się też zasięg obu źródeł: podsumowanie z pulpitu (tabela&nbsp;15.1) "
            "obejmuje wszystkie klasy wraz z krytycznymi, natomiast analizowany eksport XML zawężono filtrem do "
            "klas High–Log, dlatego w tabelach&nbsp;15.3 i&nbsp;15.4 klasa Critical nie występuje. Obie miary są "
            "komplementarne — ustalając kolejność napraw, łączy się ocenę CVSS z pewnością wykrycia i "
            "dostępnością usługi z sieci.")]
    f += [P("<b>Priorytetyzacja napraw jako iloczyn czynników.</b> Lista wyników skanera nie jest jeszcze listą "
            "zadań w kolejności pilności — porządkuje ją dopiero łączna ocena czterech czynników: ekspozycji "
            "usługi (czy jest osiągalna z segmentu i czy wymaga uwierzytelnienia), oceny CVSS (dotkliwości), "
            "pewności wykrycia QoD oraz łatwości naprawy (kosztu usunięcia). Samo sortowanie po CVSS myli, "
            "ponieważ wpisy o najwyższej w eksporcie ocenie 8,8 mają pewność QoD&nbsp;30 — rozpoznano je po "
            "numerze wersji i bywają fałszywie dodatnie, gdy poprawkę nałożono bez zmiany numeru wersji. Iloczyn "
            "czynników potrafi wywindować pozycje o umiarkowanej ocenie ponad te nominalnie groźniejsze: "
            "potwierdzone aktywnie i tanie w usunięciu domyślne poświadczenia FTP (21/tcp, CVSS&nbsp;7,5, "
            "QoD&nbsp;95), nieszyfrowane logowanie rsh (514/tcp, 7,5, QoD&nbsp;80) oraz backdoor UnrealIRCd "
            "(6697/tcp, 7,5, QoD&nbsp;70) usuwa się przez wyłączenie zbędnej usługi lub zmianę domyślnego konta, "
            "co daje największą redukcję ryzyka na jednostkę wysiłku. Wpisy o ocenie 8,8 pozostają wysoko na "
            "liście, lecz poprzedza je potwierdzenie realnej wersji — działanie na podstawie samego numeru grozi "
            "naprawą luki, której faktycznie nie ma.")]
    f += [P("Filtr <i>min_qod=70</i> odrzuca wyniki o niskiej pewności wykrycia — głównie rozpoznania po samym "
            "numerze wersji oprogramowania. Odcina 346 z 601 wyników (w tym 83 z 97 oznaczeń krytycznych), "
            "pozostawiając 255 wiarygodnych; to na nich skupia się naprawa. Pełny wpływ progu na rozkład klas "
            "ryzyka ujmuje tabela&nbsp;15.5.")]
    f += tbl(15, "Wpływ progu pewności wykrycia (QoD) na rozkład klas ryzyka",
             [["Klasa ryzyka (CVSS)", "Wszystkie (min_qod=0)", "Pewne (min_qod ≥ 70)", "Odcięte filtrem"],
              ["Critical (9,0–10,0)", "97", "14", "83"],
              ["High (7,0–8,9)", "115", "14", "101"],
              ["Medium (4,0–6,9)", "211", "66", "145"],
              ["Low (0,1–3,9)", "26", "9", "17"],
              ["Log (informacyjne)", "152", "152", "0"],
              ["Razem", "601", "255", "346"]],
             [2.3, 1.8, 1.8, 1.3], wyrownanie=["L", "C", "C", "C"], rozmiar=8.4)
    f += [P("Obrona działa warstwami — od segmentacji sieci, przez utwardzanie i aktualizację poszczególnych "
            "usług, po zasadę najmniejszych uprawnień; rysunek&nbsp;15.3 odwzorowuje powierzchnię ataku celu na "
            "odpowiadające jej warstwy zabezpieczeń.")]
    f += sch(15, "Od powierzchni ataku do obrony w głąb — warstwy zabezpieczeń celu", SchematObronaWGlab())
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
    f += [P("<b>Potwierdzenie obu podatności.</b> Celem był lokalny, treningowy kontener Juice&nbsp;Shop, czyli "
            "publiczne ćwiczenie projektu OWASP. Listing&nbsp;16.1 opisuje, co zrobiono i po czym widać skutek. "
            "Wnioski o obronie pozostają bez zmian.")]
    f += lst(16,
             "# 1) Wstrzyknięcie SQL: logowanie bez hasła (cel: localhost:3000, ćwiczenie OWASP)\n"
             "#    zapytanie logowania staje się zawsze prawdziwe -> zwraca pierwszego użytkownika (admina)\n"
             "#    skutek: aplikacja pokazuje zalogowane konto administratora (rysunek 16.3)\n"
             "# 2) DOM XSS — pole wyszukiwania\n"
             "#    ładunek: <iframe src=\"javascript:alert(`xss`)\">\n"
             "#    treść zapytania trafia do DOM bez odkażania (bypassSecurityTrustHtml) -> skrypt wykonany\n"
             "    (dialog przechwycony przez automat: message = \"xss\")",
             "Potwierdzenie obu podatności w Juice Shop: wstrzyknięcie SQL i DOM XSS.")
    f += [P("Obie podatności to podręcznikowe przykłady z listy OWASP Top&nbsp;10; w obu przypadkach obrona sprowadza się do "
            "poprawnego traktowania danych pochodzących od użytkownika — nie wolno im ufać ani na wejściu "
            "(zapytania), ani na wyjściu (renderowanie).")]
    f += [P("Obie zademonstrowane podatności pokazują, że aplikacja webowa stanowi inną powierzchnię ataku niż "
            "system operacyjny i usługi, którymi zajmowały się wcześniejsze sekcje. Różnią się one miejscem "
            "wykonania: wstrzyknięcie SQL działa po stronie serwera — nadużywa zaufania aplikacji do danych "
            "wejściowych i godzi w jej zaplecze oraz bazę danych, podczas gdy Cross-Site Scripting wykonuje się "
            "po stronie klienta, w przeglądarce ofiary, i uderza w jej sesję oraz dane. Luki serwerowe usuwa się "
            "zatem po stronie aplikacji i bazy, a klienckie — po stronie przeglądarki, czyli w innym miejscu i "
            "innymi środkami. Istotne jest przy tym, że utwardzenie warstwy infrastruktury nie chroni przed "
            "błędami warstwy aplikacyjnej. Nawet host z w pełni zaktualizowanymi usługami i poprawnie "
            "odseparowaną siecią pozostaje podatny, jeśli uruchomiona na nim aplikacja nieprawidłowo przetwarza "
            "dane użytkownika — przyjmuje je bowiem w sposób zamierzony, na opublikowanym porcie. Dlatego "
            "bezpieczeństwo aplikacji webowych traktuje się jako obszar odrębny, uzupełniający utwardzanie "
            "systemu i sieci, a nie je zastępujący.")]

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
             "The push refers to repository [docker.io/cebularz2005/nmap]\n"
             "5a13ab4fd379: Mounted from library/debian      # warstwy bazowe już w rejestrze\n"
             "5f70bf18a086: Mounted from library/wordpress\n"
             "5d24496f3829: Pushed                           # tylko warstwa z nmap faktycznie wysłana\n"
             "latest: digest: sha256:d5f6918fad2b610c6b3794a92bd9d82a7d6ef128f515d3b481b13b11244aecc5 size: 947\n"
             "$ docker rmi nmap:latest cebularz2005/nmap:latest    # usunięcie lokalne\n"
             "$ docker pull cebularz2005/nmap:latest\n"
             "133e21d3e00f: Already exists\n"
             "c06fbecc996e: Already exists\n"
             "4f4fb700ef54: Already exists\n"
             "Digest: sha256:d5f6918fad2b610c6b3794a92bd9d82a7d6ef128f515d3b481b13b11244aecc5   # ten sam skrót\n"
             "$ docker run --rm cebularz2005/nmap nmap --version\n"
             "Nmap version 7.95 ( https://nmap.org )",
             "Oznaczenie, wysłanie, ponowne pobranie i uruchomienie obrazu z DockerHub.")
    f += [P("Warstw bazowych (z obrazów <i>debian</i> i <i>wordpress</i>) nie wysłano ponownie — rejestr "
            "współdzieli je między repozytoriami (<i>Mounted&nbsp;from</i>), więc faktycznie przesłano tylko "
            "warstwę z narzędziem <i>nmap</i>. Przy pobraniu te same warstwy były już obecne lokalnie "
            "(<i>Already&nbsp;exists</i>), a identyczny skrót (<i>digest</i>) po obu operacjach potwierdza, że "
            "obraz nie uległ zmianie.")]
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
              ["2. Instalacja Dockera (2.1–2.9)",
               "wszystkie metody wykonane (repo, docker.io, paczka, binaria), błędy 2.8, praca bez sudo", "4"],
              ["3. Obrazy", "pobieranie, przeglądanie, usuwanie, wyszukiwanie", "5"],
              ["4. Kontenery", "pełny cykl życia, exec, współdzielone jądro", "6"],
              ["5. Sieci", "sieci domyślne i własne, connect/disconnect", "7"],
              ["6. Metasploitable2", "wydzielona sieć, inwentaryzacja usług (nmap -sV)", "8"],
              ["7. DVWA (7.3–7.5)", "porty, docker cp, modyfikacja php.ini, klucz reCAPTCHA (7.4)", "9"],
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
              ["Lustro pakietów Kali", "oficjalne lustro", "lustro zapasowe (np. ftp.halifax.rwth-aachen.de)",
               "chwilowa niedostępność luster oficjalnych (HTTP 503) — dot. też doinstalowania fping"],
              ["Pulpit XFCE w kontenerze", "domyślny start", "bezpośredni start komponentów",
               "konflikt z profilem seccomp; nie osłabiano izolacji"]],
             [1.5, 2.1, 2.6, 3.2], rozmiar=7.9)
    f += [P("Część odstępstw warto odczytać przez pryzmat bezpieczeństwa, ponieważ nie są one neutralne. "
            "Włączenie w nowszej wersji Greenbone dostępu do interfejsu przez HTTPS jest zmianą korzystną — "
            "wyniki skanów oraz poświadczenia administratora to dane wrażliwe, których przesyłanie kanałem "
            "szyfrowanym chroni przed podsłuchaniem. Podobnie świadome pozostawienie włączonego profilu seccomp "
            "mimo zgłaszanego przy starcie pulpitu błędu (sekcja&nbsp;10) było wyborem na rzecz izolacji kosztem "
            "wygody — wyłączenie tego zabezpieczenia poszerzyłoby zakres wywołań systemowych dostępnych z wnętrza "
            "kontenera. Odrębnego komentarza wymaga wersja systemu bazowego: ćwiczenie wykonano na "
            "Ubuntu&nbsp;20.04 LTS zamiast nowszego wydania przyjętego w książce. Z punktu widzenia "
            "bezpieczeństwa rozstrzygające jest to, czy system bazowy pozostaje w okresie wsparcia i nadal "
            "otrzymuje poprawki — dlatego przy takim wyborze sprawdza się harmonogram wsparcia danego wydania i "
            "planuje migrację, zanim wsparcie wygaśnie. Odstępstwa nie osłabiły więc założeń ćwiczenia; niektóre "
            "z nich oznaczają wręcz mocniejsze ustawienia domyślne niż w wersji książkowej.")]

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

    f += [P("Z przeprowadzonych ćwiczeń wyłania się spójny zestaw zasad obrony, powtarzających się w kolejnych "
            "rozdziałach: <b>aktualizować i wyłączać przestarzałe usługi</b> (to one odpowiadały za większość "
            "wykrytych podatności), <b>segmentować sieć</b> i udostępniać tylko niezbędne porty, stosować "
            "<b>zasadę najmniejszych uprawnień</b> (dostęp do Dockera jest równoważny dostępowi administratora), "
            "<b>ufać wyłącznie zweryfikowanym obrazom</b> z przypiętym znacznikiem oraz <b>nie ufać danym od "
            "użytkownika</b> — ani na wejściu, ani na wyjściu aplikacji. Reguły te są proste, lecz to właśnie "
            "ich konsekwentne stosowanie najskuteczniej ogranicza powierzchnię ataku.")]

    f += [P("Skan ma ważność chwilową nie dlatego, że zmienia się cel, lecz dlatego, że zmienia się wiedza o "
            "nim. Bazę testów podatności zsynchronizowano jednorazowo do 196&nbsp;390 pozycji, ale katalog "
            "znanych błędów rośnie nieprzerwanie: w raporcie widnieją identyfikatory z ostatnich lat "
            "(np.&nbsp;<i>CVE-2024-4577</i>) przypisane do wieloletniego, niezmienionego oprogramowania celu. "
            "Oznacza to, że ta sama maszyna, przeskanowana ponownie po pewnym czasie bez żadnej zmiany "
            "konfiguracji, ujawni nowe podatności — opisane dopiero po dacie pierwszego skanu. Stąd skanowanie "
            "prowadzi się cyklicznie i z aktualną bazą testów, a kolejne raporty porównuje się ze sobą: po to, "
            "by potwierdzić, że wcześniejsze poprawki faktycznie zadziałały, i by wychwycić słabości nowo "
            "ujawnione w niezmienionym oprogramowaniu.")]
    f += [P("Większość wykrytych słabości sprowadzała się do przestarzałego oprogramowania, a dwie z nich — "
            "backdoory w UnrealIRCd oraz w podatnej wersji vsftpd — wskazały osobne ryzyko: złośliwy kod "
            "wprowadzony do pakietu rozpowszechnianego z zewnętrznego źródła. W świecie kontenerów dokładnie to "
            "ryzyko powiela obraz pobrany z niezaufanego rejestru — i powiela je na skalę każdego uruchomienia. "
            "Dlatego obrazy pobiera się wyłącznie z zaufanych rejestrów, przypina do niezmiennego skrótu zamiast "
            "ruchomego znacznika (sekcja&nbsp;5) i utrzymuje możliwie minimalne, aby ograniczyć powierzchnię "
            "ataku. Skanowanie podatności warto przy tym przesunąć na sam obraz — sprawdzać go w rejestrze, "
            "zanim trafi do użycia — a nie dopiero działający host. Ponieważ nieaktualny obraz bazowy "
            "nieuchronnie niesie nieaktualne oprogramowanie, obrazy odbudowuje się i łata cyklicznie; jest to "
            "rejestrowy odpowiednik regularnego aktualizowania systemu.")]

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
    _gb_img = [("community/vulnerability-tests", "latest", "2.55GB"),
               ("community/openvas-scanner", "stable", "544MB"),
               ("community/gvmd", "stable", "744MB"),
               ("community/gsa", "stable-slim", "14.2MB"),
               ("community/scap-data", "latest", "1.81GB"),
               ("community/notus-data", "latest", "51MB"),
               ("community/data-objects", "latest", "37.2MB"),
               ("community/report-formats", "latest", "6.53MB"),
               ("community/cert-bund-data", "latest", "138MB"),
               ("community/dfn-cert-data", "latest", "65.4MB"),
               ("community/gsad", "stable", "122MB"),
               ("community/nginx", "latest", "163MB"),
               ("community/gvm-config", "latest", "86.7MB"),
               ("community/gpg-data", "latest", "4.42MB"),
               ("community/pg-gvm-migrator", "stable", "685MB"),
               ("community/pg-gvm", "stable", "510MB"),
               ("community/gvm-tools", "latest", "174MB"),
               ("community/ospd-openvas", "stable", "835MB"),
               ("community/redis-server", "latest", "139MB")]
    f += lst(22,
             "$ docker images | grep greenbone.net | sort -k1\n"
             + f"{'REPOSITORY':<32}{'TAG':<14}SIZE\n"
             + "".join(f"{r:<32}{t:<14}{s}\n" for r, t, s in _gb_img)
             + "$ docker images | grep -c greenbone.net\n"
             + "19",
             "Pełny wykaz 19 obrazów stosu Greenbone pobranych poleceniem docker compose pull (sekcja 14).",
             przed=H2("22.4", "Załącznik D — obrazy stosu Greenbone Community Edition"))
    f += [P(f'<b>Wszystkie materiały z ćwiczenia</b> są dostępne w publicznym repozytorium GitHub:<br/>'
            f'<a href="{REPO}">{REPO}</a>', u.S_RAMKA)]
    return f


if __name__ == "__main__":
    out = "CBSA_IZIwE_IP_2.3_Kropyva_Sroda_0800.pdf"
    u.zbuduj(out, META, LOGO, lambda: (_R.clear(), _T.clear(), _L.clear(), tresc())[-1])
    print("GOTOWE ->", out)
