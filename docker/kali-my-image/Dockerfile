FROM kalilinux/kali-rolling:latest
LABEL Creator="Oleh Kropyva"
# Obejście chwilowej niedostępności oficjalnych luster Kali (HTTP 503) —
# ustawienie działającego lustra zapasowego na czas budowy obrazu:
RUN rm -f /etc/apt/sources.list.d/* && \
    echo "deb http://ftp.halifax.rwth-aachen.de/kali kali-rolling main contrib non-free non-free-firmware" \
    > /etc/apt/sources.list
RUN apt-get update && apt-get install -y \
    net-tools netdiscover nmap dsniff bettercap metasploit-framework \
    apache2 ssh telnet ettercap-text-only sqlmap hydra netcat-traditional
EXPOSE 80
CMD ["apachectl","-D","FOREGROUND"]
