# Changelog

## 1.0.0, 27 December 2026

### Added
- `gvmreport`, a Python package that reads the XML reports of the Greenbone scanner: summary, lists by severity, CVE and port, a plan of 12 repairs, comparison of two scans, comparison with nmap, JSON, charts, and a scan over GMP that exports all classes.
- The laboratory as compose files in `lab/`: three targets pinned by digest in a network without a way out, a probe with nmap, the scanner of Greenbone from a fixed commit, WordPress after a review. One script, one Makefile.
- `docs/FIXES.md`: settings for every repair and the list of the 55 sure findings.
- 86 tests, `results.json`, three charts, four films.
- README in English, CI for the package and for the laboratory files, a workflow that starts the targets when somebody asks for it.

### Changed
- The Polish README moved to `README.pl.md` and is new.
- The PDF of the report is the version of 14 December without the name of the lecturer. The generator leaves an empty field out.
- The new code has the MIT licence (`LICENSE-CODE`). The licence of the report did not change.

### Removed
- The preview of the report in the old README. The old banner stays in `docs/readme/`, other pages link to it.

## Work in class, December 2026

- 14 December: missing points of the book, that is other ways to install Docker, three typical errors and their repair, `fping`, the reCAPTCHA fields of DVWA, the course of the four confirmations. 38 pages.
- 6 December: more listings from the logs, drawings, a deeper reading of the scan report. 34 pages.
- 5 December: first version of the repository: Dockerfiles, WordPress in Compose, logs, two reports in XML, screenshots, the report with 24 pages and the program that makes it.
- 4 December: the laboratory itself, from the installation of Docker at 18:08 to the end of the scan at 23:22.
