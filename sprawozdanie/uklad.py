# -*- coding: utf-8 -*-
"""Układ sprawozdania (ReportLab) — wzór sprawozdań O. Kropyvy (NPZ/WAD):
Times New Roman, nagłówki/stopki, spis treści w formie tabeli, akapity justowane,
podpis „Rysunek/Tabela/Listing N." nad obiektem i „Źródło:" pod nim.

Rozszerzenia dla CBSA (Docker):
  • strona tytułowa wg wzoru „Laboratorium <przedmiot>" (logo WEiI, Rok/Grupa/Wykonał);
  • Listing — ciemny blok konsoli (polecenia + wynik), czcionka Courier New;
  • schematy czarno-białe (wirtualizacja vs konteneryzacja, warstwy obrazu,
    sieć laboratorium, stos Greenbone) rysowane wektorowo, bez plików graficznych;
  • para rysunków obok siebie (rysunek2) dla małych zrzutów.

Czcionki: Windows (C:\\Windows\\Fonts), macOS, awaryjnie Linux (Liberation — zgodne
metrycznie z Times New Roman / Courier New; używane tylko do podglądu składu)."""
import os
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable, Frame, Image, KeepTogether,
                                NextPageTemplate, PageBreak, PageTemplate, Paragraph, Table, TableStyle)
from reportlab.platypus.flowables import _listWrapOn

# ------------------------------------------------------------------ czcionki
_PLIKI = {
    "TNR": ["times.ttf", "Times New Roman.ttf", "LiberationSerif-Regular.ttf"],
    "TNR-B": ["timesbd.ttf", "Times New Roman Bold.ttf", "LiberationSerif-Bold.ttf"],
    "TNR-I": ["timesi.ttf", "Times New Roman Italic.ttf", "LiberationSerif-Italic.ttf"],
    "TNR-BI": ["timesbi.ttf", "Times New Roman Bold Italic.ttf", "LiberationSerif-BoldItalic.ttf"],
    "CN": ["cour.ttf", "Courier New.ttf", "LiberationMono-Regular.ttf"],
    "CN-B": ["courbd.ttf", "Courier New Bold.ttf", "LiberationMono-Bold.ttf"],
}
_KATALOGI = [Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
             Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "Windows" / "Fonts",
             Path("/System/Library/Fonts/Supplemental"), Path("/Library/Fonts"), Path.home() / "Library" / "Fonts",
             Path("/usr/share/fonts/truetype/msttcorefonts"), Path("/usr/share/fonts/truetype/liberation")]


def _znajdz(nazwy):
    for k in _KATALOGI:
        for n in nazwy:
            if (k / n).exists():
                return str(k / n)
    raise FileNotFoundError(f"Brak czcionki: {nazwy}")


CZCIONKI = {k: _znajdz(v) for k, v in _PLIKI.items()}
for _k, _p in CZCIONKI.items():
    pdfmetrics.registerFont(TTFont(_k, _p))
pdfmetrics.registerFontFamily("TNR", normal="TNR", bold="TNR-B", italic="TNR-I", boldItalic="TNR-BI")

# ------------------------------------------------------------------ geometria
W, H = A4
LEWY, PRAWY = 55.6, 539.7
SZER = PRAWY - LEWY
TAB_SZER = 453.5
GORA, DOL = 66.0, 780.0


def asc(r):
    return 0.766 * r


# ------------------------------------------------------------------ style akapitów
S_TEKST = ParagraphStyle("tekst", fontName="TNR", fontSize=11, leading=13.4, alignment=TA_JUSTIFY, spaceAfter=4,
                         allowWidows=0)
S_TEKST_L = ParagraphStyle("tekst_l", parent=S_TEKST, alignment=TA_LEFT)
S_PUNKT = ParagraphStyle("punkt", parent=S_TEKST, leftIndent=16, bulletIndent=4, spaceAfter=1.5, bulletFontName="TNR")
S_H1 = ParagraphStyle("h1", fontName="TNR-B", fontSize=14.2, leading=17, spaceBefore=10, spaceAfter=4, keepWithNext=1)
S_H2 = ParagraphStyle("h2", fontName="TNR-B", fontSize=12.5, leading=15, spaceBefore=7, spaceAfter=3.5, keepWithNext=1)
S_PODPIS = ParagraphStyle("podpis", fontName="TNR-B", fontSize=10.2, leading=12.2, spaceBefore=5, spaceAfter=2, keepWithNext=1)
S_ZRODLO = ParagraphStyle("zrodlo", fontName="TNR-I", fontSize=9.2, leading=11, spaceBefore=1.5, spaceAfter=6)
S_KOM = ParagraphStyle("kom", fontName="TNR", fontSize=8.6, leading=10.1)
S_KOM_N = ParagraphStyle("kom_n", fontName="TNR-B", fontSize=8.6, leading=10.1, alignment=TA_CENTER)
# notka końcowa w cienkiej ramce; wcięcia = margines ramki, żeby ramka nie wychodziła poza łam
S_RAMKA = ParagraphStyle("ramka", parent=S_TEKST, alignment=TA_CENTER, borderWidth=0.6, borderColor=colors.black, borderPadding=6,
                         leftIndent=6, rightIndent=6, spaceBefore=14, spaceAfter=0)


def P(t, s=S_TEKST):
    return Paragraph(t, s)


def punkty(elementy, s=S_PUNKT):
    return [Paragraph(e, s, bulletText="•") for e in elementy]


# ------------------------------------------------------------------ nagłówki + spis treści
class Naglowek(Paragraph):
    def __init__(self, numer, tytul, poziom):
        self.numer, self.tytul, self.poziom = numer, tytul, poziom
        super().__init__(f"{numer} {tytul}" if numer else tytul, S_H1 if poziom == 1 else S_H2)


