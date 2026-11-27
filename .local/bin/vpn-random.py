#!/usr/bin/env python3
"""Connect to an imported Surfshark VPN: random, per-country, or by name.

Usage:
  vpn-random.py [COUNTRY ...]      connect to a random server (default countries)
  vpn-random.py --list             print menu lines (for fzf/dmenu)
  vpn-random.py --pick LINE        act on a line produced by --list
  vpn-random.py --disconnect       disconnect any active Surfshark VPN
  vpn-random.py -n [COUNTRY ...]   dry run

COUNTRY is a code (fr, us, uk) or a name ("France", "united kingdom").
Standalone: standard library only.
"""

from __future__ import annotations

import argparse
import difflib
import random
import re
import shutil
import subprocess
import sys

# ---- Configuration ---------------------------------------------------------
DEFAULT_COUNTRIES = [
    "nl",
    "de",
    "fr",
    "se",
    "dk",
    "fi",
    "be",
    "at",
    "pl",
    "ro",
    "es",
    "cz",
    "ie",
    "it",
]
DEFAULT_TRIES = 3  # servers to try before giving up
NOTIFY = True  # desktop notification via notify-send
# ----------------------------------------------------------------------------

# Menu labels
RANDOM_LABEL = "Random"
RANDOM_PREFIX = "Random in "
DISCONNECT_LABEL = "Disconnect"
ACTIVE_MARK = "* "

COUNTRIES = {
    "ad": "Andorra",
    "ae": "United Arab Emirates",
    "al": "Albania",
    "am": "Armenia",
    "ar": "Argentina",
    "at": "Austria",
    "au": "Australia",
    "az": "Azerbaijan",
    "ba": "Bosnia and Herzegovina",
    "bd": "Bangladesh",
    "be": "Belgium",
    "bg": "Bulgaria",
    "bn": "Brunei",
    "bo": "Bolivia",
    "br": "Brazil",
    "bs": "Bahamas",
    "bt": "Bhutan",
    "bz": "Belize",
    "ca": "Canada",
    "ch": "Switzerland",
    "cl": "Chile",
    "co": "Colombia",
    "cr": "Costa Rica",
    "cy": "Cyprus",
    "cz": "Czechia",
    "de": "Germany",
    "dk": "Denmark",
    "dz": "Algeria",
    "ec": "Ecuador",
    "ee": "Estonia",
    "eg": "Egypt",
    "es": "Spain",
    "fi": "Finland",
    "fr": "France",
    "ge": "Georgia",
    "gh": "Ghana",
    "gl": "Greenland",
    "gr": "Greece",
    "hk": "Hong Kong",
    "hr": "Croatia",
    "hu": "Hungary",
    "id": "Indonesia",
    "ie": "Ireland",
    "il": "Israel",
    "im": "Isle of Man",
    "in": "India",
    "is": "Iceland",
    "it": "Italy",
    "jp": "Japan",
    "kh": "Cambodia",
    "kr": "South Korea",
    "kz": "Kazakhstan",
    "la": "Laos",
    "li": "Liechtenstein",
    "lk": "Sri Lanka",
    "lt": "Lithuania",
    "lu": "Luxembourg",
    "lv": "Latvia",
    "ma": "Morocco",
    "mc": "Monaco",
    "md": "Moldova",
    "me": "Montenegro",
    "mk": "North Macedonia",
    "mm": "Myanmar",
    "mn": "Mongolia",
    "mo": "Macau",
    "mt": "Malta",
    "mx": "Mexico",
    "my": "Malaysia",
    "ng": "Nigeria",
    "nl": "Netherlands",
    "no": "Norway",
    "np": "Nepal",
    "nz": "New Zealand",
    "pa": "Panama",
    "pe": "Peru",
    "ph": "Philippines",
    "pk": "Pakistan",
    "pl": "Poland",
    "pr": "Puerto Rico",
    "pt": "Portugal",
    "py": "Paraguay",
    "ro": "Romania",
    "rs": "Serbia",
    "sa": "Saudi Arabia",
    "se": "Sweden",
    "sg": "Singapore",
    "si": "Slovenia",
    "sk": "Slovakia",
    "th": "Thailand",
    "tr": "Turkey",
    "tw": "Taiwan",
    "ua": "Ukraine",
    "uk": "United Kingdom",
    "us": "USA",
    "uy": "Uruguay",
    "uz": "Uzbekistan",
    "ve": "Venezuela",
    "vn": "Vietnam",
    "za": "South Africa",
}

