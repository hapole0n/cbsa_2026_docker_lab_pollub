# Changelog

## 1.0.0

Written on 27 December 2026, corrected on 1 January 2027.

### Added
- `gvmreport`, a Python package that reads the XML reports of the Greenbone scanner: summary, lists by severity, CVE and port, a plan of 12 repairs, comparison of two scans, comparison with nmap, JSON, charts, and a scan over GMP that exports all classes. It warns when a file lacks a class that the scan had.
- The laboratory as compose files in `lab/`: three targets pinned by digest in an internal network that the computer with Docker has no address in (gateway mode `isolated`, Docker Engine 28), a probe with nmap, the scanner of Greenbone from a fixed commit, WordPress after a review. One script, one Makefile.
- `docs/FIXES.md`: settings for every repair, the list of the 55 sure findings, and what is known about the results that the file lacks.
- 102 tests, `results.json`, three charts, four films.
- README in English, CI for the package and for the laboratory files, a workflow that starts the targets when somebody asks for it.

### Changed
- The Polish README moved to `README.pl.md` and is new.
- The PDF of the report has 38 pages instead of 24. It was built on 1 January 2027 from the text of 14 December, with a shorter title page and with listing 16.1 in words.
- The new code has the MIT licence (`LICENSE-CODE`). The licence of the report did not change.

### Removed
- The preview of the report in the old README. The old banner stays in `docs/readme/`, other pages link to it.

## Coursework, December 2026

The PDF files of 6 and 14 December are not in the history, only the program that made them.

- 14 December: missing points of the book, that is other ways to install Docker, three typical errors and their repair, `fping`, the reCAPTCHA fields of DVWA, the course of the confirmations in sections 15 and 16. 38 pages.
- 6 December: more listings from the logs, drawings, a deeper reading of the scan report. 34 pages.
- 5 December: first version of the repository: Dockerfiles, WordPress in Compose, logs, two reports in XML, screenshots, the report with 24 pages and the program that makes it.
- 4 December: the laboratory itself, in a virtual machine on my own computer, from the installation of Docker at 18:08 to the end of the scan at 23:22.