# ------------------------------------------------------------------ ciemny listing konsoli
class Konsola(Flowable):
    """Ciemny blok terminala: polecenia ($) jaśniejsze, komentarze (#) wyszarzone, wynik jasny.
    Bez imitacji okna systemowego — sam blok z zawartością. Zawijanie długich wierszy."""
    X0, X1 = 66.0, 529.3
    TLO = colors.HexColor("#1b1e25")
    FG = colors.HexColor("#d9dde6")
    CMD = colors.HexColor("#9ad8a0")
    COM = colors.HexColor("#8a93a6")
    PAD, FS, LH = 11.0, 8.3, 10.2

    def __init__(self, kod="", maks_znak=86, linie=None):
        super().__init__()
        if linie is None:
            linie = []  # (tekst, styl, kontynuacja); zawinięte kontynuacje dziedziczą styl swojego wiersza
            for sur in kod.rstrip("\n").split("\n"):
                s = sur.lstrip()
                styl = ("cmd" if re.match(r"(\$ |# \$|\S+@\S+:\S*[#$] )", s)  # $ polecenie / root@host:/# polecenie
                        else "com" if s.startswith("#") else "out")
                ciag = False
                while len(sur) > maks_znak:
                    ciecie = sur.rfind(" ", 0, maks_znak)
                    if ciecie < 40:
                        ciecie = maks_znak
                    linie.append((sur[:ciecie], styl, ciag))
                    sur, ciag = "    " + sur[ciecie:].lstrip(), True
                linie.append((sur, styl, ciag))
        self.linie = linie
        self.wys = 2 * self.PAD + self.LH * len(self.linie)

    def podziel(self, aw, wolne):
        """Długi listing (≥ 10 wierszy) na dwie strony: min. 4 wiersze tutaj i 3 na następnej. Cięcie
        najchętniej przed poleceniem/komentarzem, potem przed nową instrukcją (wiersz bez wcięcia),
        nigdy w środku zawiniętego wiersza."""
        n = min(int((wolne - 2 * self.PAD) // self.LH), len(self.linie) - 3)
        if len(self.linie) < 10 or n < 4:
            return None
        dobre = [k for k in range(max(4, n - 5), n + 1) if not self.linie[k][2]]
        if not dobre:
            return None
        nowe = [k for k in dobre if not self.linie[k][0].startswith(" ")]
        k = ([k for k in nowe if self.linie[k][1] != "out"] or nowe or dobre)[-1]
        return Konsola(linie=self.linie[:k]), Konsola(linie=self.linie[k:])

    def wrap(self, aw, ah):
        return self.X1 - self.X0, self.wys

    def draw(self):
        c = self.canv
        c.setFillColor(self.TLO)
        c.roundRect(0, 0, self.X1 - self.X0, self.wys, 5, stroke=0, fill=1)
        y = self.wys - self.PAD - asc(self.FS)
        for txt, styl, _ in self.linie:
            kolor, font = {"cmd": (self.CMD, "CN-B"), "com": (self.COM, "CN")}.get(styl, (self.FG, "CN"))
            c.setFillColor(kolor); c.setFont(font, self.FS)
            c.drawString(self.PAD, y, txt)
            y -= self.LH


def listing(kod, nr, opis, maks_znak=86, zrodlo="opracowanie własne.", przed=()):
    """Jak rysunek i tabela: „Listing N." nad blokiem kodu, „Źródło:" pod nim.
    przed — np. nagłówek załącznika, który ma trafić na tę samą stronę co listing."""
    return [Blok("Listing", nr, opis, Konsola(kod, maks_znak), zrodlo, przed=przed)]


# ------------------------------------------------------------------ blok: podpis + obiekt + źródło
class Blok(KeepTogether):
    """Rysunek / tabela / listing: podpis nad obiektem, „Źródło:” pod nim — razem na jednej stronie.
    Gdy blok nie mieści się w reszcie strony, Dokument wstawia przed niego dalszy tekst tej samej sekcji
    (blok przechodzi na górę następnej strony, a tekst wypełnia lukę). Gdy dalszego tekstu nie ma
    (zaraz potem nagłówek), zrzut ekranu zmniejsza się najwyżej do 80%, a długa tabela lub listing
    dzieli się na dwie strony — kontynuacja ma podpis „(cd.)”, „Źródło:” stoi pod ostatnią częścią."""
    MIN_SKALA, SKALA_BEZ_PRZENOSZENIA = 0.8, 0.9

    def __init__(self, rodzaj, nr, opis, obiekt, zrodlo, przed=(), ciag=False):
        self.rodzaj, self.nr, self.opis, self.zrodlo = rodzaj, nr, opis, zrodlo
        self.plywa = not ciag  # kontynuacja „(cd.)” zostaje tuż za swoją pierwszą częścią
        self.gora = [*przed, Paragraph(f"{rodzaj} {nr} (cd.)" if ciag else f"{rodzaj} {nr}. {opis}", S_PODPIS)]
        self.obiekt, self.dol = obiekt, Paragraph(f"Źródło: {zrodlo}", S_ZRODLO)
        super().__init__([*self.gora, obiekt, self.dol])

    @staticmethod
    def _miesci(tresc, canv, aw, ah):
        return _listWrapOn(tresc, aw, canv)[1] <= ah - 1  # 1 pt zapasu na zaokrąglenia

    def zmiesci(self, canv, aw, ah):
        """Czy blok zmieści się w ah bez przenoszenia: w całości albo jako zrzut zmniejszony najwyżej do 90%."""
        if self._miesci(self._content, canv, aw, ah):
            return True
        sk = getattr(self.obiekt, "skaluj", None)
        return bool(sk) and self._miesci([*self.gora, sk(self.SKALA_BEZ_PRZENOSZENIA), self.dol], canv, aw, ah)

    def split(self, aw, ah):
        if not self._miesci(self._content, self.canv, aw, ah):
            reszta = self._na_reszte_strony(aw, ah)
            if reszta:
                return reszta
        return super().split(aw, ah)

    def _na_reszte_strony(self, aw, ah):
        sk = getattr(self.obiekt, "skaluj", None)
        skala = 1.0
        while sk and skala >= self.MIN_SKALA - 1e-9:  # zrzut: największa skala, przy której blok się mieści
            tresc = [*self.gora, sk(skala), self.dol]
            if self._miesci(tresc, self.canv, aw, ah):
                return tresc
            skala -= 0.02
        pd = getattr(self.obiekt, "podziel", None)
        if pd:
            wolne = ah - _listWrapOn(self.gora, aw, self.canv)[1] - self.gora[-1].getSpaceAfter() - 1
            czesci = pd(aw, wolne)
            if czesci and self._miesci([*self.gora, czesci[0]], self.canv, aw, ah):
                return [*self.gora, czesci[0], Blok(self.rodzaj, self.nr, self.opis, czesci[1], self.zrodlo, ciag=True)]
        return None


def _tekst(f):
    """Zwykły akapit lub punkt listy — może wypełnić lukę przed blokiem, który przechodzi na następną stronę."""
    return type(f) is Paragraph and f.style.name in ("tekst", "punkt") and not f.getKeepWithNext()


# ------------------------------------------------------------------ tabele
def tabela(nr, tytul, dane, kolumny, zrodlo="opracowanie własne.", wyrownanie=None, rozmiar=8.6):
    s = sum(kolumny)
    szer = [TAB_SZER * k / s for k in kolumny]
    sk = ParagraphStyle("k", parent=S_KOM, fontSize=rozmiar, leading=rozmiar * 1.17)
    skn = ParagraphStyle("kn", parent=S_KOM_N, fontSize=rozmiar, leading=rozmiar * 1.17)
    styl_kol = [ParagraphStyle("kx", parent=sk, alignment=2 if w == "R" else 1) if wyrownanie and w in "RC" else sk
                for w in (wyrownanie or [None] * len(kolumny))]
    styl_tab = TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.45, colors.black),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ECECEC")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 3.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.6),
    ])

    def zrob(wiersze):  # tabela z nagłówkiem i podanymi wierszami danych
        t = Table([[Paragraph(str(x), skn) for x in dane[0]]] +
                  [[Paragraph(str(x), styl_kol[j]) for j, x in enumerate(w)] for w in wiersze],
                  colWidths=szer, hAlign="LEFT", repeatRows=1)
        t.setStyle(styl_tab)
        t.podziel = lambda aw, wolne: podziel(wiersze, aw, wolne)
        return t

    def podziel(wiersze, aw, wolne):
        """Długa tabela (≥ 7 wierszy) na dwie strony, nagłówek powtórzony: min. 3 wiersze tu i 3 dalej."""
        if len(wiersze) < 7:
            return None
        t = zrob(wiersze)
        t.wrap(aw, wolne)
        rh, k = t._rowHeights, 0
        while k < len(wiersze) and sum(rh[:k + 2]) <= wolne:
            k += 1
        k = min(k, len(wiersze) - 3)
        return (zrob(wiersze[:k]), zrob(wiersze[k:])) if k >= 3 else None

    return [Blok("Tabela", nr, tytul, zrob(dane[1:]), zrodlo)]


