"""send_emails.py

Simple bulk-mail sender that reads recipients.csv (single-column header `email`) and
sends the same message to each address using SMTP credentials stored in a .env file.

Usage examples:
  - CLI: python send_emails.py --subject "Hello" --body "Plain text body"
  - CLI with body file: python send_emails.py --subject "Hi" --body-file message.txt
  - Programmatic: from send_emails import send_bulk; send_bulk("Hi","Message")

Security: Do NOT commit your real .env file with credentials. Use .env.example as a template
and add .env to .gitignore (the script does not write credentials anywhere).
"""

import csv
import os
import re
import time
import argparse
from email.message import EmailMessage
import smtplib
import ssl

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    # dotenv is optional; environment variables can be set in other ways
    pass

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

DEFAULT_DELAY = 1.0  # seconds between sends


def load_recipients(path="recipients.csv"):
    """Return a list of unique, validated email addresses from the CSV.
    Expects a header row containing an `email` column. If no header, it will
    attempt to read the first column as the address.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"Recipients file not found: {path}")

    emails = []
    with open(path, newline="", encoding="utf-8") as f:
        # try DictReader first
        reader = csv.DictReader(f)
        if "email" in (reader.fieldnames or []):
            for row in reader:
                addr = (row.get("email") or "").strip()
                if addr:
                    emails.append(addr)
        else:
            # fall back to plain reader (first column each row)
            f.seek(0)
            reader2 = csv.reader(f)
            for row in reader2:
                if not row:
                    continue
                addr = row[0].strip()
                if addr.lower() == "email":
                    continue
                emails.append(addr)

    # validate and dedupe while preserving order
    seen = set()
    out = []
    for e in emails:
        e = e.strip()
        if not e:
            continue
        if not EMAIL_RE.match(e):
            print(f"Skipping invalid email: {e}")
            continue
        key = e.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(e)
    return out


def get_smtp_config():
    email_address = os.getenv("EMAIL_ADDRESS")
    password = os.getenv("EMAIL_PASSWORD")
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    use_starttls = os.getenv("SMTP_STARTTLS", "1") not in ("0", "false", "False")

    if not email_address or not password:
        raise RuntimeError(
            "SMTP credentials not found. Set EMAIL_ADDRESS and EMAIL_PASSWORD in your environment or a .env file."
        )

    return email_address, password, smtp_server, smtp_port, use_starttls


def send_message(smtp, from_addr, to_addr, subject, body, html=False):
    msg = EmailMessage()
    msg["From"] = from_addr
    msg["To"] = to_addr
    msg["Subject"] = subject
    if html:
        msg.add_alternative(body, subtype="html")
    else:
        msg.set_content(body)
    smtp.send_message(msg)


def send_bulk(subject, body, recipients_path="recipients.csv", delay=DEFAULT_DELAY, html=False, dry_run=False):
    recipients = load_recipients(recipients_path)
    if not recipients:
        print("No recipients found. Aborting.")
        return {"sent": 0, "skipped": 0}

    print(f"Loaded {len(recipients)} recipients from {recipients_path}")

    if dry_run:
        for r in recipients:
            print(f"[dry-run] would send to: {r}")
        return {"sent": 0, "skipped": len(recipients)}

    from_addr, password, server, port, starttls = get_smtp_config()

    context = ssl.create_default_context()
    sent = 0
    skipped = 0

    with smtplib.SMTP(server, port, timeout=30) as smtp:
        if starttls:
            smtp.starttls(context=context)
        smtp.login(from_addr, password)

        for to_addr in recipients:
            try:
                send_message(smtp, from_addr, to_addr, subject, body, html=html)
                sent += 1
                print(f"Sent to: {to_addr}")
            except Exception as e:
                skipped += 1
                print(f"Failed to send to {to_addr}: {e}")
            time.sleep(delay)

    print(f"Done. Sent: {sent}, Failed/Skipped: {skipped}")
    return {"sent": sent, "skipped": skipped}


def main():
    parser = argparse.ArgumentParser(description="Send a simple bulk email to addresses in recipients.csv")
    parser.add_argument("--subject", required=True, help="Email subject")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--body", help="Plain text body")
    group.add_argument("--body-file", help="Read body from a text file")
    parser.add_argument("--recipients", default="recipients.csv", help="Path to recipients CSV")
    parser.add_argument("--delay", type=float, default=DEFAULT_DELAY, help="Seconds to wait between sends")
    parser.add_argument("--html", action="store_true", help="Send body as HTML")
    parser.add_argument("--dry-run", action="store_true", help="Print recipients without sending")

    args = parser.parse_args()

    if args.body_file:
        with open(args.body_file, "r", encoding="utf-8") as f:
            body = f.read()
    else:
        body = args.body

    send_bulk(args.subject, body, recipients_path=args.recipients, delay=args.delay, html=args.html, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
