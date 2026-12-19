"""The UniFi, Checkmk and Xen Orchestra export scripts (app/static/scripts).

Each script runs against a fake `curl` that answers like the product's API (the shapes
were read from real consoles); the file it writes is then read by revrook's importer.
They need bash and jq, as on the MSP's machine.
"""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from app.importers.generic import ADAPTERS

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "app" / "static" / "scripts"
BY_CODE = {adapter.source_code: adapter for adapter in ADAPTERS}
BASH = shutil.which("bash")
STAMP = re.compile(r",\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
FAKE_CURL = """#!/usr/bin/env bash
printf '%s\\n' "$@" -- >>"$CURL_LOG"
if [[ -n "${CURL_EXIT:-}" ]]; then exit "$CURL_EXIT"; fi
for arg in "$@"; do case "$arg" in http*) url="$arg" ;; esac; done
for f in "$ANSWERS"/*.match; do
  if [[ "$url" == *"$(cat "$f")"* ]]; then cat "${f%.match}.json"; exit 0; fi
done
echo "unexpected request: $url" >&2; exit 22
"""


def invoke(
    tmp: Path, script: str, answers: list[tuple[str, object]], env: dict
) -> subprocess.CompletedProcess[str]:
    """Runs a script against the fake curl; each call's arguments go to tmp/curl.log."""
    if BASH is None or shutil.which("jq") is None:
        pytest.skip("bash and jq are needed")
    folder = tmp / "answers"
    folder.mkdir()
    for number, (match, body) in enumerate(answers):  # the first match wins
        (folder / f"{number:02d}.match").write_text(match, encoding="utf-8")
        (folder / f"{number:02d}.json").write_text(json.dumps(body), encoding="utf-8")
    fake = tmp / "bin" / "curl"
    fake.parent.mkdir()
    fake.write_text(FAKE_CURL, encoding="utf-8", newline="\n")
    fake.chmod(0o755)
    (tmp / "curl.log").touch()
    path = f"{fake.parent}{os.pathsep}{os.environ['PATH']}"
    environ = {
        **os.environ,
        **env,
        "PATH": path,
        "ANSWERS": folder.as_posix(),
        "CURL_LOG": (tmp / "curl.log").as_posix(),
    }
    return subprocess.run(
        [BASH, (SCRIPTS / script).as_posix(), (tmp / "out").as_posix()],
        env=environ,
        capture_output=True,
        text=True,
    )


def run(tmp: Path, script: str, answers: list[tuple[str, object]], env: dict) -> Path:
    invoke(tmp, script, answers, env).check_returncode()
    return tmp / "out"


def calls(tmp: Path) -> list[list[str]]:
    """The arguments of each curl call the script made."""
    text = (tmp / "curl.log").read_text(encoding="utf-8")
    return [x.split("\n") for x in text.removesuffix("--\n").split("\n--\n") if x]


def lines(file: Path) -> list[str]:
    """The lines of a written file without the exported_at column every line has."""
    text = file.read_text(encoding="utf-8").splitlines()
    assert text[0].endswith(",exported_at") and all(STAMP.search(x) for x in text[1:])
    return [text[0].removesuffix(",exported_at")] + [STAMP.sub("", x) for x in text[1:]]


def summary(code: str, file: Path) -> dict:
    result = BY_CODE[code].parse(file.read_bytes(), 1000)
    value = dict(result.facts[-1].value)
    assert value["rows_rejected"] == 0 and value["capture_time_source"] == "file"
    return value


def page(items: list) -> dict:
    return {"data": items, "totalCount": len(items)}


def ports(*values: int) -> dict:
    items = [{"type": "PORT_NUMBER", "value": v} for v in values]
    return {
        "trafficFilter": {
            "type": "PORT",
            "portFilter": {"type": "PORTS", "items": items},
        }
    }


def policy(
    name: str,
    source: str,
    target: str,
    *,
    origin: str = "USER_DEFINED",
    destination: dict | None = None,
    protocol: str = "TCP",
) -> dict:
    return {
        "name": name,
        "enabled": True,
        "action": {"type": "ALLOW"},
        "metadata": {"origin": origin},
        "source": {"zoneId": source},
        "destination": {"zoneId": target, **(destination or {})},
        "ipProtocolScope": {"protocolFilter": {"protocol": {"name": protocol}}},
    }


UNIFI = [
    (
        "firewall/zones",
        page(
            [
                {"id": "z-ext", "name": "External", "networkIds": []},
                {"id": "z-gw", "name": "Gateway", "networkIds": []},
                {"id": "z-int", "name": "Internal", "networkIds": ["n-lan"]},
                {"id": "z-guest", "name": "Guest", "networkIds": ["n-guest"]},
            ]
        ),
    ),
    (
        "firewall/policies",
        page(
            [
                policy(
                    "Allow SSH to the gateway", "z-ext", "z-gw", destination=ports(22)
                ),
                policy(
                    "Allow Return Traffic", "z-ext", "z-int", origin="SYSTEM_DEFINED"
                ),
                policy(
                    "Allow Router Advertisements",
                    "z-ext",
                    "z-gw",
                    origin="SYSTEM_DEFINED",
                    protocol="ICMPV6",
                ),
                policy(
                    "Allow Port Forward RDP", "z-ext", "z-int", origin="SYSTEM_DEFINED"
                ),
                policy("Guests to the printer", "z-guest", "z-int"),
            ]
        ),
    ),
    ("traffic-matching-lists", page([])),
    (
        "wifi/broadcasts",
        page(
            [
                {
                    "name": "Corp",
                    "network": {"networkId": "n-lan"},
                    "securityConfiguration": {"type": "WPA3_PERSONAL"},
                },
                {
                    "name": "Guests",
                    "network": {"networkId": "n-guest"},
                    "securityConfiguration": {"type": "OPEN"},
                },
            ]
        ),
    ),
    ("integration/v1/sites", page([{"id": "s1", "internalReference": "default"}])),
    (
        "stat/device",
        {
            "data": [
                {
                    "type": "udm",
                    "model": "UDMPRO",
                    "version": "5.1.35.1",
                    "name": "GW-1",
                },
                {"type": "usw", "name": "SW-1"},
            ]
        },
    ),
    (
        "rest/portforward",
        {
            "data": [
                {"name": "RDP", "enabled": True, "dst_port": "3389", "src": "any"},
                {"name": "Mail", "enabled": False, "dst_port": "25"},
            ]
        },
    ),
    (
        "rest/setting",
        {
            "data": [
                {
                    "key": "rsyslogd",
                    "enabled": True,
                    "this_controller": False,
                    "ip": "10.0.0.5",
                }
            ]
        },
    ),
    (
        "fw-update.ui.com",
        {
            "_embedded": {
                "firmware": [
                    {"version": "v5.1.34+aa", "created": "2026-10-28T16:55:59Z"},
                    {"version": "v5.1.35+bb", "created": "2026-11-04T20:24:51Z"},
                ]
            }
        },
    ),
]


def test_unifi_writes_the_gateway_inbound_rules_and_wifi(tmp_path: Path) -> None:
    out = run(
        tmp_path,
        "export-unifi.sh",
        UNIFI,
        {"UNIFI_URL": "https://gw.example", "UNIFI_API_KEY": "test-key"},
    )
    file = out / "network-export-unifi.csv"
    got = lines(file)
    tool = "unifi:GW-1"
    # Firmware dated from Ubiquiti's list; management (SSH) open from the internet.
    assert f"device,GW-1,true,2026-11-04,true,false,10.0.0.5,,,,,,,,,,{tool}" in got
    assert f"rule,RDP,,,,,,true,inbound,allow,any,3389,,,,,{tool}" in got
    assert (
        f"rule,Allow SSH to the gateway,,,,,,true,inbound,allow,any,22,,,,,{tool}"
        in got
    )
    assert "Allow Router Advertisements" not in got  # ICMP opens no port
    assert not any(
        "Mail" in x or "Return Traffic" in x or "Port Forward" in x for x in got
    )
    assert f"ssid,,,,,,,,,,,,Corp,wpa3,false,,{tool}" in got
    # A user-defined policy lets guests reach an internal zone: not isolated.
    assert f"ssid,,,,,,,,,,,,Guests,open,true,false,{tool}" in got
    value = summary("network-export", file)
    assert value["rules"] == 2 and value["perimeter_devices"] == 1
    assert value["tool"] == tool.lower()  # revrook keeps tools in lower case


CHECKMK = [
    (
        "domain-types/host/",
        {
            "value": [
                {
                    "extensions": {
                        "name": "SRV-1",
                        "labels": {
                            "cmk/os_family": "windows",
                            "cmk/os_version": "10.0.26100",
                            "cmk/os_name": "Microsoft Windows Server 2025 Standard",
                        },
                    }
                },
                {
                    "extensions": {
                        "name": "PC-1",
                        "labels": {
                            "cmk/os_family": "windows",
                            "cmk/os_version": "10.0.26200",
                            "cmk/os_name": "Microsoft Windows 11 Pro",
                        },
                    }
                },
                {
                    "extensions": {
                        "name": "LNX-1",
                        "labels": {"cmk/os_family": "linux", "cmk/os_version": "24.04"},
                    }
                },
                {"extensions": {"name": "SWITCH-1", "labels": {}}},
            ]
        },
    ),
    (
        "domain-types/service/",
        {
            "value": [
                {
                    "extensions": {
                        "host_name": "SRV-1",
                        "description": "Check_MK",
                        "state": 0,
                        "last_time_ok": 1794578400,
                    }
                },
                {
                    "extensions": {
                        "host_name": "PC-1",
                        "description": "Check_MK",
                        "state": 2,
                        "last_time_ok": 1791253084,
                    }
                },
                {
                    "extensions": {
                        "host_name": "LNX-1",
                        "description": "Check_MK",
                        "state": 0,
                        "last_time_ok": 1794578400,
                    }
                },
                {
                    "extensions": {
                        "host_name": "LNX-1",
                        "description": "APT Updates",
                        "state": 1,
                        "last_time_ok": 1794578400,
                    }
                },
            ]
        },
    ),
]


def test_checkmk_writes_the_agent_hosts(tmp_path: Path) -> None:
    out = run(
        tmp_path,
        "export-checkmk.sh",
        CHECKMK,
        {
            "CHECKMK_URL": "https://mon.example/site",
            "CHECKMK_USER": "reader",
            "CHECKMK_SECRET": "test-secret",
        },
    )
    file = out / "device-inventory-checkmk.csv"
    got = lines(file)
    assert got[1:] == [
        "SRV-1,windows,server,10.0.26100,2026-11-13T14:00:00Z,unknown,,,unknown,,,checkmk",
        "PC-1,windows,workstation,10.0.26200,2026-10-06T02:18:04Z,unknown,,,unknown,,,checkmk",
        "LNX-1,linux,server,24.04,2026-11-13T14:00:00Z,pending,,,unknown,,,checkmk",
    ]
    value = summary("device-inventory", file)
    assert value["devices"] == 3 and value["servers"] == 2


XO = [
    (
        "backup-jobs",
        [
            {
                "id": "j1",
                "name": "Nightly",
                "type": "backup",
                "remotes": {"id": "r1"},
                "settings": {"s1": {"exportRetention": 7}},
                "vms": {
                    "type": "VM",
                    "tags": {
                        "__and": [
                            {"__or": [["BACKUP-X"]]},
                            {"__not": {"__or": [["Continuous Replication"]]}},
                        ]
                    },
                },
            },
            {
                "id": "j2",
                "name": "Paused",
                "type": "backup",
                "remotes": {"id": "r1"},
                "settings": {},
                "vms": {"id": "vm1"},
            },
        ],
    ),
    (
        "schedules",
        [
            {"id": "s1", "jobId": "j1", "cron": "0 5 * * *", "enabled": True},
            {"id": "s2", "jobId": "j2", "cron": "0 5 * * *", "enabled": False},
        ],
    ),
    (
        "backup-logs",
        [
            {
                "jobId": "j1",
                "status": "success",
                "start": 1794376800000,
                "end": 1794378000000,
            },
            {
                "jobId": "j1",
                "status": "failure",
                "start": 1794463200000,
                "end": 1794464400000,
            },
        ],
    ),
    ("backup-repositories", [{"id": "r1", "url": "nfs://192.168.0.163:/backups"}]),
    (
        "vms",
        [
            {"id": "vm1", "name_label": "SRV-1 | Web", "tags": ["BACKUP-X"]},
            {
                "id": "vm2",
                "name_label": "SRV-2 | Copy",
                "tags": ["BACKUP-X", "Continuous Replication"],
            },
            {"id": "vm3", "name_label": "PC-9", "tags": []},
        ],
    ),
]


def test_xo_writes_one_line_per_vm_of_each_scheduled_job(tmp_path: Path) -> None:
    out = run(
        tmp_path,
        "export-xo.sh",
        XO,
        {
            "XO_URL": "https://xo.example",
            "XO_TOKEN": "test-token",
            "XO_NAME_SEPARATOR": " | ",
        },
    )
    file = out / "backup-export-xo.csv"
    got = lines(file)
    # Newest run failed; the success before it is the last success. A paused job and a
    # VM excluded by its tags are not written; the NFS share on a private address is on
    # site and unencrypted.
    assert got[1:] == [
        "SRV-1,Nightly,2026-11-11T06:20:00Z,failed,7,,server,24,false,,false,xo"
    ]
    value = summary("backup-export", file)
    assert value["jobs"] == 1 and value["failed"] == 1


@pytest.mark.parametrize(
    "script", ["export-unifi.sh", "export-checkmk.sh", "export-xo.sh"]
)
def test_the_scripts_only_read(script: str) -> None:
    code = [
        line
        for line in (SCRIPTS / script).read_text(encoding="utf-8").splitlines()
        if "curl " in line and not line.lstrip().startswith("#")
    ]
    assert code
    for line in code:
        for write in ("--data", " -d ", "-F ", "PUT", "DELETE", "PATCH"):
            assert write not in line, (script, line)
        # Checkmk's list endpoints take their query by POST (they change nothing).
        if " -X " in line:
            assert script == "export-checkmk.sh" and " -X POST " in line


# The two scripts that reach a console on the client's own network. Their calls to it
# check its TLS certificate unless the operator turns the checks off by name.
CONSOLES = [
    pytest.param(
        "export-unifi.sh",
        "UNIFI",
        UNIFI,
        {"UNIFI_URL": "https://gw.example", "UNIFI_API_KEY": "test-key"},
        "https://gw.example/",
        id="unifi",
    ),
    pytest.param(
        "export-xo.sh",
        "XO",
        XO,
        {"XO_URL": "https://xo.example", "XO_TOKEN": "test-token"},
        "https://xo.example/",
        id="xo",
    ),
]
# -k alone or bundled with other short options (-fsSk), or --insecure.
INSECURE_ARG = re.compile(r"--insecure|-[A-Za-z]*k[A-Za-z]*")


def turns_tls_off(call: list[str]) -> bool:
    return any(INSECURE_ARG.fullmatch(arg) for arg in call)


def console_calls(tmp: Path, url: str) -> list[list[str]]:
    made = calls(tmp)
    assert made and all(any(a.startswith("http") for a in c) for c in made)
    return [c for c in made if any(a.startswith(url) for a in c)]


@pytest.mark.parametrize("script,prefix,answers,env,url", CONSOLES)
def test_tls_certificates_are_checked_by_default(
    tmp_path: Path, script: str, prefix: str, answers: list, env: dict, url: str
) -> None:
    result = invoke(tmp_path, script, answers, env)
    assert result.returncode == 0, result.stderr
    assert "WARNING" not in result.stderr
    made = calls(tmp_path)
    assert console_calls(tmp_path, url)
    for call in made:
        assert not turns_tls_off(call), call
        assert "--cacert" not in call, call


@pytest.mark.parametrize("script,prefix,answers,env,url", CONSOLES)
def test_a_ca_file_is_passed_to_curl(
    tmp_path: Path, script: str, prefix: str, answers: list, env: dict, url: str
) -> None:
    ca = tmp_path / "console ca.pem"
    ca.write_text("-----BEGIN CERTIFICATE-----\n", encoding="utf-8")
    result = invoke(tmp_path, script, answers, {**env, f"{prefix}_CA": str(ca)})
    assert result.returncode == 0, result.stderr
    assert "WARNING" not in result.stderr
    for call in console_calls(tmp_path, url):
        assert not turns_tls_off(call), call
        at = call.index("--cacert")
        assert call[at + 1] == str(ca), call
    for call in calls(tmp_path):
        assert not turns_tls_off(call), call


OPT_OUT = "{p}_INSECURE=1 to turn the checks off"
# curl exit code, TLS settings, the hint expected ({p}: prefix, {ca}: the CA file).
TLS_HINTS = [
    ("35", "", "Check that {p}_URL is its HTTPS address and port."),
    ("35", "ca", "Check that {p}_URL is its HTTPS address and port."),
    ("35", "insecure", "Check that {p}_URL is its HTTPS address and port."),
    (
        "60",
        "",
        "not trusted (curl exit 60). Set {p}_CA to the CA file (PEM) "
        "that signed it, or " + OPT_OUT + ".",
    ),
    (
        "60",
        "ca",
        "not signed by the CA file '{ca}', or its host name does not match {p}_URL.",
    ),
    ("60", "insecure", "Set {p}_CA to the CA file (PEM) that signed it."),
    (
        "77",
        "",
        "{p}_URL: curl could not load its CA certificates (curl exit 77). "
        "Set {p}_CA to the CA file (PEM)",
    ),
    (
        "77",
        "ca",
        "{p}_CA: curl could not use the CA file '{ca}' (curl exit 77); "
        "a PEM file is expected.",
    ),
]


@pytest.mark.parametrize("code,state,hint", TLS_HINTS)
@pytest.mark.parametrize("script,prefix,answers,env,url", CONSOLES)
def test_a_tls_failure_gets_the_hint_of_its_exit_code_and_settings(
    tmp_path: Path,
    script: str,
    prefix: str,
    answers: list,
    env: dict,
    url: str,
    code: str,
    state: str,
    hint: str,
) -> None:
    ca = tmp_path / "console ca.pem"
    ca.write_text("-----BEGIN CERTIFICATE-----\n", encoding="utf-8")
    settings = {
        "": {},
        "ca": {f"{prefix}_CA": str(ca)},
        "insecure": {f"{prefix}_INSECURE": "1"},
    }
    result = invoke(
        tmp_path, script, answers, {**env, **settings[state], "CURL_EXIT": code}
    )
    assert result.returncode == int(code)
    assert hint.format(p=prefix, ca=ca) in result.stderr, result.stderr
    # The opt-out is offered only for an untrusted certificate with no TLS setting.
    offered = OPT_OUT.format(p=prefix) in result.stderr
    assert offered == (code == "60" and state == ""), result.stderr


@pytest.mark.parametrize("script,prefix,answers,env,url", CONSOLES)
def test_another_curl_failure_gets_no_certificate_hint(
    tmp_path: Path, script: str, prefix: str, answers: list, env: dict, url: str
) -> None:
    result = invoke(tmp_path, script, answers, {**env, "CURL_EXIT": "22"})
    assert result.returncode == 22
    assert "TLS certificate" not in result.stderr


@pytest.mark.parametrize("script,prefix,answers,env,url", CONSOLES)
def test_a_missing_ca_file_stops_the_script(
    tmp_path: Path, script: str, prefix: str, answers: list, env: dict, url: str
) -> None:
    missing = tmp_path / "nowhere.pem"
    result = invoke(tmp_path, script, answers, {**env, f"{prefix}_CA": str(missing)})
    assert result.returncode != 0
    assert f"{prefix}_CA: cannot read the CA file '{missing}'" in result.stderr
    assert calls(tmp_path) == []


@pytest.mark.parametrize("script,prefix,answers,env,url", CONSOLES)
def test_insecure_1_turns_the_checks_off_with_a_warning(
    tmp_path: Path, script: str, prefix: str, answers: list, env: dict, url: str
) -> None:
    result = invoke(tmp_path, script, answers, {**env, f"{prefix}_INSECURE": "1"})
    assert result.returncode == 0, result.stderr
    assert (
        f"WARNING: {prefix}_INSECURE=1: TLS certificate checks are OFF" in result.stderr
    )
    for call in console_calls(tmp_path, url):
        assert "-k" in call, call
    # Ubiquiti's public firmware list is always checked.
    for call in calls(tmp_path):
        if not any(a.startswith(url) for a in call):
            assert not turns_tls_off(call), call


@pytest.mark.parametrize("value", ["0", "true", "yes", "1 "])
@pytest.mark.parametrize("script,prefix,answers,env,url", CONSOLES)
def test_insecure_takes_only_1(
    tmp_path: Path,
    script: str,
    prefix: str,
    answers: list,
    env: dict,
    url: str,
    value: str,
) -> None:
    result = invoke(tmp_path, script, answers, {**env, f"{prefix}_INSECURE": value})
    assert result.returncode != 0
    assert f"{prefix}_INSECURE must be 1" in result.stderr
    assert calls(tmp_path) == []


@pytest.mark.parametrize("script,prefix,answers,env,url", CONSOLES)
def test_a_ca_file_and_insecure_together_are_refused(
    tmp_path: Path, script: str, prefix: str, answers: list, env: dict, url: str
) -> None:
    ca = tmp_path / "ca.pem"
    ca.write_text("-----BEGIN CERTIFICATE-----\n", encoding="utf-8")
    both = {**env, f"{prefix}_CA": str(ca), f"{prefix}_INSECURE": "1"}
    result = invoke(tmp_path, script, answers, both)
    assert result.returncode != 0
    assert f"set {prefix}_CA or {prefix}_INSECURE=1, not both" in result.stderr
    assert calls(tmp_path) == []


TLS_OFF = re.compile(
    r"(?<![\w-])(-k|--insecure|--no-verify-ssl|--no-check-certificate)\b"
)
# On a curl command line, also a short option bundle holding k (curl -fsSk).
CURL_TLS_OFF = re.compile(r"(?<![\w-])-[A-Za-z]*k[A-Za-z]*(?![\w-])")


def tls_off_lines(text: str) -> list[str]:
    """The command lines (continuations joined, comments skipped) that turn TLS off."""
    found = []
    for line in re.sub(r"\\\n", " ", text).splitlines():
        if line.lstrip().startswith("#"):
            continue
        if TLS_OFF.search(line) or (
            re.search(r"\bcurl\b", line) and CURL_TLS_OFF.search(line)
        ):
            found.append(line)
    return found


@pytest.mark.parametrize(
    "line",
    [
        'get() { curl -fsSk -H "X-API-KEY: $KEY" "$URL"; }',
        'curl -k "$URL"',
        'curl -fsS --insecure "$URL"',
        'curl -fsS \\\n  -sk "$URL"',
        'wget --no-check-certificate "$URL"',
    ],
)
def test_the_tls_sweep_flags_tls_checks_turned_off(line: str) -> None:
    assert tls_off_lines(f"#!/usr/bin/env bash\n{line}\n")


def test_the_tls_sweep_passes_checked_curl_calls() -> None:
    text = (
        'curl -fsS -X POST -H "X-API-KEY: $KEY" "${URL%/}/proxy/network/$1"\n'
        "# curl -k is never used here\n"
    )
    assert tls_off_lines(text) == []


def test_no_export_script_turns_tls_checks_off_elsewhere() -> None:
    """TLS checks go off only in the explicit opt-out of the two console scripts."""
    for script in sorted(SCRIPTS.glob("export-*.sh")):
        for line in tls_off_lines(script.read_text(encoding="utf-8")):
            assert script.name in ("export-unifi.sh", "export-xo.sh"), (script, line)
            assert line.strip() == "tls=(-k)", (script, line)
