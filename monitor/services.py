import ssl
import subprocess
from datetime import datetime, timezone as dt_timezone
from socket import create_connection, gethostbyname_ex
from time import perf_counter
from urllib import error, request
from urllib.parse import urlparse, urlunparse

from django.conf import settings
from django.utils import timezone

from .models import CheckLog, MonitoredSite


def _flatten_name(parts):
    values = []
    for group in parts:
        for key, value in group:
            values.append(f"{key}={value}")
    return ", ".join(values)


def _parse_cert_time(value):
    if not value:
        return None
    parsed = datetime.strptime(value, "%b %d %H:%M:%S %Y %Z")
    return timezone.make_aware(parsed, dt_timezone.utc)


def _fetch_ssl_details(site: MonitoredSite):
    parsed = urlparse(site.url)
    if parsed.scheme != "https" or not parsed.hostname:
        return {
            "ssl_issuer": "",
            "ssl_subject": "",
            "ssl_issued_at": None,
            "ssl_expires_at": None,
        }

    context = ssl.create_default_context()
    port = parsed.port or 443

    with create_connection((parsed.hostname, port), timeout=getattr(settings, "MONITOR_DEFAULT_TIMEOUT", 10)) as sock:
        with context.wrap_socket(sock, server_hostname=parsed.hostname) as secure_sock:
            cert = secure_sock.getpeercert()

    return {
        "ssl_issuer": _flatten_name(cert.get("issuer", [])),
        "ssl_subject": _flatten_name(cert.get("subject", [])),
        "ssl_issued_at": _parse_cert_time(cert.get("notBefore")),
        "ssl_expires_at": _parse_cert_time(cert.get("notAfter")),
    }


def _probe_status(url, timeout):
    req = request.Request(url, headers={"User-Agent": "Django Monitor Bot/1.0"})
    try:
        with request.urlopen(req, timeout=timeout) as response:
            return {
                "status_code": getattr(response, "status", None) or response.getcode(),
                "final_url": response.geturl(),
            }
    except error.HTTPError as exc:
        return {"status_code": exc.code, "final_url": getattr(exc, "url", url)}
    except Exception:
        return {"status_code": None, "final_url": ""}


def _make_url(parsed, scheme, hostname):
    if not hostname:
        return ""
    default_port = 443 if scheme == "https" else 80
    netloc = hostname
    if parsed.port and parsed.port != default_port:
        netloc = f"{hostname}:{parsed.port}"
    return urlunparse((scheme, netloc, parsed.path or "/", "", parsed.query, ""))


def _with_www(hostname):
    if not hostname:
        return ""
    if hostname.startswith("www."):
        return hostname
    return f"www.{hostname}"


def _without_www(hostname):
    if hostname.startswith("www."):
        return hostname[4:]
    return hostname


def _fetch_protocol_statuses(site: MonitoredSite):
    parsed = urlparse(site.url)
    if not parsed.hostname:
        return {
            "http_status_code": None,
            "https_status_code": None,
            "http_www_status_code": None,
            "https_www_status_code": None,
            "redirect_url": "",
        }

    timeout = getattr(settings, "MONITOR_DEFAULT_TIMEOUT", 10)
    bare_host = _without_www(parsed.hostname)
    www_host = _with_www(bare_host)
    main_probe = _probe_status(site.url, timeout)
    http_probe = _probe_status(_make_url(parsed, "http", bare_host), timeout)
    https_probe = _probe_status(_make_url(parsed, "https", bare_host), timeout)
    http_www_probe = _probe_status(_make_url(parsed, "http", www_host), timeout)
    https_www_probe = _probe_status(_make_url(parsed, "https", www_host), timeout)
    return {
        "http_status_code": http_probe["status_code"],
        "https_status_code": https_probe["status_code"],
        "http_www_status_code": http_www_probe["status_code"],
        "https_www_status_code": https_www_probe["status_code"],
        "redirect_url": main_probe["final_url"] if main_probe["final_url"] and main_probe["final_url"] != site.url else "",
    }


def _fetch_domain_details(site: MonitoredSite):
    parsed = urlparse(site.url)
    hostname = parsed.hostname or ""
    port = parsed.port or (443 if parsed.scheme == "https" else 80 if parsed.scheme == "http" else None)
    path = parsed.path or "/"

    try:
        resolved = gethostbyname_ex(hostname)[2]
        ip_address = ", ".join(resolved[:3])
    except Exception:
        ip_address = ""

    return {
        "domain_name": hostname,
        "domain_ip": ip_address,
        "domain_port": port,
        "domain_path": path,
    }


