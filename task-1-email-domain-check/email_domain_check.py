import argparse
import sys
from pathlib import Path
from typing import Iterable, Optional

try:
    import dns.exception
    import dns.resolver
except ModuleNotFoundError:
    print(
        "Missing dependency 'dnspython'. Install it with 'pip install dnspython'.",
        file=sys.stderr,
    )
    sys.exit(1)


STATUS_DOMAIN_VALID = "domain is valid"
STATUS_DOMAIN_MISSING = "domain does not exist"
STATUS_MX_INVALID = "MX records are missing or invalid"
STATUS_INVALID_EMAIL = "invalid email format"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate email domains by checking DNS MX records."
    )
    parser.add_argument(
        "input_file",
        help="Path to a text file containing one email address per line.",
    )
    return parser.parse_args()


def read_emails(file_path: Path) -> Iterable[str]:
    with file_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            email = line.strip()
            if not email or email.startswith("#"):
                continue
            yield email


def extract_domain(email: str) -> Optional[str]:
    if "@" not in email or " " in email:
        return None

    local_part, domain = email.rsplit("@", 1)
    if not local_part or not domain:
        return None

    domain = domain.lower()
    return domain.rstrip(".")


def domain_exists(domain: str, resolver: dns.resolver.Resolver) -> bool:
    for record_type in ("A", "AAAA", "NS"):
        try:
            resolver.resolve(domain, record_type)
            return True
        except dns.resolver.NXDOMAIN:
            return False
        except dns.exception.DNSException:
            continue
    return True


def classify_domain(domain: str, resolver: dns.resolver.Resolver) -> str:
    try:
        answers = resolver.resolve(domain, "MX")
        return STATUS_DOMAIN_VALID if len(answers) > 0 else STATUS_MX_INVALID
    except dns.resolver.NXDOMAIN:
        return STATUS_DOMAIN_MISSING
    except (dns.resolver.NoAnswer, dns.resolver.NoNameservers):
        return (
            STATUS_MX_INVALID if domain_exists(domain, resolver)
            else STATUS_DOMAIN_MISSING
        )
    except dns.exception.Timeout:
        return STATUS_MX_INVALID
    except dns.exception.DNSException:
        return STATUS_MX_INVALID


def build_resolver() -> dns.resolver.Resolver:
    resolver = dns.resolver.Resolver()
    resolver.timeout = 5.0
    resolver.lifetime = 5.0
    return resolver


def format_status(status: str) -> str:
    if status == STATUS_DOMAIN_VALID:
        return "[OK]    "
    if status == STATUS_DOMAIN_MISSING:
        return "[ERROR] "
    if status == STATUS_MX_INVALID:
        return "[WARN]  "
    return "[SKIP]  "


def main() -> None:
    args = parse_args()
    file_path = Path(args.input_file)

    if not file_path.exists():
        print(f"Input file not found: {file_path}", file=sys.stderr)
        sys.exit(1)

    emails = list(read_emails(file_path))
    if not emails:
        print(f"No valid emails found in {file_path}", file=sys.stderr)
        sys.exit(1)

    resolver = build_resolver()

    for email in emails:
        domain = extract_domain(email)
        if not domain:
            status = STATUS_INVALID_EMAIL
        else:
            status = classify_domain(domain, resolver)

        label = format_status(status)
        print(f"{label} {email:<35} {status}")


if __name__ == "__main__":
    main()