# Casefolded country name -> canonical country name
BY_NAME = {n.casefold(): n for n in COUNTRIES.values()}
# Strips a disambiguation suffix like " (nyc-st001)"
SUFFIX_RE = re.compile(r" \([^)]*\)$")


def notify(summary: str, body: str = "", urgent: bool = False) -> None:
    if NOTIFY and shutil.which("notify-send"):
        cmd = ["notify-send", "-a", "vpn-random", "-i", "network-vpn"]
        if urgent:
            cmd += ["-u", "critical"]
        subprocess.run([*cmd, summary, body], capture_output=True)


def fail(msg: str) -> None:
    notify("VPN connection failed", msg, urgent=True)
    sys.exit(msg)


def nmcli(*args: str) -> str:
    """Run nmcli; raises CalledProcessError on failure."""
    return subprocess.run(
        ["nmcli", *args], capture_output=True, text=True, check=True
    ).stdout


def resolve(arg: str) -> str:
    """Country code or name -> canonical country name, or exit with a hint."""
    key = arg.strip().casefold()
    if key in COUNTRIES:
        return COUNTRIES[key]
    if key in BY_NAME:
        return BY_NAME[key]
    close = difflib.get_close_matches(key, [*COUNTRIES, *BY_NAME], n=3)
    hint = ""
    if close:
        names = sorted({COUNTRIES.get(c) or BY_NAME[c] for c in close})
        hint = f" (did you mean: {', '.join(names)}?)"
    fail(f"Unknown country: {arg}{hint}")


def country_of(name: str) -> str | None:
    """'Paris - France' -> 'France', 'Singapore' -> 'Singapore', else None."""
    base = SUFFIX_RE.sub("", name)
    country = base.rsplit(" - ", 1)[-1]
    return BY_NAME.get(country.casefold())


def vpn_connections(active: bool = False) -> list[tuple[str, str, str]]:
    """Return (name, uuid, country) for Surfshark-named VPN connections."""
    args = ["-g", "NAME,UUID,TYPE", "connection", "show"]
    if active:
        args.append("--active")
    result = []
    for line in nmcli(*args).splitlines():
        name, uuid, ctype = line.rsplit(":", 2)
        if ctype != "vpn":
            continue
        name = name.replace("\\:", ":")  # nmcli escapes colons in terse mode
        country = country_of(name)
        if country:
            result.append((name, uuid, country))
    return result


def load() -> tuple[list[tuple[str, str, str]], list[tuple[str, str, str]]]:
    """All Surfshark VPN connections, and the active ones."""
    try:
        return vpn_connections(), vpn_connections(active=True)
    except FileNotFoundError:
        fail("nmcli not found - is NetworkManager installed?")
    except subprocess.CalledProcessError as e:
        fail(f"nmcli failed: {e.stderr.strip()}")


def default_wanted() -> set[str]:
    return {resolve(c) for c in DEFAULT_COUNTRIES}


def random_label() -> str:
    if not DEFAULT_COUNTRIES:
        return RANDOM_LABEL
    return f"{RANDOM_LABEL} ({', '.join(sorted(default_wanted()))})"


def print_menu() -> None:
    all_vpns, active = load()
    active_names = {name for name, _, _ in active}

    print(random_label())
    for country in sorted({c for _, _, c in all_vpns}):
        print(f"{RANDOM_PREFIX}{country}")
    if active:
        print(DISCONNECT_LABEL)
    for name, _, _ in sorted(all_vpns, key=lambda v: (v[2], v[0])):
        print(f"{ACTIVE_MARK}{name}" if name in active_names else name)


def disconnect(active: list[tuple[str, str, str]]) -> None:
    for name, uuid, _ in active:
        print(f"Disconnecting {name}")
        subprocess.run(
            ["nmcli", "connection", "down", "uuid", uuid], capture_output=True
        )