def _root_domain(hostname):
    parts = [part for part in hostname.split(".") if part]
    if len(parts) >= 2:
        return ".".join(parts[-2:])
    return hostname


def _fetch_nameservers(site: MonitoredSite):
    hostname = urlparse(site.url).hostname or ""
    if not hostname:
        return ""
    target = _root_domain(hostname)
    try:
        result = subprocess.run(
            ["nslookup", "-type=ns", target],
            capture_output=True,
            text=True,
            timeout=getattr(settings, "MONITOR_DEFAULT_TIMEOUT", 10),
            check=False,
        )
    except Exception:
        return ""

    nameservers = []
    for line in result.stdout.splitlines():
        lower_line = line.lower()
        if "nameserver =" in lower_line:
            nameservers.append(line.split("=", 1)[1].strip())
        elif "internet address =" in lower_line and nameservers:
            continue
    return ", ".join(dict.fromkeys(nameservers))


def _build_result(site, is_up, status_code=None, response_time=None, error_message=""):
    status_label = "UP" if is_up else "DOWN"
    if is_up:
        site.consecutive_failures = 0
    else:
        site.consecutive_failures += 1

    site.is_alerting = site.consecutive_failures >= site.fail_threshold
    site.last_status = status_label
    site.last_status_code = status_code
    site.last_response_time = response_time
    site.last_checked_at = timezone.now()
    try:
        ssl_details = _fetch_ssl_details(site)
    except Exception:
        ssl_details = {
            "ssl_issuer": "",
            "ssl_subject": "",
            "ssl_issued_at": None,
            "ssl_expires_at": None,
        }
    protocol_statuses = _fetch_protocol_statuses(site)
    domain_details = _fetch_domain_details(site)
    site.ssl_issuer = ssl_details["ssl_issuer"]
    site.ssl_subject = ssl_details["ssl_subject"]
    site.ssl_issued_at = ssl_details["ssl_issued_at"]
    site.ssl_expires_at = ssl_details["ssl_expires_at"]
    site.domain_name = domain_details["domain_name"]
    site.domain_ip = domain_details["domain_ip"]
    site.domain_port = domain_details["domain_port"]
    site.domain_path = domain_details["domain_path"]
    site.domain_nameservers = _fetch_nameservers(site)
    site.http_status_code = protocol_statuses["http_status_code"]
    site.https_status_code = protocol_statuses["https_status_code"]
    site.http_www_status_code = protocol_statuses["http_www_status_code"]
    site.https_www_status_code = protocol_statuses["https_www_status_code"]
    site.redirect_url = protocol_statuses["redirect_url"]
    site.save(
        update_fields=[
            "consecutive_failures",
            "is_alerting",
            "last_status",
            "last_status_code",
            "last_response_time",
            "last_checked_at",
            "ssl_issuer",
            "ssl_subject",
            "ssl_issued_at",
            "ssl_expires_at",
            "domain_name",
            "domain_ip",
            "domain_port",
            "domain_path",
            "domain_nameservers",
            "http_status_code",
            "https_status_code",
            "http_www_status_code",
            "https_www_status_code",
            "redirect_url",
            "updated_at",
        ]
    )

    CheckLog.objects.create(
        site=site,
        is_up=is_up,
        status_label=status_label,
        status_code=status_code,
        response_time=response_time,
        error_message=error_message[:255],
    )


def perform_check(site: MonitoredSite):
    start = perf_counter()
    timeout = getattr(settings, "MONITOR_DEFAULT_TIMEOUT", 10)
    req = request.Request(site.url, headers={"User-Agent": "Django Monitor Bot/1.0"})

    try:
        with request.urlopen(req, timeout=timeout) as response:
            response_time = round(perf_counter() - start, 3)
            status_code = getattr(response, "status", None) or response.getcode()
            is_up = status_code == site.expected_status
            _build_result(site, is_up=is_up, status_code=status_code, response_time=response_time)
    except error.HTTPError as exc:
        response_time = round(perf_counter() - start, 3)
        _build_result(
            site,
            is_up=False,
            status_code=exc.code,
            response_time=response_time,
            error_message=f"HTTP error: {exc.reason}",
        )
    except Exception as exc:
        _build_result(site, is_up=False, error_message=str(exc))


def get_due_sites():
    now = timezone.now()
    due_sites = []
    for site in MonitoredSite.objects.filter(is_active=True):
        if not site.last_checked_at or site.next_check_at <= now:
            due_sites.append(site)
    return due_sites
