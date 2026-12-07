"""Verify a Service Lobby MCP endpoint without invoking business tools."""

import argparse
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

import requests


ROOT = Path(__file__).resolve().parents[1]
HOSTS = {
    "test": "http://test-service-lobby.ttb.test.ke.com",
    "prod": "http://service-lobby.ke.com",
}
MAX_PAGES = 20
MAX_RESPONSE_BYTES = 4 * 1024 * 1024
TEST_APP_GATEWAY_HOST = "mcp-gateway.ke.com"
TEST_APP_GATEWAY_PREFIX = "/mcp-gateway-70/mcp/"


class VerificationError(Exception):
    """A verification failure whose message contains no credentials."""


def read_token(environment):
    """Prefer an environment override, otherwise use authorized local storage."""
    token = os.environ.get("SERVICE_LOBBY_" + environment.upper() + "_TOKEN")
    if not token:
        credential_file = ROOT / ".local" / "credentials.json"
        try:
            credentials = json.loads(credential_file.read_text(encoding="utf-8"))
            token = credentials[environment]["token"]
        except (OSError, ValueError, KeyError, TypeError):
            raise VerificationError("Missing or invalid local credential for selected environment") from None
    if not isinstance(token, str) or not token.strip():
        raise VerificationError("Empty credential for selected environment")
    token = token.strip()
    if token.startswith("Bearer "):
        token = token[7:]
    if "\r" in token or "\n" in token:
        raise VerificationError("Invalid credential format")
    return token


def rpc(session, url, headers, method, request_id=None, params=None):
    """Send only the protocol operations used by this verifier; never follow redirects."""
    if method not in {"initialize", "notifications/initialized", "tools/list"}:
        raise VerificationError("Unsupported protocol operation")
    body = {"jsonrpc": "2.0", "method": method}
    if request_id is not None:
        body["id"] = request_id
    if params is not None:
        body["params"] = params
    try:
        response = session.post(
            url, headers=headers, json=body, timeout=(10, 25),
            allow_redirects=False, stream=True,
        )
    except requests.RequestException:
        raise VerificationError(method + ": network connection failed") from None
    try:
        if response.status_code not in (200, 202, 204):
            raise VerificationError(method + ": HTTP " + str(response.status_code))
        metadata = {
            "status": response.status_code,
            "session_id": response.headers.get("Mcp-Session-Id"),
        }
        if request_id is None:
            return {}, metadata
        if response.status_code != 200:
            raise VerificationError(method + ": missing JSON-RPC response")
        chunks = []
        size = 0
        is_sse = "text/event-stream" in response.headers.get("Content-Type", "")
        for chunk in response.iter_content(chunk_size=1 if is_sse else 65536):
            if not chunk:
                continue
            size += len(chunk)
            if size > MAX_RESPONSE_BYTES:
                raise VerificationError(method + ": response exceeds limit")
            chunks.append(chunk)
            if is_sse and chunk == b"\n":
                # Decode complete SSE events, including multiline data fields.
                payload = b"".join(chunks).decode("utf-8").replace("\r\n", "\n")
                events = payload.split("\n\n")
                for event in events[:-1]:
                    data = "\n".join(line[5:].lstrip() for line in event.splitlines() if line.startswith("data:"))
                    if data:
                        message = json.loads(data)
                        if isinstance(message, dict) and message.get("id") == request_id:
                            return validate_message(message, request_id, method), metadata
                chunks = [events[-1].encode("utf-8")]
        if is_sse:
            raise VerificationError(method + ": SSE ended without matching response")
        message = json.loads(b"".join(chunks))
        return validate_message(message, request_id, method), metadata
    except requests.RequestException:
        raise VerificationError(method + ": response stream failed") from None
    except (ValueError, UnicodeError):
        raise VerificationError(method + ": invalid response format") from None
    finally:
        response.close()


def validate_message(message, request_id, method):
    if not isinstance(message, dict) or message.get("id") != request_id:
        raise VerificationError(method + ": response ID mismatch")
    if "error" in message:
        # Do not echo remote messages, which might contain request headers.
        raise VerificationError(method + ": JSON-RPC error")
    if not isinstance(message.get("result"), dict):
        raise VerificationError(method + ": missing result")
    return message["result"]


