# Task 1 — Email Domain Check

This folder contains `email_domain_check.py` plus a sample `emails.txt`. The script validates each domain by querying DNS MX records and prints the required status for every email address.

## Prerequisites

- Python 3.9+
- [`dnspython`](https://www.dnspython.org/) (installed inside a virtual environment is recommended)
- Internet connectivity for DNS lookups

### Create and Activate a Virtual Environment

```bash
cd task-1-email-domain-check
python3 -m venv .venv
source .venv/bin/activate
pip install dnspython
```

Deactivate later with `deactivate`.

## Input File

`emails.txt` contains one email per line. You may replace its contents with your own test data, but keep the one-line-per-email format.

## Run the Script

With the virtual environment active:

```bash
python3 email_domain_check.py emails.txt
```

Each line of output maps an email to one of the statuses (`domain is valid`, `domain does not exist`, `MX records are missing or invalid`, `invalid email format`). Errors are printed to `stderr` but the script continues processing the remaining emails.
