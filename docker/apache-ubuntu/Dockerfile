FROM ubuntu:latest
LABEL Creator="Oleh Kropyva"
RUN apt-get update && apt-get install -y apache2 && apt-get clean
EXPOSE 80
CMD ["apachectl","-D","FOREGROUND"]