# ------------------------------------------------------------------ rysunki
def _wymiar(sciezka):
    from PIL import Image as PI
    with PI.open(sciezka) as im:
        return im.size


def rysunek(nr, tytul, sciezka, szer=360, zrodlo="opracowanie własne (zrzut ekranu).", ramka=True):
    w, h = _wymiar(sciezka)

    def zrob(skala):  # skala < 1 tylko wtedy, gdy zrzut trzeba zmieścić w reszcie strony (Blok)
        img = Image(str(sciezka), width=szer * skala, height=szer * skala * h / w)
        img.hAlign = "CENTER"
        flow = img
        if ramka:
            flow = Table([[img]], hAlign="CENTER")
            flow.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#9aa3b0")),
                                      ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                      ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
        flow.skaluj = zrob
        return flow
    return [Blok("Rysunek", nr, tytul, zrob(1.0), zrodlo)]


def rysunek2(nr, tytul, lewa, prawa, szer=225, zrodlo="opracowanie własne (zrzuty ekranu)."):
    (wl, hl), (wp, hp) = _wymiar(lewa), _wymiar(prawa)

    def zrob(skala):
        sz = szer * skala
        il, ip = Image(str(lewa), width=sz, height=sz * hl / wl), Image(str(prawa), width=sz, height=sz * hp / wp)
        il.hAlign = ip.hAlign = "CENTER"
        t = Table([[il, ip]], colWidths=[sz + 8, sz + 8], hAlign="CENTER")
        t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#9aa3b0")),
                               ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                               ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
        t.skaluj = zrob
        return t
    return [Blok("Rysunek", nr, tytul, zrob(1.0), zrodlo)]


# ------------------------------------------------------------------ schematy czarno-białe (wektor)
class Schemat(Flowable):
    def __init__(self, wys):
        super().__init__(); self.wys = wys

    def wrap(self, aw, ah):
        return SZER, self.wys

    # pomocnicze: ramka z tekstem wyśrodkowanym, opcjonalnie szare tło
    def _box(self, x, y, w, h, linie, fs=8.4, szare=False, gruba=False, kropki=False):
        c = self.canv
        c.setLineWidth(1.3 if gruba else 0.8)
        c.setDash(2, 2) if kropki else c.setDash()
        if szare:
            c.setFillColor(colors.HexColor("#E9E9E9")); c.rect(x, y, w, h, stroke=0, fill=1)
        c.setFillColor(colors.white) if not szare else None
        c.setStrokeColor(colors.black)
        c.rect(x, y, w, h, stroke=1, fill=0)
        c.setDash()
        c.setFillColor(colors.black)
        if isinstance(linie, str):
            linie = [linie]
        th = fs * 1.18 * len(linie)
        cy = y + h / 2 + th / 2 - fs * 0.9
        for ln in linie:
            bold = ln.startswith("*")
            ln = ln.lstrip("*")
            c.setFont("TNR-B" if bold else "TNR", fs)
            c.drawCentredString(x + w / 2, cy, ln)
            cy -= fs * 1.18

    def _txt(self, x, y, s, fs=8.2, font="TNR-I", center=True):
        c = self.canv; c.setFillColor(colors.black); c.setFont(font, fs)
        (c.drawCentredString if center else c.drawString)(x, y, s)

    def _arrow(self, x1, y1, x2, y2, dwustronna=False):
        import math
        c = self.canv; c.setLineWidth(0.9); c.setStrokeColor(colors.black); c.setDash()
        c.line(x1, y1, x2, y2)
        a = math.atan2(y2 - y1, x2 - x1); L, spr = 6, 0.42

        def grot(px, py, ang):
            c.line(px, py, px - L * math.cos(ang - spr), py - L * math.sin(ang - spr))
            c.line(px, py, px - L * math.cos(ang + spr), py - L * math.sin(ang + spr))
        grot(x2, y2, a)
        if dwustronna:
            grot(x1, y1, a + math.pi)


