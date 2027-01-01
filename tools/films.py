"""Films of the README, drawn from the report, the logs and the screenshots of December 2026.

python tools/films.py [banner sieve tour console] [--mp4 FOLDER]
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/style")]

import film  # noqa: E402
import numpy as np  # noqa: E402
from okna import BLACK, GRAY, GRID, NAVY, SCOPE, SHADOW, WHITE, Box  # noqa: E402
from ostre import Ostry, kadr, zapisz  # noqa: E402
from PIL import Image  # noqa: E402
from replay import Replay, replay  # noqa: E402

from gvmreport.model import DEFAULT_QOD, LEVELS, Finding, count_levels, level_of, unique  # noqa: E402
from gvmreport.plan import assign, plan  # noqa: E402

ASSETS = ROOT / "docs/assets"
COLOR = {
    "Critical": (122, 15, 28),
    "High": (208, 32, 32),
    "Medium": (242, 165, 31),
    "Low": (63, 127, 208),
    "Log": (150, 158, 166),
}
OPEN = (92, 106, 118)
OFF = (30, 52, 60)
WIRE = (92, 150, 158)
PALE = (176, 214, 218)


def chip(s: Ostry, b: Box, color, light=False) -> None:
    """A coloured tile with an edge, like a key of a calculator."""
    s.rect(b, color)
    s._edge(b, tuple(min(255, c + 70) for c in color), tuple(c // 2 for c in color))
    if light:
        s.d.rectangle([b.x - 1, b.y - 1, b.r, b.b], outline=WHITE)


def node(s: Ostry, b: Box, icon: str, title: str, text: str = "", on=True) -> None:
    s.rect(b, (14, 44, 54) if on else (10, 30, 38))
    s.d.rectangle([b.x, b.y, b.r - 1, b.b - 1], outline=WIRE if on else (44, 74, 82))
    s.icon(icon, b.x + 5, b.y + (b.h - 32) // 2, 32)
    ink = WHITE if on else (120, 146, 152)
    s.text(b.x + 42, b.y + (b.h - 27) // 2 if text else b.y + (b.h - 12) // 2, title, "uib", ink)
    if text:
        s.text(b.x + 42, b.y + (b.h - 27) // 2 + 15, text, "small", PALE if on else (96, 122, 128))


def network(s: Ostry, c: Box, r: Replay, t: float, before: float, phase: int) -> None:
    """gvmd gives the order, ospd-openvas sends the probes, a port gets the colour of its worst finding."""
    s.rect(c, SCOPE)
    for x in range(c.x + 10, c.r, 14):
        for y in range(c.y + 10, c.b, 14):
            s.d.point((x, y), fill=GRID)
    node(s, a := Box(c.x + 6, c.y + 8, 112, 40), "disk", "gvmd", "tasks, reports")
    node(s, b := Box(c.x + 6, c.y + 78, 112, 40), "radar", "openvas", "sends probes")
    node(s, k := Box(c.x + 6, c.y + 148, 112, 40), "term", "Kali", "joins later", on=False)
    # the socket between gvmd and the scanner, then the wire of the network
    for y in range(a.b + 1, b.y, 4):
        s.d.line([(a.x + 20, y), (a.x + 20, y + 1)], fill=WIRE)
    s.text(a.x + 27, a.b + 9, "socket", "small", (120, 160, 168))
    wire, gate = b.y + b.h // 2, c.x + 152
    s.d.line([(b.r, wire), (gate, wire)], fill=WIRE)
    s.d.line([(k.r, k.y + 20), (gate - 17, k.y + 20), (gate - 17, wire)], fill=(44, 74, 82))
    known = r.until(t)
    fresh = known[len(r.until(before)) :]
    busy = bool(fresh)
    if busy:
        # results go up through the socket, probes go to the target
        s.rect(Box(a.x + 18, b.y - 5 - phase * 5 % (b.y - a.b - 6), 5, 5), (255, 214, 120))
        for i in range(3):
            x = b.r + (phase * 5 + i * 13) % (gate - b.r - 3)
            s.rect(Box(x, wire - 2, 5, 5), (120, 255, 190))
    host = Box(gate, c.y + 8, c.r - gate - 6, c.h - 16)
    s.rect(host, (16, 40, 50))
    s.d.rectangle([host.x, host.y, host.r - 1, host.b - 1], outline=WIRE)
    s.text(host.x + 7, host.y + 5, "metasploitable", "uib", WHITE)
    s.text(host.x + 7, host.y + 20, "172.20.0.2", "small", PALE)
    worst: dict[int, float] = {}
    for f in known:
        if f.port_number:
            worst[f.port_number] = max(worst.get(f.port_number, 0.0), f.severity)
    now = {f.port_number for f in fresh}
    columns, w, h = 4, (host.w - 14) // 4, 28
    for i, port in enumerate(r.ports):
        tile = Box(host.x + 7 + i % columns * w, host.y + 37 + i // columns * h, w - 3, h - 4)
        level = level_of(worst[port]) if port in worst else ""
        color = {"": OFF, "Log": OPEN}.get(level) or COLOR[level]
        chip(s, tile, color, light=port in now)
        ink = (84, 116, 124) if port not in worst else BLACK if level == "Medium" else WHITE
        s.text(tile.x + (tile.w - s.width(str(port), "small")) // 2, tile.y + 6, str(port), "small", ink)


def cut(s: Ostry, text: str, width: int, f="small") -> str:
    """As much of a text as fits into a width."""
    if s.width(text, f) <= width:
        return text
    while text and s.width(text + "...", f) > width:
        text = text[:-1]
    return text.rstrip() + "..."


def counters(s: Ostry, c: Box, known: list[Finding], missing: str, rows: int) -> None:
    """Bars by class and the last results."""
    counts = count_levels(known)
    y = c.y + 4
    for level in LEVELS:
        s.text(c.x + 6, y, level, "uib")
        bar = Box(c.x + 60, y, c.w - 100, 15)
        s.sunken(bar, WHITE)
        if level == "Critical":
            s.text(bar.x + 6, y + 2, "cut off by the filter", "small", COLOR[level])
        elif counts[level]:
            chip(s, Box(bar.x + 2, y + 2, max(2, (bar.w - 4) * counts[level] // 220), 11), COLOR[level])
        s.text(c.r - 6, y + 1, missing if level == "Critical" else str(counts[level]), "uib", anchor="ra")
        y += 18
    box = Box(c.x + 4, y + 3, c.w - 8, c.b - y - 6)
    s.sunken(box, WHITE)
    latest = [f for f in known if f.severity > 0][-rows:]
    for i, f in enumerate(latest):
        yy = box.y + 5 + i * 17
        chip(s, Box(box.x + 5, yy + 1, 9, 9), COLOR[f.level])
        s.text(box.x + 19, yy, f"{f.severity:.1f}", "small")
        s.text(box.x + 41, yy, cut(s, f.name, box.w - 48), "small")


def banner() -> tuple[list, list[int]]:
    r, n = replay(), 110
    times, frames = r.times(n), []
    missing = str(r.scan.missing_levels()["Critical"])
    base = Ostry(840, 280)
    c = base.window(
        8, 8, 212, 238, "docker-lab", "container", menu=["File", "View", "Help"], status="Docker, Greenbone, Python"
    )
    base.text(c.x + 8, c.y + 4, "Docker lab", "h1", NAVY)
    text = [
        "One vulnerable machine,",
        "one hour, 601 results.",
        "The export lost the 97",
        "worst. Of the others 55",
        "are different and sure.",
    ]
    base.lines(c.x + 9, c.y + 50, text, "lead", step=20)
    for i, t in enumerate(times):
        before = times[i - 1] if i else 0.0
        clock, known = r.clock(t), r.until(t)
        s = base.copy()
        c = s.window(
            226,
            8,
            318,
            238,
            "network laboratorium",
            "globe",
            status=["4 December 2026", "colour of a port: worst finding in the file"],
        )
        network(s, c, r, t, before, i)
        done = i == n - 1
        told = ["scan done" if done else f"scan {r.percent(t)} %", f"{len(known)} results in the file"]
        c = s.window(550, 8, 282, 238, "findings", "warning", active=True, status=told)
        counters(s, c, known, missing if done else "?", 5)
        s.taskbar(
            [("container", "docker-lab"), ("globe", "network"), ("warning", "findings")], f"{clock:%H:%M}", active=2
        )
        frames.append(s)
    return frames, [100] * (n - 1) + [2600]


STATUS = "every tile is one result of the scan"


def ease(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


BINS = (
    ("97 Critical", "not in the exported file"),
    ("152 Log", "information, no weakness"),
    ("42 repeated", "second host name or copy"),
    ("255 uncertain", "version banner, weak probe"),
)
CAPTIONS = (
    ("601", "results counted by the scan", "4 December 2026, one hour, one container: Metasploitable2"),
    ("504", "are in the exported file", "levels=hmlg has no letter for the class Critical"),
    ("352", "are weaknesses", "the class Log only says what runs on the machine"),
    ("310", "are different", "35 came twice for two names of the host, 7 for two copies of jQuery"),
    ("55", "are sure", "quality of detection 70 % or more, the default limit of the scanner"),
    ("12", "repairs for what is in the file", "tiles: the sure findings, on the right: how many of all"),
)


def sieve() -> tuple[list, list[int]]:
    """Every result is a tile. What does not need work falls into a box, the rest is sorted by repair."""
    r = replay()
    found = [f for _, f in r.results]
    weak = [f for f in found if f.severity > 0]
    once = {f.id for f in unique(weak)}
    sure = [f for f in weak if f.id in once and f.qod >= DEFAULT_QOD]
    items = plan([f for f in weak if f.id in once])
    row = {i.repair.id: k for k, i in enumerate(items)}
    # (class, box that takes the tile or -1, row of the repair), in a row the worst findings stand first
    tiles = [("Critical", 0, -1)] * r.scan.missing_levels()["Critical"]
    for f in found:
        box = 1 if f.severity <= 0 else 2 if f.id not in once else 3 if f.qod < DEFAULT_QOD else -1
        tiles.append((f.level, box, row[assign(f).id] if box == -1 else -1))
    order = sorted(range(len(tiles)), key=lambda k: (LEVELS.index(tiles[k][0]), k))
    seat = {k: sum(tiles[o][2] == tiles[k][2] for o in order[: order.index(k)]) for k in order if tiles[k][2] >= 0}
    sizes = [sum(box == b for _, box, _ in tiles) for b in range(4)]
    assert [int(name.split()[0]) for name, _ in BINS] == sizes
    assert (len(tiles), len(sure), len(items)) == (601, 55, 12)

    top, left, pitch = 84, 22, 15
    places: list[list[tuple[int, int, int]]] = []
    for stage in range(6):
        spot, counter = [], 0
        filled = [0] * 4
        for me, (_, box, repair) in enumerate(tiles):
            if 0 <= box < stage:
                k = filled[box]
                filled[box] += 1
                spot.append((left + box * 201 + 5 + k % 23 * 8, 325 + k // 23 * 8, 7))
            elif stage == 5:
                spot.append((292 + seat[me] * pitch, top - 2 + repair * 17, 13))
            else:
                spot.append((left + 3 + counter % 53 * pitch, top + counter // 53 * pitch, 13))
                counter += 1
        places.append(spot)

    def frame(stage: int, x: float, shown: int = 601) -> Ostry:
        s = Ostry(840, 488)
        c = s.window(
            8, 8, 824, 444, "601 results", "tiles", menu=["File", "Sort", "Help"], status=["gvmreport", STATUS]
        )
        number, text, small = CAPTIONS[stage]
        s.text(c.x + 14, c.y - 2, number if shown >= 601 else str(shown), "h1", NAVY)
        s.text(c.x + 104, c.y + 1, text, "leadb")
        s.text(c.x + 104, c.y + 20, small, "ui")
        for b, (name, why) in enumerate(BINS):
            box = Box(left + b * 201, 288, 194, 135)
            s.sunken(box, (232, 232, 232) if b < stage else GRAY)
            ink = BLACK if b < stage else SHADOW
            s.text(box.x + 7, box.y + 5, name, "uib", ink)
            s.text(box.x + 7, box.y + 20, why, "small", ink)
        if stage == 5 and x >= 1:
            for k, i in enumerate(items):
                y = top - 2 + k * 17
                s.text(left + 18, y, str(k + 1), "ui", anchor="ra")
                s.text(left + 26, y, i.repair.title, "ui")
                s.text(818, y, f"{i.sure} of {len(i.findings)}", "uib", anchor="ra")
        moving = []
        for k, (level, _, _) in enumerate(tiles[:shown]):
            new = places[stage][k]
            old = places[stage - 1][k] if stage else new
            if old != new and x < 1:
                moving.append((k, level, old, new))
            else:
                chip(s, Box(new[0], new[1], new[2], new[2]), COLOR[level])
        for k, level, old, new in moving:
            e = ease(x * 1.5 - (k * 37 % 101) / 202)
            a, b, size = (round(o + (n - o) * e) for o, n in zip(old, new, strict=True))
            chip(s, Box(a, b, size, size), COLOR[level])
        s.taskbar([("container", "docker-lab"), ("tiles", "601 results")], "23:22", active=1)
        return s

    frames, ms = [], []
    for k in range(14):
        frames.append(frame(0, 1, round(601 * (k + 1) / 14)))
        ms.append(80)
    ms[-1] = 1500
    for stage in range(1, 6):
        for k in range(1, 17):
            frames.append(frame(stage, k / 16))
            ms.append(70)
        ms[-1] = 4200 if stage == 5 else 1700
    return frames, ms


#: file, title, icon, then centre and zoom of the crop: the pages of Greenbone without the menu on their left side
SCREENS = (
    ("faza08_vnc.jpg", "Kali over VNC", "term", 0.0, 0.5, 1.0),
    ("faza07_main.png", "DVWA", "globe", 0.5, 0.0, 1.0),
    ("faza11_wordpress.png", "WordPress and MySQL", "window", 0.5, 0.33, 1.25),
    ("faza12_dashboard.png", "196,390 tests", "scope", 0.59, 0.53, 1.19),
    ("faza12_target_form.png", "The target", "computer", 0.5, 0.36, 1.5),
    ("faza12_task_running.png", "The scan runs", "radar", 0.59, 0.54, 1.085),
    ("faza13_report_results.png", "255 of 601", "warning", 0.59, 0.46, 1.22),
    ("faza14_scoreboard.png", "Juice Shop", "tiles", 0.5, 0.5, 1.0),
)


def tour() -> tuple[list, list[int]]:
    """The screenshots of December, opened one after another."""
    w, h = 612, 392
    pictures = [kadr(Image.open(ROOT / "zrzuty" / name), w, h, cx, cy, zoom) for name, _, _, cx, cy, zoom in SCREENS]
    frames, ms = [], []

    def frame(shown: int, pointer: tuple[int, int], chosen: int) -> np.ndarray:
        s = Ostry(840, 480)
        c = s.window(8, 8, 200, 436, "zrzuty", "folder", active=False, status=f"{len(SCREENS)} of 21 screenshots")
        s.sunken(c.pad(2), WHITE)
        for k, (_, title, icon, *_) in enumerate(SCREENS):
            y = c.y + 10 + k * 46
            s.icon(icon, c.x + 10, y, 32)
            if k == chosen:
                s.rect(Box(c.x + 48, y + 8, s.width(title, "ui") + 7, 17), NAVY)
            s.text(c.x + 51, y + 10, title, "ui", WHITE if k == chosen else BLACK)
        name, title, icon, *_ = SCREENS[shown]
        c = s.window(214, 8, 618, 436, f"{title}: {name}", icon, status="screenshot of December 2026")
        s.foto(Box(c.x - 1, c.y, w, h), pictures[shown])
        s.taskbar([("folder", "zrzuty"), (icon, title.split(" and ")[0])], f"{shown + 1} / {len(SCREENS)}", active=1)
        s.cursor(*pointer)
        return s.gotowa()

    at = [(100, 60 + k * 46) for k in range(len(SCREENS))]
    for k in range(len(SCREENS)):
        frames.append(frame(k, at[k], k))
        ms.append(2100)
        nxt = (k + 1) % len(SCREENS)
        for step in range(1, 5):
            e = ease(step / 5)
            x, y = (round(a + (b - a) * e) for a, b in zip(at[k], at[nxt], strict=True))
            frames.append(frame(k, (x + round(14 * e * (1 - e)), y), nxt if step == 4 else k))
            ms.append(70)
    return frames, ms


COMMANDS = (
    ("gvmreport summary logi/faza13_report_full.xml", 1500, 3200),
    ("gvmreport plan logi/faza13_report_full.xml", 900, 3600),
    ("gvmreport diff logi/faza13_report_full.xml logi/faza13_report.xml --top 3", 900, 3800),
)


def console() -> tuple[list, list[int]]:
    """The program at work: typed commands and what it really prints."""
    frames, ms = [], []
    rows = 29

    def frame(lines: list[str], typing: bool) -> Ostry:
        s = Ostry(840, 508)
        c = s.window(8, 8, 824, 492, "Terminal", "term")
        s.rect(c, BLACK)
        for k, line in enumerate(lines[-rows:]):
            warn = line.startswith(("WARNING", "NOT TESTED"))
            ink = (255, 208, 96) if warn else (120, 255, 170) if line.startswith("$") else (222, 226, 230)
            s.text(c.x + 8, c.y + 5 + k * 16, line, "mono", ink)
        if typing:
            last = lines[-rows:]
            s.rect(Box(c.x + 9 + s.width(last[-1], "mono"), c.y + 5 + (len(last) - 1) * 16, 7, 13), (120, 255, 170))
        return s

    for command, think, stay in COMMANDS:
        for n in range(0, len(command) + 1, 4):
            frames.append(frame([f"$ {command[:n]}"], True))
            ms.append(60)
        frames.append(frame([f"$ {command}"], True))
        ms.append(think // 3)
        run = subprocess.run(
            [sys.executable, "-m", *command.split()], cwd=ROOT, capture_output=True, text=True, check=False
        )
        lines = [f"$ {command}", *(line[:112] for line in run.stdout.rstrip().splitlines())]
        for n in range(4, len(lines) + 4, 4):
            frames.append(frame(lines[:n], False))
            ms.append(70)
        ms[-1] = stay
    return frames, ms


#: Tiles and text have few colours and become exact GIFs, the film with screenshots needs all of them: WebP.
FILMS = {"banner": banner, "sieve": sieve, "tour": tour, "console": console}


def mp4(frames: list[np.ndarray], ms: list[int], path: Path) -> None:
    """The same film as H.264 without sound, ten pictures in a second, a frame that stays longer is repeated."""
    h, w = frames[0].shape[:2]
    path.parent.mkdir(parents=True, exist_ok=True)
    size = ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "10", "-i", "-"]
    code = ["-an", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-threads", "1"]
    p = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", *size, *code, "-map_metadata", "-1", "-movflags", "+faststart", str(path)],
        stdin=subprocess.PIPE,
    )
    assert p.stdin is not None
    for frame, stay in zip(frames, ms, strict=True):
        for _ in range(max(1, round(stay / 100))):
            p.stdin.write(frame.tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit(f"ffmpeg failed: {path.name}")


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("names", nargs="*", choices=[*FILMS, []], default=[])
    a.add_argument("--mp4", type=Path, help="folder for the same films as mp4")
    a.add_argument("--stills", type=Path, help="only six frames as PNG, to look at them")
    a = a.parse_args()
    for name in a.names or FILMS:
        frames, ms = FILMS[name]()
        gif = isinstance(frames[0], Ostry)
        if a.stills:
            a.stills.mkdir(parents=True, exist_ok=True)
            for k in np.linspace(0, len(frames) - 1, 6).astype(int):
                Image.fromarray(frames[k].gotowa() if gif else frames[k]).save(a.stills / f"{name}_{k:03d}.png")
            continue
        path = ASSETS / f"{name}.{'gif' if gif else 'webp'}"
        size = film.save_gif(frames, path, ms)[2] if gif else zapisz(frames, path, ms, quality=82)
        print(f"{path.name}: {len(frames)} frames, {sum(ms) / 1000:.1f} s, {size / 1e6:.2f} MB")
        if a.mp4:
            frames = [f.gotowa() for f in frames] if gif else frames
            mp4(frames, ms, a.mp4 / f"docker_lab_{name}.mp4")


if __name__ == "__main__":
    main()
