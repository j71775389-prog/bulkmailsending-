import os
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def send_via_smtp(smtp_host, smtp_port, username, password, to_addr, subject, html_body, plain_body=None, use_starttls=True):
    if plain_body is None:
        plain_body = "This message contains HTML content."

    msg = MIMEMultipart("alternative")
    msg['From'] = username
    msg['To'] = to_addr
    msg['Subject'] = subject
    part1 = MIMEText(plain_body, 'plain', 'utf-8')
    part2 = MIMEText(html_body, 'html', 'utf-8')
    msg.attach(part1)
    msg.attach(part2)

    context = ssl.create_default_context()
    with smtplib.SMTP(smtp_host, smtp_port, timeout=30) as smtp:
        if use_starttls:
            smtp.starttls(context=context)
        smtp.login(username, password)
        smtp.sendmail(username, [to_addr], msg.as_string())