class SchematVM(Schemat):
    """Wirtualizacja vs konteneryzacja — dwie kolumny."""
    def __init__(self):
        super().__init__(180)

    def draw(self):
        cw = (SZER - 30) / 2
        for kx, tyt, silnik, jedn in [
            (0, "Wirtualizacja (maszyny wirtualne)", "Hypervisor",
             ["System gościa", "Biblioteki", "Aplikacja"]),
            (cw + 30, "Konteneryzacja (Docker)", "Docker Engine",
             ["Biblioteki", "Aplikacja"])]:
            self._txt(kx + cw / 2, self.wys - 10, tyt, 9.2, "TNR-B")
            self._box(kx, 6, cw, 20, "*Warstwa sprzętowa (serwer / host)", 8.4, szare=True)
            self._box(kx, 28, cw, 20, "*System operacyjny gospodarza", 8.4, szare=True)
            self._box(kx, 50, cw, 20, f"*{silnik}", 8.6, szare=True)
            jh = 18 * len(jedn) + 14
            bw = (cw - 24) / 2
            for i in range(2):
                x = kx + 8 + i * (bw + 8)
                self._box(x, 78, bw, jh, ["*" + ("Maszyna" if silnik == "Hypervisor" else "Kontener"),
                                          *jedn], 7.6)
            self._txt(kx + cw / 2, 78 + jh + 6, "izolacja: " +
                      ("własne jądro systemu gościa" if silnik == "Hypervisor"
                       else "współdzielone jądro + namespaces/cgroups"), 7.8)


class SchematWarstwy(Schemat):
    """Warstwy obrazu + zapisywalna warstwa kontenera."""
    def __init__(self):
        super().__init__(128)

    def draw(self):
        cx = SZER / 2
        bw, x = 250, SZER / 2 - 125
        warstwy = [("Warstwa zapisywalna kontenera (R/W)", True),
                   ("Warstwa: CMD / konfiguracja", False),
                   ("Warstwa: instalacja narzędzi (apt)", False),
                   ("Warstwa bazowa: obraz systemu (FROM)", False)]
        y = 6
        h = 23
        for t, rw in reversed(warstwy):
            self._box(x, y, bw, h, t, 8.2, szare=not rw, kropki=rw, gruba=rw)
            y += h + 4
        # po lewej: klamra „obraz" (trzy warstwy tylko do odczytu) i „kontener" (warstwa R/W)
        c, gora_obrazu = self.canv, 6 + 3 * (h + 4) - 4
        c.setLineWidth(0.8); c.setStrokeColor(colors.black)
        c.lines([(x - 6, 6, x - 6, gora_obrazu), (x - 6, 6, x - 2, 6), (x - 6, gora_obrazu, x - 2, gora_obrazu)])
        c.setFont("TNR-B", 8.4); c.setFillColor(colors.black)
        c.drawRightString(x - 10, (6 + gora_obrazu) / 2 - 3, "obraz")
        c.drawRightString(x - 10, gora_obrazu + 4 + h / 2 - 3, "kontener")
        self._arrow(x + bw + 16, 6, x + bw + 16, gora_obrazu)
        self._txt(x + bw + 60, 6 + 1.5 * (h + 4), "warstwy", 8.0)
        self._txt(x + bw + 60, 6 + 1.5 * (h + 4) - 11, "tylko do odczytu", 8.0)
        self._txt(cx, self.wys - 8, "Obraz = niezmienne warstwy; kontener dokłada cienką warstwę zapisywalną",
                  8.6, "TNR-B")


class SchematSiec(Schemat):
    """Topologia sieci laboratorium (wydzielona sieć użytkownika)."""
    def __init__(self):
        super().__init__(210)

    def draw(self):
        # host u góry, sieć bridge, trzy kontenery w wydzielonym segmencie
        self._box(SZER / 2 - 120, self.wys - 30, 240, 22, "*Host (Ubuntu) — maszyna wirtualna z silnikiem Docker", 8.2, szare=True)
        self._box(SZER / 2 - 90, self.wys - 78, 180, 20, "*Sieć użytkownika Dockera (bridge)", 8.2)
        self._arrow(SZER / 2, self.wys - 30, SZER / 2, self.wys - 58)
        ramka_y, ramka_h = 6, self.wys - 92
        self.canv.setDash(2, 3); self.canv.setLineWidth(0.9)
        self.canv.rect(10, ramka_y, SZER - 20, ramka_h, stroke=1, fill=0); self.canv.setDash()
        # podpis segmentu pod kontenerami — strzałki z sieci bridge go nie przecinają
        self._txt(SZER / 2, ramka_y + 7, "wydzielony segment laboratorium (osobna sieć użytkownika)", 7.8)
        bw, bh = 140, 40
        xs = [20, SZER / 2 - bw / 2, SZER - 20 - bw]
        et = [["*Kali Linux", "stacja narzędziowa", "nmap / skaner"],
              ["*Metasploitable2 / DVWA", "cel treningowy", "celowo podatny"],
              ["*Greenbone (GVM)", "skaner podatności", "OpenVAS"]]
        for x, t in zip(xs, et):
            self._box(x, ramka_y + 20, bw, bh, t, 7.8)
            self._arrow(SZER / 2, self.wys - 78, x + bw / 2, ramka_y + 20 + bh)


