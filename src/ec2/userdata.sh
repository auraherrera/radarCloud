#!/bin/sh

#install httpd
yum install httpd -y

#enable and start httpd
systemctl enable httpd
systemctl start httpd

echo "<html><head><title> This is RadarCloud</title></head>" >  /var/www/html/index.html
echo "<body>" >>  /var/www/html/index.html
echo "<div><center><h2>Welcome to RadarCloud</h2>" >>  /var/www/html/index.html
echo "<hr/>" >>  /var/www/html/index.html
echo "More awesome stuff to come!" >> /var/www/html/index.html
echo "</center></div></body></html>" >>  /var/www/html/index.html

echo "Listen 8080" > /etc/httpd/conf.d/port8080.conf

systemctl restart httpd