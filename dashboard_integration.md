Integration instructions: how to use the new recipients.csv + send_emails.py

1) Add SMTP credentials
   - Copy .env.example -> .env and fill EMAIL_ADDRESS and EMAIL_PASSWORD (or export env vars)
   - Make sure .env is in .gitignore

2) Install dependencies
   - pip install python-dotenv
   (only required if you want to load a .env file automatically)

3) Sending from the command line
   - python send_emails.py --subject "Hello" --body "This is a test" --dry-run
   - Remove --dry-run to actually send

4) Integrating in your dashboard (Python application)

   If your dashboard is a Python app, you can call the send_bulk function directly.

   Example snippet to paste into your dashboard code where you want to send mails:

   ```python
   # import the function
   from send_emails import send_bulk

   # call it with subject and message body
   result = send_bulk(
       subject="Monthly update",
       body="Hello! This is the newsletter.",
       recipients_path="recipients.csv",
       delay=1.0,
       html=False,
       dry_run=False,
   )
   print(result)
   ```

   If your dashboard is not Python (e.g., a compiled .exe or a batch runner), you can run the script as a subprocess:

   ```python
   import subprocess
   subprocess.run(["python", "send_emails.py", "--subject", "Hi", "--body", "Hello everyone"], check=True)
   ```

5) Notes & safety
   - Do not commit real credentials. Use .env + .gitignore.
   - Many SMTP providers rate-limit — use `--delay` to avoid being throttled.
   - For large lists consider batching and monitoring for bounce handling.

If you want, I can also:
1) Add .env to .gitignore in this repo.
2) Edit your dashboard file to add a button/command that calls send_bulk directly — tell me which file is your dashboard code (the current dashboard.py in the repo looks like a Windows batch file), and I will modify the correct Python dashboard file.