def connection(args):
    """Use the published application's client configuration when supplied."""
    if args.client_config:
        config = json.loads(Path(args.client_config).read_text(encoding="utf-8"))
        servers = config.get("mcpServers", config)
        if not args.server or args.server not in servers:
            raise VerificationError("Select a server present in the client configuration")
        selected = servers[args.server]
        if selected.get("type") != "streamable_http":
            raise VerificationError("Client configuration must use streamable_http")
        url = selected.get("url", "")
        parsed = urlsplit(url)
        allowed = {urlsplit(HOSTS[args.env]).hostname}
        if args.env == "prod":
            allowed.add("mcp-gateway.ke.com")
        # rsi-tool-gateway exports this shared-host gateway for test sources.
        if (args.env == "test" and parsed.hostname == TEST_APP_GATEWAY_HOST
                and parsed.path == TEST_APP_GATEWAY_PREFIX + args.server + "/"):
            allowed.add(TEST_APP_GATEWAY_HOST)
        if (parsed.hostname not in allowed or parsed.scheme not in {"http", "https"}
                or parsed.username or parsed.password or parsed.fragment
                or parsed.query or parsed.port not in (None, 80, 443)):
            raise VerificationError("Client URL does not match the selected environment or allowed host")
        headers = dict(selected.get("headers", {}))
        authorization = next((value for key, value in headers.items()
                              if key.lower() == "authorization"), None)
        if not isinstance(authorization, str) or not authorization.startswith("Bearer "):
            raise VerificationError("Copied client configuration lacks Bearer authorization")
        return url, headers
    if not args.domain or not args.module:
        raise VerificationError("Provide domain/module or a client configuration and server")
    return HOSTS[args.env] + "/mcp/" + args.domain + "/" + args.module, {
        "Authorization": "Bearer " + read_token(args.env),
    }


def verify(args):
    url, headers = connection(args)
    headers.update({
        "Accept": "application/json, text/event-stream",
        "Content-Type": "application/json",
    })
    with requests.Session() as session:
        initialized, metadata = rpc(session, url, headers, "initialize", 1, {
            "protocolVersion": "2024-11-05", "capabilities": {},
            "clientInfo": {"name": "mcp-onboarding-verifier", "version": "1.0"},
        })
        version = initialized.get("protocolVersion")
        if not isinstance(version, str):
            raise VerificationError("initialize: missing protocol version")
        headers["MCP-Protocol-Version"] = version
        if metadata["session_id"]:
            headers["Mcp-Session-Id"] = metadata["session_id"]
        rpc(session, url, headers, "notifications/initialized")
        names, cursor, seen_cursors = [], None, set()
        for page in range(MAX_PAGES):
            result, _ = rpc(session, url, headers, "tools/list", 2 + page,
                            {"cursor": cursor} if cursor else {})
            tools = result.get("tools")
            if not isinstance(tools, list):
                raise VerificationError("tools/list: invalid tool list")
            for tool in tools:
                name = tool.get("name") if isinstance(tool, dict) else None
                if not isinstance(name, str) or not name:
                    raise VerificationError("tools/list: invalid tool name")
                names.append(name)
            cursor = result.get("nextCursor")
            if not cursor:
                break
            if not isinstance(cursor, str) or cursor in seen_cursors:
                raise VerificationError("tools/list: invalid or repeated cursor")
            seen_cursors.add(cursor)
        else:
            raise VerificationError("tools/list: page limit exceeded")
    if len(names) != len(set(names)):
        raise VerificationError("tools/list: duplicate tool names")
    report = {"environment": args.env, "endpoint": url,
              "initialize": "passed", "toolsList": "passed",
              "toolCount": len(names), "toolNames": sorted(names), "businessToolsCalled": False}
    passed = True
    if args.expected_count is not None:
        report["countMatches"] = len(names) == args.expected_count
        passed = passed and report["countMatches"]
    if args.expected_file:
        expected = json.loads(Path(args.expected_file).read_text(encoding="utf-8"))
        if not isinstance(expected, list) or any(not isinstance(x, str) for x in expected):
            raise VerificationError("Expected file must be a JSON array of tool names")
        report["missing"] = sorted(set(expected) - set(names))
        report["unexpected"] = sorted(set(names) - set(expected))
        report["namesMatch"] = set(expected) == set(names)
        passed = passed and report["namesMatch"]
    report["passed"] = passed
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--env", choices=sorted(HOSTS), required=True)
    parser.add_argument("--domain")
    parser.add_argument("--module")
    parser.add_argument("--client-config", help="Published application's client JSON; kept locally")
    parser.add_argument("--server", help="MCP server key within client JSON")
    parser.add_argument("--expected-count", type=int)
    parser.add_argument("--expected-file", help="JSON array of expected tool names")
    args = parser.parse_args()
    if any(value is not None and not re.fullmatch(r"[a-z0-9_-]+", value)
           for value in (args.domain, args.module)):
        parser.error("domain and module must contain only lowercase letters, digits, _ or -")
    try:
        report = verify(args)
    except (VerificationError, OSError, ValueError):
        # VerificationError messages are deliberately credential-free.
        error = sys.exc_info()[1]
        message = str(error) if isinstance(error, VerificationError) else "Local input could not be read"
        report = {"environment": args.env, "passed": False, "error": message}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
