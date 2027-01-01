**English** | [Polski](README.pl.md)

# Docker laboratory for cyber security

![The scan of 4 December 2026 as a film: the scanner sends probes over a Docker network, 19 ports of the target light up in the colour of their worst finding in the file, the list fills with the 504 results of the file](docs/assets/banner.gif)

[![CI](https://github.com/hapole0n/cbsa_2026_docker_lab_pollub/actions/workflows/ci.yml/badge.svg)](https://github.com/hapole0n/cbsa_2026_docker_lab_pollub/actions/workflows/ci.yml)
[![Code: MIT](https://img.shields.io/badge/code-MIT-000080)](LICENSE-CODE)
[![Report: all rights reserved](https://img.shields.io/badge/report-all%20rights%20reserved-808080)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-008080)](pyproject.toml)

In December 2026 I set up a security laboratory in Docker for a course at my university, in a virtual machine on my own computer: Metasploitable2, a machine that is vulnerable on purpose, Kali Linux, two vulnerable web applications and the Greenbone scanner. One scan of Metasploitable2 took an hour and counted **601 results**. The program `gvmreport` in this repository sorts such a report. In the exported file it finds a gap first: the filter of the export cut off the 97 results of the worst class. Of the other 504 it leaves **55 findings that are different and sure**, and it puts the 310 different weaknesses of the file under 12 repairs.

The banner replays the real hour: each result of the file appears at the time that the report gives, and the percentages come from the log. For the 97 lost results there is no time, only their number.

![Eight screenshots of December 2026, opened one after another: Kali over VNC, DVWA, WordPress, the Greenbone dashboard, the target, the running scan, 255 of 601 results, Juice Shop](docs/assets/tour.webp)

## From 601 results to 12 repairs

![601 coloured tiles, one for each result, fall into four boxes; the 55 that stay are sorted into rows by repair](docs/assets/sieve.gif)

| Step | Left | What falls out |
|---|---:|---|
| Counted by the scan | 601 | |
| In the exported file | 504 | 97 of the class Critical, because the filter of the export, `levels=hmlg`, has no letter for them |
| Weaknesses | 352 | 152 of the class Log, which say what runs on the machine |
| Different | 310 | 35 that came again for the second name of the host, 7 for a second copy of jQuery |
| Sure | 55 | 255 with a quality of detection below 70 %, the default limit of the scanner |

The 97 Critical results are missing in both exported files. On the web page of the scanner 14 of them passed the limit of 70 %, so they belong to the first ones to look at. The program cannot bring them back, but it warns about the gap, and the new `make scan` asks for all classes.

## How sure the scanner is

![Findings by quality of detection: 254 of 310 rest on a version banner](docs/assets/evidence.png)

A finding has two numbers. The severity (CVSS) says how bad the weakness would be, the quality of detection (QoD) says how the scanner knows about it. In the file all 17 findings above 8.1 have a QoD of 30 %: the scanner read the version of a service and looked it up in a list. Distributions often repair an old version and keep its number, so these findings have to be checked on the machine first.

In my report of December everything from 70 % is called "confirmed by an active check". On the scale of the scanner only 95 % and more means that, and this is 20 of the 55.

## The order of work

![Twelve repairs and how many findings each one closes](docs/assets/plan.png)

This is the order for what is in the file. What is known beyond it comes before: Distributed Ruby on port 8787 and TWiki on port 80, both 10.0 on a [screenshot](zrzuty/faza13_report_results.png), and the open root shell on port 1524 in the [nmap list](logi/faza06_full.txt). On a real server an open root shell means setting up the machine again.

Then come the repairs that close a sure finding of the class High, and after them the number of sure findings decides. A new TLS configuration for two services closes 21 sure findings. The update of PHP closes 103, but only one of them is sure. The settings for each repair and the list of the 55 are in [docs/FIXES.md](docs/FIXES.md).

These numbers are counted from one list. Metasploitable2 is a training machine and was not repaired, so there is no second scan and no chart of before and after. For a real server `gvmreport diff before.xml after.xml` shows what is new, gone and changed. It also says when two files cannot be compared, as with the two files of December, which come from the same scan:

![The commands summary, plan and diff in a terminal, with their real output](docs/assets/console.gif)

## The hour of the scan

![Results by class over 60 minutes and the progress from the log](docs/assets/hour.png)

The first weakness came after 9 minutes. In the seven minutes from minute 25 on the scanner wrote 330 of the 504 results, and after minute 33 only 27 more. Three tests ran out of time. One of them looks for a back door on port 1524, and in the nmap list of December this port answers with the prompt of a root shell. `gvmreport summary` prints such tests as NOT TESTED.

## The laboratory

```mermaid
flowchart TB
    YOU["your browser, only 127.0.0.1"] --> WEB
    subgraph GB["network of Greenbone"]
        WEB["web page, port 443"] --> GVMD["gvmd: tasks and reports"]
        GVMD --> DB[("database")]
    end
    GVMD -- socket --> OSPD["ospd-openvas: the scanner"]
    subgraph LAB["cbsa-lab: internal and isolated, no published port"]
        MS["metasploitable"]
        DVWA["dvwa"]
        JS["juice-shop"]
        PROBE["probe: nmap, healthcheck"]
    end
    OSPD -- probes --> MS
    PROBE --> MS
    PROBE --> DVWA
    PROBE --> JS
```

- The targets are pinned by digest. They are the same images as in December, a test compares the digests with the logs.
- The network `cbsa-lab` is internal, so it has no way to the internet or to the local network. That alone is not enough: the computer that runs Docker keeps an address in such a network, and a target could reach its services. The gateway mode `isolated` takes this address away. It needs Docker Engine 28, and `make up` stops with an older one.
- Only the scanner `ospd-openvas` stands in two networks, and two small relays while `make view` runs. The compose file of Greenbone is fetched from a fixed commit of their documentation, and its checksum is compared before use.
- The images bring no healthcheck of their own. The container `probe` asks all three targets over the network, so `docker compose up --wait` comes back when they answer.
- The scan command knows only the three targets of this laboratory. Any other address is refused before a command is sent.

## What went wrong and what I changed

| Where | What happened | Now |
|---|---|---|
| Export of the report | `levels=hmlg` left out the 97 Critical results | `make scan` asks for `chmlg`; `summary`, `plan` and `diff` warn about missing classes |
| Networks of December | `docker network create` without `--internal`: the vulnerable machines could reach the internet | `internal: true`, checked by a test |
| First version of the new network | `internal` alone: a target could still reach the computer that runs Docker | gateway mode `isolated`, `make up` asks for Docker Engine 28 |
| Published ports | `-p 80:80` opened DVWA on all addresses of the machine, WordPress did the same on 8080 | no target has a published port, `make view` opens two pages on 127.0.0.1 |
| nmap | without `-p-` it looks at 1000 ports: 3632, 6697 and 8787 were missing, and the scanner has results for all three | `make inventory` takes all 65535 |
| WordPress of December | `latest` images, passwords in the file, WordPress starts before the database is ready | [lab/wordpress.yaml](lab/wordpress.yaml): fixed branches, random passwords in `lab/.env`, healthchecks |
| Counting | the file lists 352 weaknesses, 42 of them for the second time | every weakness once: address, port and test number |
| New nmap reader | a service without a version took the next line, and ports 513, 1099 and 2121 disappeared. The comparison with the scanner showed it | a test expects all 21 ports |

## Run it

The report needs only Python:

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

More commands: `list`, `cves`, `hosts`, `json`, `charts`. Tables can be printed for Markdown with `--markdown`, `--min-qod 70` keeps the sure findings.

The laboratory needs Docker Engine 28 or newer with Compose, and make.

> [!WARNING]
> The three targets are vulnerable on purpose. Start them in a virtual machine, as in December, never on a server or on a computer that other people use. Publish none of their ports and join `cbsa-lab` to no other network. Containers share the kernel of the computer they run on. Scan only machines that belong to you.

```bash
make up          # three targets and the probe
make inventory   # nmap on all ports, out/nmap.xml
make scanner     # Greenbone: 19 images, 8.7 GB, the first loading took an hour and a half in December
make scan        # one hour in December, the report goes to out/
make report      # tables and charts of the newest report
make down
```

**What was not run.** There was no Docker server for this version, only the command line of Docker. The compose files were validated with `docker compose config`, the Dockerfiles with hadolint, the script with shellcheck. The script and the scan commands were tested against a stand-in for `docker` that gives the answers of a server. No container of `lab/` has been started yet: a healthcheck may need more time than it has, and the mode `isolated` is taken from the documentation of Docker. The workflow [Laboratory](.github/workflows/lab.yml) starts the targets on GitHub when somebody runs it. The commands of December were run, their output is in `logi/`.

## Structure

```text
src/gvmreport/   parse, model, plan, compare, ports, charts, scan, command line
tests/           102 tests, most of them on the two exported reports
lab/             compose files, script, image of the probe
docs/FIXES.md    twelve repairs with settings and the list of the 55 sure findings
logi/            output of the commands and two reports in XML, 4 to 14 December 2026
zrzuty/          21 screenshots
sprawozdanie/    the report: PDF, 38 pages, Polish, and the program that makes it
docker/ compose/ Dockerfiles and the WordPress file of December, unchanged
tools/           results.json, charts and films
```

The numbers of this page are in [results.json](results.json), `python tools/results.py` writes it again. The pictures need `pip install -e ".[pictures]"` and `make pictures`.

## Limits

- One scan of one machine. Metasploitable2 is from 2012 and has far more open services than a normal server.
- The rules that connect findings with repairs were written for this report. In another one more findings may land under "Look at it one by one".
- A weakness is counted once for each port. Two copies of the same old library in one web server are one finding.
- The settings in `docs/FIXES.md` come from the report and from the manuals. They were not tried on the target.
- The report shows how four weaknesses of Metasploitable2 and two of Juice Shop were confirmed on the own targets. The new part has no attack commands.

Ideas for later: a second scan after the repairs on a machine that can be repaired, the Greenbone images pinned by digest (`make lock` is ready for it), a scan of all three targets.

## About

Course Cyberbezpieczeństwo systemów automatyki (cyber security of automation systems), Lublin University of Technology, autumn 2026. The exercise follows the book *Laboratorium cyberbezpieczeństwa w Dockerze. Zrób to sam* by K. Godzisz. The [report](sprawozdanie/CBSA_IZIwE_IP_2.3_Kropyva_Sroda_0800.pdf) is in Polish.

Everything ran in a virtual machine (VirtualBox) on my own computer, the scan on the evening of 4 December 2026. The logs, the screenshots, the Dockerfiles and the text of the report were committed from 5 to 14 December 2026. The package, the files in `lab/`, the films and the charts are from 27 December 2026, with corrections of 1 January 2027. On that day the PDF was built again, with a shorter title page and with listing 16.1 in words.

The report, the logs and the screenshots stay under [LICENSE](LICENSE), all rights reserved. The new code is under the [MIT licence](LICENSE-CODE), the fonts in `tools/style/fonts` are under the [SIL Open Font License](tools/style/fonts/OFL.txt). Docker images and programs in the screenshots belong to their authors.

Contact: mail@kropyva.com