def connect(
    picks: list[tuple[str, str, str]], active: list[tuple[str, str, str]]
) -> None:
    disconnect(active)
    errors = []
    for name, uuid, _ in picks:
        print(f"Connecting to {name}...", flush=True)
        try:
            nmcli("--wait", "30", "connection", "up", "uuid", uuid)
        except subprocess.CalledProcessError as e:
            err = e.stderr.strip()
            print(f"  failed: {err}", file=sys.stderr)
            errors.append(f"{name}: {err.splitlines()[-1] if err else 'unknown error'}")
            continue
        print(f"Connected to {name}")
        notify("VPN connected", name)
        return
    fail(f"Tried {len(picks)} server(s):\n" + "\n".join(errors))


def choose(
    all_vpns: list[tuple[str, str, str]],
    active: list[tuple[str, str, str]],
    wanted: set[str],
    tries: int,
) -> list[tuple[str, str, str]]:
    candidates = [v for v in all_vpns if v[2] in wanted]
    if not candidates:
        fail(f"No imported VPNs for: {', '.join(sorted(wanted))}")
    # Prefer a server other than the one we're on, if there is a choice
    active_uuids = {uuid for _, uuid, _ in active}
    pool = [v for v in candidates if v[1] not in active_uuids] or candidates
    random.shuffle(pool)
    return pool[: max(1, tries)]


def do_pick(line: str, tries: int, dry_run: bool) -> None:
    text = line.strip()
    if text.startswith(ACTIVE_MARK):
        text = text[len(ACTIVE_MARK) :]
    if not text:
        return

    all_vpns, active = load()

    if text == RANDOM_LABEL or text.startswith(RANDOM_LABEL + " ("):
        wanted = default_wanted() or {c for _, _, c in all_vpns}
    elif text.startswith(RANDOM_PREFIX):
        wanted = {resolve(text[len(RANDOM_PREFIX) :])}
    elif text == DISCONNECT_LABEL:
        if dry_run:
            print("Would disconnect:", ", ".join(n for n, _, _ in active) or "nothing")
        else:
            disconnect(active)
            notify("VPN disconnected")
        return
    else:
        match = [v for v in all_vpns if v[0] == text]
        if not match:
            fail(f"No VPN connection named: {text}")
        if dry_run:
            print(f"Would connect to {match[0][0]}")
        else:
            connect(match, active)
        return

    picks = choose(all_vpns, active, wanted, tries)
    if dry_run:
        print("Would try, in order:")
        for name, _, _ in picks:
            print(f"  {name}")
        return
    connect(picks, active)


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("countries", nargs="*", metavar="COUNTRY")
    ap.add_argument(
        "-t",
        "--tries",
        type=int,
        default=DEFAULT_TRIES,
        help=f"servers to try before giving up (default: {DEFAULT_TRIES})",
    )
    ap.add_argument(
        "-n",
        "--dry-run",
        action="store_true",
        help="show what would happen without doing it",
    )
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument(
        "-l", "--list", action="store_true", help="print menu lines for fzf/dmenu"
    )
    mode.add_argument(
        "-p", "--pick", metavar="LINE", help="act on a line produced by --list"
    )
    mode.add_argument(
        "-d",
        "--disconnect",
        action="store_true",
        help="disconnect any active Surfshark VPN",
    )
    args = ap.parse_args()

    if args.list:
        print_menu()
        return
    if args.pick is not None:
        do_pick(args.pick, args.tries, args.dry_run)
        return
    if args.disconnect:
        _, active = load()
        disconnect(active)
        notify("VPN disconnected")
        return

    wanted = {resolve(c) for c in args.countries} or default_wanted()
    if not wanted:
        fail("No countries given and DEFAULT_COUNTRIES is empty")
    all_vpns, active = load()
    picks = choose(all_vpns, active, wanted, args.tries)
    if args.dry_run:
        print("Would try, in order:")
        for name, _, _ in picks:
            print(f"  {name}")
        return
    connect(picks, active)


if __name__ == "__main__":
    main()
