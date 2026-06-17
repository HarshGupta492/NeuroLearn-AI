import dns.resolver
BLOCKED_DOMAINS = {
    "mailinator.com",
    "10minutemail.com",
    "temp-mail.org",
    "guerrillamail.com",
}




def validate_email_domain(
    email: str
) -> bool:
    try:
        domain = email.split("@")[1]
        dns.resolver.resolve(
            domain,
            "MX"
        )
        return True

    except Exception:
        return False