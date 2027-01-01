# What to repair, and how

Every finding in the exported file of the scan of 4 December 2026 belongs to one of twelve repairs. The order is the one of `gvmreport plan`: first the repairs that close a sure finding of the class High, then by the number of sure findings. Sure means a quality of detection (QoD) of 70 or more, the default limit of the scanner.

Metasploitable2 is a training machine and stays as it is. The settings below are for a real server with the same report. They are taken from the solutions in the report and from the manuals of the programs, and they were not tried on the target.

## Before the list: what the file does not hold
The 97 results of the class Critical are missing in both exported files, see the README. They would stand first. Three places are known without them, what the others are the files do not say.

- **Port 8787, Distributed Ruby**, 10.0 on a [screenshot](../zrzuty/faza13_report_results.png). None of the twelve repairs covers it: stop the service, or let it listen only on localhost.
- **Port 80, TWiki**, 10.0 on the same screenshot. Repair 2 removes it, and for this reason it comes before repair 1.
- **Port 1524, an open root shell.** The answer stands in the [nmap list](../logi/faza06_full.txt), the test of the scanner ran out of time. On a real server this means that somebody was there already: take it off the network, set it up again from a clean image, change all passwords and keys that were on it.

## 1. TLS of Postfix and PostgreSQL
Generate a key of 2048 bits or more and a certificate signed with SHA-256, then allow only current protocols.

```ini
# /etc/postfix/main.cf, Postfix 3.6 and newer
smtpd_tls_protocols = >=TLSv1.2
smtpd_tls_mandatory_protocols = >=TLSv1.2
smtpd_tls_exclude_ciphers = aNULL, EXPORT, DES, 3DES, RC4, MD5

# postgresql.conf, PostgreSQL 12 and newer
ssl_min_protocol_version = 'TLSv1.2'
ssl_ciphers = 'HIGH:!aNULL:!MD5:!3DES'
```

Both programs need a version with a maintained OpenSSL: no setting closes the CCS weakness of an old library.

## 2. Web applications nobody uses
Delete TWiki, awiki, QWikiwiki, phpMyAdmin, `phpinfo()` pages and the copies of jQuery that belong to them. For awiki and QWikiwiki no corrected version exists, so removing them is the only repair. What remains stands behind a login and is served over HTTPS.

## 3. FTP
SFTP from OpenSSH replaces both servers (vsftpd on 21, ProFTPD on 2121). If FTP has to stay: `anonymous_enable=NO`, `ssl_enable=YES`, `force_local_logins_ssl=YES` in vsftpd, and new passwords, because the scanner logged in with the default ones.

## 4. Apache
```apache
TraceEnable Off
<Directory /var/www/>
    Options -Indexes
    <LimitExcept GET POST HEAD>
        Require all denied
    </LimitExcept>
</Directory>
```

The alias for `/doc` goes away, WebDAV is switched off, the version is a current 2.4.

## 5. rlogin, rsh and telnet
Remove `rlogin`, `rsh`, `rexec` and `telnet` from inetd, uninstall their servers, delete all `.rhosts` files and `/etc/hosts.equiv`. SSH with keys does the same work encrypted. In December rsh gave a root shell without a password (section 15 of the report), so this repair is small and important.

## 6. IRC
From November 2009 to June 2010 some mirrors distributed UnrealIRCd 3.2.8.1 with a back door. Uninstall it, look for other traces on the machine, and check signatures of packages that do not come from the distribution.

## 7. PHP
A branch with security updates, no cgi mode. This one update closes 103 findings, 102 of them known only from the version banner.

## 8. OpenSSH
```sshdconfig
KexAlgorithms curve25519-sha256,diffie-hellman-group16-sha512
Ciphers chacha20-poly1305@openssh.com,aes256-gcm@openssh.com,aes128-gcm@openssh.com
MACs hmac-sha2-256-etm@openssh.com,hmac-sha2-512-etm@openssh.com
HostKeyAlgorithms ssh-ed25519,rsa-sha2-512
PasswordAuthentication no
PermitRootLogin no
```

## 9. Kernel
`net.ipv4.tcp_timestamps = 0` and a firewall rule against ICMP timestamp requests. Both findings are of the class Low. Switching timestamps off costs some protection against old sequence numbers on fast links, so accepting the finding is reasonable too.

## 10. Samba
A supported version, `server min protocol = SMB2`, no `username map script`, port 445 only for the machines that need it.

