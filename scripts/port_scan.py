#!/usr/bin/env python3
"""
Small TCP port/service scanner, kept as a fallback for when Nmap is unavailable.

It was used in the first pass of this project. The final results in
recon/nmap/ come from the real Nmap, run through Docker.

By default it checks only port 3000, the one port that is in scope. Pass a
range only for a host where every port is in scope.

Usage:
    python port_scan.py <host> [start_port] [end_port]

Output: human-readable to stdout, also returns structured results.
"""
import socket
import sys
import ssl
import http.client
from datetime import datetime, timezone

DEFAULT_PORTS = [3000]


def grab_banner(host, port, timeout=1.5):
    try:
        with socket.create_connection((host, port), timeout=timeout) as s:
            s.settimeout(timeout)
            try:
                s.sendall(b"\r\n")
            except OSError:
                pass
            try:
                data = s.recv(256)
                return data.decode(errors="replace").strip()
            except socket.timeout:
                return ""
    except Exception:
        return None


def http_fingerprint(host, port, use_ssl=False, timeout=2.0):
    try:
        if use_ssl:
            conn = http.client.HTTPSConnection(
                host, port, timeout=timeout,
                context=ssl._create_unverified_context())
        else:
            conn = http.client.HTTPConnection(host, port, timeout=timeout)
        conn.request("GET", "/", headers={"User-Agent": "portfolio-security-scan/1.0"})
        resp = conn.getresponse()
        headers = dict(resp.getheaders())
        conn.close()
        return resp.status, headers
    except Exception:
        return None, None


def scan(host, ports):
    results = []
    for port in ports:
        try:
            with socket.create_connection((host, port), timeout=0.5):
                state = "open"
        except (ConnectionRefusedError, OSError):
            continue
        except Exception:
            continue

        banner = grab_banner(host, port)
        http_status, http_headers = (None, None)
        if port in (80, 3000, 8000, 8080, 8888, 5000):
            http_status, http_headers = http_fingerprint(host, port, use_ssl=False)
        elif port in (443, 8443):
            http_status, http_headers = http_fingerprint(host, port, use_ssl=True)

        results.append({
            "port": port,
            "state": state,
            "banner": banner,
            "http_status": http_status,
            "http_headers": http_headers,
        })
    return results


def main():
    host = sys.argv[1] if len(sys.argv) > 1 else "localhost"
    if len(sys.argv) > 3:
        ports = range(int(sys.argv[2]), int(sys.argv[3]) + 1)
    else:
        ports = DEFAULT_PORTS

    print(f"# TCP connect scan of {host}")
    print(f"# Started: {datetime.now(timezone.utc).isoformat()}")
    print(f"# Ports checked: {len(list(ports)) if not isinstance(ports, list) else len(ports)}")
    print("# Tool: port_scan.py")
    print()

    results = scan(host, ports)
    if not results:
        print("No open ports found among checked list.")
        return

    print(f"{'PORT':<8}{'STATE':<8}{'SERVICE/EVIDENCE'}")
    for r in results:
        evidence = ""
        if r["http_status"] is not None:
            server_hdr = (r["http_headers"] or {}).get("Server", "unknown")
            evidence = f"HTTP {r['http_status']} | Server: {server_hdr}"
        elif r["banner"]:
            evidence = f"banner: {r['banner'][:80]!r}"
        else:
            evidence = "(no banner on connect)"
        print(f"{r['port']:<8}{r['state']:<8}{evidence}")

    print()
    print("# Full HTTP headers for any HTTP(S) service found:")
    for r in results:
        if r["http_headers"]:
            print(f"\n## Port {r['port']} response headers:")
            for k, v in r["http_headers"].items():
                print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
