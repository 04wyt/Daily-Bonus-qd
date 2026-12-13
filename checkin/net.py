# -*- coding: utf-8 -*-
# @File     : net.py
# @Author   : Jckling
# @Time     : 2026/09/20

DEFAULT_HEADERS = {
    "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "accept-language": "zh-CN,zh;q=0.9,en;q=0.8",
    "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36",
}

def open_route(session, url, headers=None, impersonate=None):
    """Pre-flight the route: True when the site answers with an HTTP status below 500.

    Only transport failure and a server error mean "unreachable". A 403 here is
    usually a Cloudflare interstitial on the page being probed, which says
    nothing about the endpoints the module actually uses, so it must not abort
    the whole check-in.
    """
    try:
        r = session.get(
            url,
            headers={**DEFAULT_HEADERS, **(headers or {})},
            timeout=15,
            **({"impersonate": impersonate} if impersonate else {}),
        )
    except Exception:
        return False
    return r.status_code < 500


def filter_cookies(raw, keys):
    """Keep only the cookies a site needs, and report whether any matched.

    Returns ``(header, matched)``. When nothing matches, the original string is
    returned unchanged with ``matched=False``: replacing a formatting mistake
    with an empty header is what turns "cookie pasted slightly wrong" into the
    misleading "No ..._COOKIES set" failure.
    """
    if not raw:
        return "", False

    kept = []
    for pair in raw.split(";"):
        pair = pair.strip()
        if not pair:
            continue
        for key in keys:
            if pair.startswith(f"{key}="):
                kept.append(pair)
                break

    if kept:
        return "; ".join(kept), True
    return raw.strip(), False
