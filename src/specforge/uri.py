"""Strict local implementation of the JSON Schema ``uri`` format (RFC 3986 syntax)."""

from __future__ import annotations

import ipaddress
import re


_SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
_PERCENT = re.compile(r"%(?![0-9A-Fa-f]{2})")
_BAD_RAW = re.compile(r"[\x00-\x20\x7f<>\"{}|\\^`]")
_UNRESERVED = r"A-Za-z0-9._~\-"
_SUBDELIMS = r"!$&'()*+,;="
_PCHAR = re.compile(rf"^[{_UNRESERVED}{_SUBDELIMS}:@/%-]*$")
_QUERY_FRAGMENT = re.compile(rf"^[{_UNRESERVED}{_SUBDELIMS}:@/%?+-]*$")
_REG_NAME = re.compile(rf"^[{_UNRESERVED}{_SUBDELIMS}%+-]*$")
_IPVFUTURE = re.compile(rf"^v[0-9A-Fa-f]+\.[{_UNRESERVED}{_SUBDELIMS}:]*$")


def is_uri(value: object) -> bool:
    """Return whether *value* is a syntactically valid absolute RFC 3986 URI.

    This intentionally validates syntax only. It performs no DNS, network access,
    scheme allowlisting, or claim that the target is safe or reachable.
    """
    if not isinstance(value, str) or not value.isascii() or _BAD_RAW.search(value) or _PERCENT.search(value):
        return False
    scheme_match = _SCHEME.match(value)
    if not scheme_match:
        return False
    remainder = value[scheme_match.end():]

    before_fragment, separator, fragment = remainder.partition("#")
    if separator and not _QUERY_FRAGMENT.fullmatch(fragment):
        return False
    before_query, query_separator, query = before_fragment.partition("?")
    if query_separator and not _QUERY_FRAGMENT.fullmatch(query):
        return False

    path = before_query
    if path.startswith("//"):
        authority_and_path = path[2:]
        authority, slash, path_part = authority_and_path.partition("/")
        if not _valid_authority(authority):
            return False
        path = "/" + path_part if slash else ""
    if not _PCHAR.fullmatch(path):
        return False
    if path and not (path.startswith("/") or not path.startswith("//")):
        return False
    return True


def _valid_authority(authority: str) -> bool:
    if authority.count("@") > 1:
        return False
    host_port = authority.rsplit("@", 1)[-1]
    if "@" in authority:
        userinfo = authority.rsplit("@", 1)[0]
        if not re.fullmatch(rf"[{_UNRESERVED}{_SUBDELIMS}: %+-]*", userinfo) or " " in userinfo:
            return False
    if host_port.startswith("["):
        end = host_port.find("]")
        if end < 0:
            return False
        literal = host_port[1:end]
        suffix = host_port[end + 1:]
        if suffix and not re.fullmatch(r":\d*", suffix):
            return False
        if _IPVFUTURE.fullmatch(literal):
            return True
        try:
            return isinstance(ipaddress.ip_address(literal), ipaddress.IPv6Address)
        except ValueError:
            return False
    if host_port.count(":") > 1:
        return False
    host, colon, port = host_port.partition(":")
    if colon and not port.isdigit() and port != "":
        return False
    return bool(_REG_NAME.fullmatch(host))