## 11. Postfix
`disable_vrfy_command = yes`, and `inet_interfaces = loopback-only` when the machine receives no mail.

## 12. PostgreSQL
A supported version, `listen_addresses = 'localhost'`, `scram-sha-256` in `pg_hba.conf`, a new password for `postgres`. In December the default one opened the database.

## All sure findings
<!-- findings:start -->
| CVSS | QoD | port | finding | repair |
| ---: | ---: | --- | --- | --- |
| 8.1 | 80 | 6697/tcp | UnrealIRCd Authentication Spoofing Vulnerability (Sep 2016) | Remove the IRC server |
| 7.5 | 99 | 80/tcp | EasyPHP Webserver <= 12.1 Multiple Vulnerabilities (HTTP) - Active Check | Remove web applications nobody uses |
| 7.5 | 99 | 80/tcp | Test HTTP dangerous methods | Update and harden Apache |
| 7.5 | 95 | 21/tcp | FTP Brute Force Logins With Default Credentials Reporting | Remove FTP or replace it with SFTP |
| 7.5 | 95 | 80/tcp | PHP < 5.3.13, 5.4.x < 5.4.3 Multiple Vulnerabilities - Active Check | Update PHP |
| 7.5 | 95 | 2121/tcp | FTP Brute Force Logins With Default Credentials Reporting | Remove FTP or replace it with SFTP |
| 7.5 | 80 | 513/tcp | The rlogin service is running | Switch off rlogin, rsh and telnet |
| 7.5 | 80 | 514/tcp | rsh Unencrypted Cleartext Login | Switch off rlogin, rsh and telnet |
| 7.5 | 70 | 6697/tcp | UnrealIRCd Backdoor Detection (Jun 2010) - Active Check | Remove the IRC server |
| 7.4 | 70 | 5432/tcp | SSL/TLS: OpenSSL CCS Man in the Middle Security Bypass Vulnerability | New TLS configuration and certificate |
| 6.8 | 99 | 25/tcp | Multiple Vendors STARTTLS Implementation Plaintext Arbitrary Command Injection Vulnerability | New TLS configuration and certificate |
| 6.8 | 80 | 80/tcp | TWiki Cross-Site Request Forgery Vulnerability (Sep 2010) | Remove web applications nobody uses |
| 6.4 | 80 | 21/tcp | Anonymous FTP Login Reporting | Remove FTP or replace it with SFTP |
| 6.1 | 80 | 80/tcp | TWiki < 6.1.0 XSS Vulnerability | Remove web applications nobody uses |
| 6.1 | 80 | 80/tcp | jQuery < 1.9.0 XSS Vulnerability | Remove web applications nobody uses |
| 6.0 | 99 | 445/tcp | Samba 3.0.0 <= 3.0.25rc3 MS-RPC Remote Shell Command Execution Vulnerability - Active Check | Update Samba |
| 6.0 | 80 | 80/tcp | TWiki CSRF Vulnerability | Remove web applications nobody uses |
| 5.9 | 98 | 25/tcp | SSL/TLS: Deprecated SSLv2 and SSLv3 Protocol Detection | New TLS configuration and certificate |
| 5.9 | 98 | 5432/tcp | SSL/TLS: Deprecated SSLv2 and SSLv3 Protocol Detection | New TLS configuration and certificate |
| 5.9 | 98 | 5432/tcp | SSL/TLS: Report Weak Cipher Suites | New TLS configuration and certificate |
| 5.8 | 99 | 80/tcp | HTTP Debugging Methods (TRACE/TRACK) Enabled | Update and harden Apache |
| 5.3 | 80 | 22/tcp | Weak Host Key Algorithm(s) (SSH) | Update and harden OpenSSH |
| 5.3 | 80 | 22/tcp | Weak Key Exchange (KEX) Algorithm(s) Supported (SSH) | Update and harden OpenSSH |
| 5.3 | 80 | 25/tcp | SSL/TLS: Server Certificate / Certificate in Chain with RSA keys less than 2048 bits | New TLS configuration and certificate |
| 5.3 | 80 | 80/tcp | phpinfo() Output Reporting (HTTP) | Remove web applications nobody uses |
| 5.3 | 80 | 5432/tcp | SSL/TLS: Server Certificate / Certificate in Chain with RSA keys less than 2048 bits | New TLS configuration and certificate |
| 5.0 | 99 | 25/tcp | Check if Mailserver answer to VRFY and EXPN requests | Harden Postfix |
| 5.0 | 99 | 25/tcp | SSL/TLS: Certificate Expired | New TLS configuration and certificate |
| 5.0 | 99 | 80/tcp | QWikiwiki directory traversal vulnerability | Remove web applications nobody uses |
| 5.0 | 99 | 80/tcp | awiki <= 20100125 Multiple LFI Vulnerabilities - Active Check | Remove web applications nobody uses |
| 5.0 | 99 | 5432/tcp | SSL/TLS: Certificate Expired | New TLS configuration and certificate |
| 5.0 | 80 | 80/tcp | /doc directory browsable | Update and harden Apache |
| 5.0 | 70 | 25/tcp | SSL/TLS: Renegotiation DoS Vulnerability (CVE-2011-1473, CVE-2011-5094) | New TLS configuration and certificate |
| 5.0 | 70 | 5432/tcp | SSL/TLS: Renegotiation DoS Vulnerability (CVE-2011-1473, CVE-2011-5094) | New TLS configuration and certificate |
| 4.8 | 80 | 80/tcp | Cleartext Transmission of Sensitive Information via HTTP | Remove web applications nobody uses |
| 4.8 | 70 | 21/tcp | FTP Unencrypted Cleartext Login | Remove FTP or replace it with SFTP |
| 4.8 | 70 | 23/tcp | Telnet Unencrypted Cleartext Login | Switch off rlogin, rsh and telnet |
| 4.8 | 70 | 2121/tcp | FTP Unencrypted Cleartext Login | Remove FTP or replace it with SFTP |
| 4.3 | 99 | 80/tcp | Apache HTTP Server 'httpOnly' Cookie Information Disclosure Vulnerability | Update and harden Apache |
| 4.3 | 99 | 80/tcp | phpMyAdmin 'error.php' Cross Site Scripting Vulnerability | Remove web applications nobody uses |
| 4.3 | 98 | 25/tcp | SSL/TLS: Deprecated TLSv1.0 and TLSv1.1 Protocol Detection | New TLS configuration and certificate |
| 4.3 | 98 | 5432/tcp | SSL/TLS: Deprecated TLSv1.0 and TLSv1.1 Protocol Detection | New TLS configuration and certificate |
| 4.3 | 80 | 22/tcp | Weak Encryption Algorithm(s) Supported (SSH) | Update and harden OpenSSH |
| 4.3 | 80 | 25/tcp | SSL/TLS: RSA Temporary Key Handling 'RSA_EXPORT' Downgrade Issue (FREAK) | New TLS configuration and certificate |
| 4.3 | 80 | 80/tcp | jQuery < 1.6.3 XSS Vulnerability | Remove web applications nobody uses |
| 4.0 | 80 | 25/tcp | SSL/TLS: Certificate Signed Using A Weak Signature Algorithm | New TLS configuration and certificate |
| 4.0 | 80 | 25/tcp | SSL/TLS: Diffie-Hellman Key Exchange Insufficient DH Group Strength Vulnerability | New TLS configuration and certificate |
| 4.0 | 80 | 5432/tcp | SSL/TLS: Certificate Signed Using A Weak Signature Algorithm | New TLS configuration and certificate |
| 4.0 | 80 | 5432/tcp | SSL/TLS: Diffie-Hellman Key Exchange Insufficient DH Group Strength Vulnerability | New TLS configuration and certificate |
| 3.7 | 80 | 25/tcp | SSL/TLS: 'DHE_EXPORT' MITM Security Bypass Vulnerability (LogJam) | New TLS configuration and certificate |
| 3.4 | 80 | 25/tcp | SSL/TLS: SSLv3 Protocol CBC Cipher Suites Information Disclosure Vulnerability (POODLE) | New TLS configuration and certificate |
| 3.4 | 80 | 5432/tcp | SSL/TLS: SSLv3 Protocol CBC Cipher Suites Information Disclosure Vulnerability (POODLE) | New TLS configuration and certificate |
| 2.6 | 80 | general/tcp | TCP Timestamps Information Disclosure | Network settings of the kernel |
| 2.6 | 80 | 22/tcp | Weak MAC Algorithm(s) Supported (SSH) | Update and harden OpenSSH |
| 2.1 | 80 | general/icmp | ICMP Timestamp Reply Information Disclosure | Network settings of the kernel |
<!-- findings:end -->