class SchematGreenbone(Schemat):
    """Składniki stosu Greenbone Community Edition."""
    def __init__(self):
        super().__init__(150)

    def draw(self):
        self._box(SZER / 2 - 110, self.wys - 30, 220, 22, "*gsad + gsa — interfejs webowy (GSA, HTTPS)", 8.0)
        self._box(SZER / 2 - 90, self.wys - 74, 180, 22, "*gvmd — menedżer (zadania, raporty)", 8.0)
        self._arrow(SZER / 2, self.wys - 30, SZER / 2, self.wys - 52)
        row = self.wys - 128
        bw = 140
        xs = [14, SZER / 2 - bw / 2, SZER - 14 - bw]
        et = [["*ospd-openvas", "+ openvas-scanner", "silnik skanujący"],
              ["*pg-gvm (PostgreSQL)", "+ redis", "dane i pamięć robocza"],
              ["*kontenery feedów", "NVT / SCAP / CERT", "bazy podatności"]]
        for x, t in zip(xs, et):
            self._box(x, row, bw, 42, t, 7.6)
            self._arrow(SZER / 2, self.wys - 74, x + bw / 2, row + 42)
        self._txt(SZER / 2, 6, "GVM/OpenVAS: wykryte usługi i wersje porównywane z bazami podatności (feedy)", 8.2, "TNR-B")


class SchematCykl(Schemat):
    """Cykl życia kontenera: create / run / start / stop / rm / prune."""
    def __init__(self):
        super().__init__(100)

    def draw(self):
        bw, bh, y = 80, 26, 28
        xs = [i * 101 for i in range(5)]
        flagi = [dict(szare=True), {}, {}, {}, dict(kropki=True)]
        nazwy = ["Obraz", "Created", "Running", "Stopped", "usunięty"]
        for x, nz, fl in zip(xs, nazwy, flagi):
            self._box(x, y, bw, bh, "*" + nz, 8.6, **fl)
        for i, p in enumerate(["create", "start", "stop", "rm"]):
            x1, x2 = xs[i] + bw, xs[i + 1]
            self._arrow(x1, y + bh / 2, x2, y + bh / 2)
            self._txt((x1 + x2) / 2, y + bh + 3, p, 7.6)
        yR = y + bh + 24
        c = self.canv; c.setStrokeColor(colors.black); c.setLineWidth(0.6); c.setDash(1, 2)
        c.line(xs[0] + bw / 2, y + bh, xs[0] + bw / 2, yR)
        c.line(xs[2] + bw / 2, y + bh, xs[2] + bw / 2, yR); c.setDash()
        self._arrow(xs[0] + bw / 2, yR, xs[2] + bw / 2, yR)
        self._txt((xs[0] + xs[2]) / 2 + bw / 2, yR + 3, "run = create + start", 7.8, "TNR-I")
        self._txt(SZER / 2, 6, "docker container prune usuwa wszystkie zatrzymane kontenery", 7.8)


class SchematObrazKali(Schemat):
    """Warstwy obrazu kali-my-image odpowiadające instrukcjom Dockerfile."""
    def __init__(self):
        super().__init__(140)

    def draw(self):
        bw = 330; x = SZER / 2 - bw / 2
        warstwy = [
            ("FROM kalilinux/kali-rolling — obraz bazowy (124 MB)", True),
            ("RUN — lustro zapasowe Kali (sources.list)", False),
            ("RUN apt-get install — nmap, metasploit, apache2, hydra, sqlmap…", False),
            ("EXPOSE 80 — deklaracja portu serwera Apache", False),
            ("CMD apachectl -D FOREGROUND — start usługi z kontenerem", False),
        ]
        y, h = 6, 20
        for t, baza in warstwy:
            self._box(x, y, bw, h, t, 7.7, szare=baza, gruba=baza)
            y += h + 4
        gora = 6 + 5 * (h + 4) - 4
        self._arrow(x + bw + 14, 6, x + bw + 14, gora)
        self._txt(x + bw + 42, (6 + gora) / 2 - 2, "kolejne", 7.4)
        self._txt(x + bw + 42, (6 + gora) / 2 - 12, "warstwy", 7.4)


class SchematWolumin(Schemat):
    """Wolumin nazwany (współdzielony) vs montowanie katalogu hosta (bind mount)."""
    def __init__(self):
        super().__init__(158)

    def draw(self):
        cw = (SZER - 34) / 2
        c = self.canv; c.setStrokeColor(colors.black); c.setLineWidth(0.6); c.setDash(2, 3)
        c.line(cw + 17, 8, cw + 17, self.wys - 24); c.setDash()
        # LEWA: wolumin nazwany
        self._txt(cw / 2, self.wys - 10, "Wolumin nazwany (zarządza Docker)", 8.6, "TNR-B")
        cwb = (cw - 14) / 2
        self._box(0, self.wys - 60, cwb, 30, "*kontener A", 7.8)
        self._box(cw - cwb, self.wys - 60, cwb, 30, "*kontener B", 7.8)
        self._box(cw / 2 - 60, 30, 120, 30, ["*wolumin „shared”", "/var/lib/docker/volumes"], 7.2, szare=True)
        self._arrow(cwb / 2, self.wys - 60, cw / 2 - 24, 60)
        self._arrow(cw - cwb / 2, self.wys - 60, cw / 2 + 24, 60)
        self._txt(cw / 2, 16, "dane trwają niezależnie od kontenerów", 7.3)
        # PRAWA: bind mount
        rx = cw + 34
        self._txt(rx + cw / 2, self.wys - 10, "Montowanie katalogu hosta (bind mount)", 8.6, "TNR-B")
        bw2 = 150
        self._box(rx + cw / 2 - bw2 / 2, self.wys - 60, bw2, 30, ["*katalog hosta", "$HOME/storage"], 7.2, szare=True)
        self._box(rx + cw / 2 - bw2 / 2, 36, bw2, 30, ["*kontener", "/root"], 7.8)
        self._arrow(rx + cw / 2, self.wys - 60, rx + cw / 2, 66, dwustronna=True)
        self._txt(rx + cw / 2, 20, "ten sam katalog po obu stronach", 7.3)


class SchematLab(Schemat):
    """Mapa laboratorium — segmenty sieci Dockera i uruchomione w nich kontenery."""
    def __init__(self):
        super().__init__(206)

    def draw(self):
        self._txt(SZER / 2, self.wys - 12, "całość w maszynie wirtualnej Ubuntu 20.04 → silnik Docker", 7.8, "TNR-I")
        cw = (SZER - 16) / 2
        ch, yt, yb = 58, 110, 42
        self._box(0, yt, cw, ch,
                  ["*sieć użytkownika „nauka”", "kali  —  atakujący", "metasploitable2  —  cel"], 8.0)
        self._box(SZER - cw, yt, cw, ch,
                  ["*stos Greenbone (compose _default)", "ospd-openvas, gvmd, GSA,", "pg-gvm, redis, nginx, itd."],
                  8.0, szare=True)
        self._box(0, yb, cw, ch,
                  ["*sieć „laboratorium”", "metasploitable2  —  ospd-openvas", "(wspólna sieć na czas skanu)"], 8.0)
        self._box(SZER - cw, yb, cw, ch,
                  ["*sieć Compose (WordPress)", "wordpress_cms  (:8080)", "database_mysql  (3306, wewn.)"], 8.0)
        bw = (SZER - 16) / 3
        self._box(0, 6, bw, 26, "*DVWA  (:80)", 7.8)
        self._box((SZER - bw) / 2, 6, bw, 26, "*Juice Shop  (:3000)", 7.8)
        self._box(SZER - bw, 6, bw, 26, "*kali-my-image / Apache (:8080)", 7.4)


class SchematPrzeplywGVM(Schemat):
    """Przepływ danych skanu Greenbone: GSA -> gvmd -> ospd-openvas -> cel; feedy, magazyn, raport."""
    def __init__(self):
        super().__init__(190)

    def draw(self):
        bw, bh, yt = 112, 44, 128
        xs = [i * 124 for i in range(4)]  # 0, 124, 248, 372 (+112 = 484 = SZER)
        boxes = [
            (["*GSA", "interfejs webowy (HTTPS)"], False),
            (["*gvmd", "menedżer zadań", "i raportów"], False),
            (["*ospd-openvas", "+ openvas-scanner", "silnik skanujący"], False),
            (["*Cel: metasploitable", "172.20.0.2", "otwarte usługi TCP"], True),
        ]
        for x, (t, sz) in zip(xs, boxes):
            self._box(x, yt, bw, bh, t, 7.8, szare=sz)
        # potok dwukierunkowy: polecenia w prawo, wyniki w lewo do gvmd
        ety = ["zlecenie / raport", "zadanie skanu", "testy / odpowiedzi"]
        for i, lab in enumerate(ety):
            x1, x2 = xs[i] + bw, xs[i + 1]
            self._arrow(x1, yt + bh / 2, x2, yt + bh / 2, dwustronna=True)
            self._txt((x1 + x2) / 2, yt + bh + 4, lab, 6.9)
        # dolny rząd zasilający: raport (pod GSA), magazyn (pod gvmd), feedy (pod ospd)
        yb, hb = 40, 34
        self._box(xs[0], yb, bw, hb, ["*Raport GVM", "601 wyników, maks. CVSS 10,0"], 7.0)
        self._box(xs[1], yb, bw, hb, ["*pg-gvm + redis", "zapis stanu i wyników"], 7.0, szare=True)
        self._arrow(xs[1] + bw / 2, yb + hb, xs[1] + bw / 2, yt, dwustronna=True)
        self._box(xs[2], yb, bw, hb, ["*Feedy podatności", "NVT, SCAP/CVE, CERT"], 7.0)
        self._arrow(xs[2] + bw / 2, yb + hb, xs[2] + bw / 2, yt)
        self._arrow(xs[1] + 8, yt, xs[0] + bw - 8, yb + hb)  # gvmd -> raport
        self._txt(SZER / 2, 6,
                  "Operator zleca zadanie w GSA; silnik bada cel testami z feedów, a wyniki wracają przez gvmd do raportu.",
                  7.4, "TNR-I")


class SchematObronaWGlab(Schemat):
    """Powierzchnia ataku celu (nmap) odwzorowana na warstwy obrony; dwie bariery przekrojowe."""
    def __init__(self):
        super().__init__(224)

    def draw(self):
        # pasek górny i dolny — bariery przekrojowe (pełna szerokość)
        self._box(0, 198, SZER, 18,
                  "*Segmentacja sieci — wydzielone sieci Dockera; udostępniać tylko niezbędne porty", 7.2)
        self._box(0, 8, SZER, 18,
                  "*Najmniejsze uprawnienia — tryb rootless; dostęp do Dockera = dostęp administratora", 7.2)
        # nagłówki kolumn
        self._txt(115, 186, "Powierzchnia ataku (usługi celu, tab 8.1)", 7.4, "TNR-B")
        self._txt(369, 186, "Warstwa obrony", 7.4, "TNR-B")
        lewe = [
            (["*Usługi tekstem jawnym", "telnet (23), rlogin/rsh (513/514)"], 7.2),
            (["*Przestarzałe serwery i aplikacje",
              "Apache 2.2.8 (80), ProFTPD 1.3.1 (2121), Samba 3.x (139/445)"], 6.7),
            (["*Bazy danych z domyślnym hasłem", "MySQL (3306), PostgreSQL (5432)"], 7.2),
            (["*Usługi z niezaufanego źródła", "vsftpd 2.3.4 (21), UnrealIRCd (6667), ingreslock (1524)"], 6.9),
        ]
        prawe = [
            (["*Szyfrowanie i wyłączanie", "SSH zamiast telnetu i r-*; usunąć usługi r-*"], 7.0),
            (["*Aktualizacja", "aktualne wersje; usunąć zbędne moduły i aplikacje"], 7.0),
            (["*Silne uwierzytelnianie", "unikalne hasła; brak nasłuchu publicznego"], 7.0),
            (["*Zaufane źródła", "z zaufanych repozytoriów; weryfikować pakiety"], 7.0),
        ]
        ys = [152, 116, 80, 44]
        cw, h = 230, 30
        for y, (lt, lf), (rt, rf) in zip(ys, lewe, prawe):
            self._box(0, y, cw, h, lt, lf)
            self._box(SZER - cw, y, cw, h, rt, rf, szare=True)
            self._arrow(cw, y + h / 2, SZER - cw, y + h / 2)


def schemat(nr, tytul, obiekt, zrodlo="opracowanie własne."):
    return [Blok("Rysunek", nr, tytul, obiekt, zrodlo)]


# ------------------------------------------------------------------ dokument
class Dokument(BaseDocTemplate):
    def __init__(self, sciezka, meta, logo, **kw):
        super().__init__(str(sciezka), pagesize=A4, leftMargin=LEWY, rightMargin=W - PRAWY,
                         topMargin=GORA - 3.0, bottomMargin=H - DOL, title=meta["TYTUL_PDF"],
                         author=meta["AUTOR"], subject=meta["TYP_DOKUMENTU"],
                         initialFontName="TNR", initialFontSize=11, **kw)
        self.meta, self.logo, self.spis = meta, logo, []
        rama = Frame(LEWY, H - DOL, SZER, DOL - GORA + 3.0, 0, 0, 0, 0, id="t")
        self.addPageTemplates([PageTemplate("tytul", [rama], onPage=self.strona_tytulowa),
                               PageTemplate("zwykla", [rama], onPage=self.kolontytuly)])

    def afterFlowable(self, f):
        if isinstance(f, Naglowek):
            self.spis.append((f.numer, f.tytul, f.poziom, self.page))

    def handle_flowable(self, flowables):
        if getattr(flowables[0], "plywa", False):
            self._dociagnij_tekst(flowables)
        super().handle_flowable(flowables)

    def _dociagnij_tekst(self, flowables):
        """Blok nie mieści się w reszcie strony → przed niego wchodzi najbliższy akapit tej samej sekcji
        (z ewentualnymi punktami listy). Kolejność bloków i nagłówków się nie zmienia."""
        fr, f = getattr(self, "frame", None), flowables[0]
        if fr is None or fr._atTop:
            return
        s = f.getSpaceBefore()
        if fr._oASpace:
            s = max(s - fr._prevASpace, 0)
        ah = fr._y - fr._y1p - s
        if ah < 2 * S_TEKST.leading or f.zmiesci(self.canv, fr._aW, ah):
            return
        j = 1
        while j < len(flowables) and getattr(flowables[j], "plywa", False):
            j += 1
        if j < len(flowables) and _tekst(flowables[j]):
            g, ah_g = flowables[j], fr._y - fr._y1p  # akapit nie ma odstępu przed sobą
            if g.wrap(fr._aW, ah_g)[1] > ah_g and not g.split(fr._aW, ah_g):
                return  # żaden fragment akapitu się tu nie zmieści — przestawienie nic by nie dało
            k = j + 1
            while k < len(flowables) and _tekst(flowables[k]) and flowables[k].style.name == "punkt":
                k += 1
            flowables[0:0] = [flowables.pop(j) for _ in range(k - j)]

    def strona_tytulowa(self, c, doc):
        m = self.meta
        c.saveState()
        # logo WEiI u góry, wyśrodkowane
        if self.logo and os.path.exists(self.logo):
            lw = 290.0
            from PIL import Image as PI
            with PI.open(self.logo) as im:
                lh = lw * im.size[1] / im.size[0]
            c.drawImage(self.logo, W / 2 - lw / 2, H - 80 - lh, lw, lh, mask="auto")

        # etykieta typu dokumentu — wersaliki z lekkim odstępem między literami
        c.setFillColor(colors.HexColor("#444444")); c.setFont("TNR", 11.5)
        c.drawCentredString(W / 2, H - 238, "  ".join(m["TYP_DOKUMENTU"].upper()))

        # tytuł główny i cienka linijka pod nim
        c.setFillColor(colors.black); c.setFont("TNR-B", 17.5)
        c.drawCentredString(W / 2, H - 274, m["TYTUL_TYT"])
        c.setLineWidth(1.0); c.line(W / 2 - 155, H - 290, W / 2 + 155, H - 290)

        # podstawa ćwiczenia — odniesienie do książki (kursywa)
        c.setFillColor(colors.HexColor("#222222")); c.setFont("TNR-I", 10.5)
        c.drawCentredString(W / 2, H - 309,
                            "na podstawie: K. Godzisz, „Laboratorium cyberbezpieczeństwa w Dockerze. Zrób to sam”")
        c.setFillColor(colors.black)

        # bloki danych: etykieta (zwykła) nad wartością (większa)
        y = 404
        for etykieta, wartosc in [("Rok akademicki:", m["ROK_AKADEMICKI"]), ("Grupa:", m["GRUPA"]),
                                  ("Wykonał:", m["AUTOR"]), ("Prowadzący:", m["PROWADZACY"])]:
            if not wartosc:      # pole puste: wiersz pominięty
                continue
            c.setFont("TNR", 12.5); c.drawCentredString(W / 2, H - y - asc(12.5), etykieta)
            c.setFont("TNR", 13.5); c.drawCentredString(W / 2, H - y - 23 - asc(13.5), wartosc)
            y += 68

        # stopka tytułu: linijka + jednostka
        c.setLineWidth(0.8); c.line(W / 2 - 175, 84, W / 2 + 175, 84)
        c.setFillColor(colors.HexColor("#444444")); c.setFont("TNR", 10.5)
        c.drawCentredString(W / 2, 65, "Politechnika Lubelska · Wydział Elektrotechniki i Informatyki")
        c.restoreState()

    def kolontytuly(self, c, doc):
        m = self.meta
        c.saveState(); c.setFont("TNR", 10.5)
        yg = H - 25.4 - asc(10.5)
        c.drawString(35.4, yg, m["PRZEDMIOT"])
        c.drawCentredString(W / 2, yg, m["NAGL_GRUPA"])
        c.drawRightString(560.0, yg, m["NAZWISKA_NAGL"])
        c.setLineWidth(0.8)
        c.line(32.6, H - 41.1, 562.7, H - 41.1)
        c.line(32.6, H - 812.1, 562.7, H - 812.1)
        yd = H - 813.5 - asc(10.5)
        c.drawString(35.4, yd, m["PROWADZACY"])
        c.drawCentredString(W / 2, yd, str(doc.page))
        c.drawRightString(560.0, yd, f"Rok {m['ROK_AKADEMICKI']}")
        c.restoreState()


S_TOC_TIT = ParagraphStyle("toc_tit", fontName="TNR-B", fontSize=21, leading=25, alignment=TA_CENTER, spaceAfter=12)
S_TOC_H = ParagraphStyle("toc_h", fontName="TNR-B", fontSize=11.5, leading=14)
S_TOC1 = ParagraphStyle("toc1", fontName="TNR-B", fontSize=11.5, leading=14)
S_TOC2 = ParagraphStyle("toc2", fontName="TNR", fontSize=11.5, leading=14, leftIndent=10)
S_TOC_R = ParagraphStyle("toc_r", fontName="TNR", fontSize=11.5, leading=14, alignment=2)


def spis_tresci(poz):
    """Spis treści jako tabela dzielona na strony (Nr | Rozdział | Str.)."""
    wiersze = [[Paragraph("Nr", S_TOC_H), Paragraph("Rozdział", S_TOC_H), Paragraph("Str.", S_TOC_H)]]
    style = [("LINEBELOW", (0, 0), (-1, 0), 1.05, colors.black),
             ("LINEBELOW", (0, 1), (-1, -1), 0.25, colors.HexColor("#CFCFCF")),
             ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
             ("TOPPADDING", (0, 0), (-1, -1), 3.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.6),  # 30 pozycji na 1 stronie
             ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2)]
    for numer, tytul, poziom, strona in poz:
        sn = S_TOC1 if poziom == 1 else S_TOC2
        st = S_TOC1 if poziom == 1 else S_TOC2
        wiersze.append([Paragraph(numer, sn), Paragraph(tytul, st), Paragraph(str(strona), S_TOC_R)])
    t = Table(wiersze, colWidths=[48, SZER - 48 - 42, 42], repeatRows=1)
    t.setStyle(TableStyle(style))
    return [Paragraph("Spis treści", S_TOC_TIT), t]


class TrzymajNaglowek(CondPageBreak):
    """Nowa strona przed nagłówkiem, gdy pod nim nie zmieszczą się pierwsze wiersze akapitu.
    Odstęp przed nagłówkiem liczony jak w ramce: nakłada się na odstęp po poprzednim elemencie."""
    _SPACETRANSFER = True  # przezroczysty dla odstępów — nie zeruje odstępu po poprzednim elemencie

    def __init__(self, odstep, reszta):
        self.odstep, self.reszta = odstep, reszta
        super().__init__(odstep + reszta)

    def wrap(self, aw, ah):
        fr = self._doctemplateAttr("frame")
        if fr is not None:
            self.height = max(self.odstep - fr._prevASpace, 0) + self.reszta
        return super().wrap(aw, ah)


def _naglowki(tresc):
    """Nagłówek (lub para H1+H2) trzyma się z pierwszymi wierszami akapitu (CondPageBreak), a nie
    z całym akapitem — domyślne keepWithNext przerzucało nagłówek z długim akapitem na nową stronę.
    """
    wynik, seria = [], []
    for f in [*tresc, None]:
        if isinstance(f, Naglowek):
            seria.append(f)
            continue
        if seria:
            h, po = 0.0, seria[0].style.spaceAfter
            for n in seria[1:]:
                h += max(n.style.spaceBefore - po, 0)
                po = n.style.spaceAfter
            h += sum(n.wrap(SZER, H)[1] + n.style.spaceAfter for n in seria)
            # pod nagłówkiem min. 2 wiersze akapitu; akapit 3-wierszowy w całości (bez „wdowy”)
            wiersze = 2
            if type(f) is Paragraph:
                n = round(f.wrap(SZER, H)[1] / f.style.leading)
                wiersze = n if n <= 3 else 2
            seria[-1].keepWithNext = 0
            wynik += [TrzymajNaglowek(seria[0].style.spaceBefore, h + wiersze * S_TEKST.leading + 0.5), *seria]
            seria = []
        if f is not None:
            wynik.append(f)
    return wynik


def zbuduj(sciezka, meta, logo, tresc_fn):
    spis = None
    for _ in range(5):
        doc = Dokument(sciezka, meta, logo)
        ile = sum(isinstance(f, Naglowek) for f in tresc_fn())
        poz = spis if spis is not None else [("", "", 1, 0)] * ile
        doc.build([NextPageTemplate("zwykla"), PageBreak()] + spis_tresci(poz) + [PageBreak()] + _naglowki(tresc_fn()))
        if spis is not None and doc.spis == spis:
            break
        spis = doc.spis
    return doc.spis
