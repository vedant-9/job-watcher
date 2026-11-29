"""Eightfold career sites, newer public search API (/api/pcsx/search). Used by Citi.

Config keys: host (e.g. citi.eightfold.ai), domain (e.g. citi.com), search, locations (list of cities,
one search each), max_pages (pages of 10 per city, default 4).
Some Eightfold sites block the older /api/apply/v2/jobs address (see eightfold.py) but answer this one.
"""
import time
import urllib.parse

from .common import http_json, strip_html


def fetch(c):
    host, domain = c["host"], c["domain"]
    q = urllib.parse.quote(c.get("search", "software engineer"))
    out, seen = [], set()
    for city in c.get("locations", ["India"]):
        loc, start = urllib.parse.quote(city), 0
        for _ in range(c.get("max_pages", 4)):
            d = http_json(f"https://{host}/api/pcsx/search?domain={domain}&query={q}&location={loc}"
                          f"&start={start}&sort_by=relevance")
            data = d.get("data") or {}
            pos = data.get("positions") or []
            if not pos:
                break
            for j in pos:
                jid = str(j.get("id"))
                if jid in seen:
                    continue
                seen.add(jid)
                locs = j.get("standardizedLocations") or j.get("locations") or []
                out.append({"id": jid, "title": j.get("name", ""),
                            "location": " ; ".join(x for x in locs if x),
                            "url": f"https://{host}{j.get('positionUrl') or '/careers/job/' + jid}"})
            start += len(pos)
            if start >= (data.get("count") or 0):
                break
    return out


def detail(c, job):
    d = http_json(f"https://{c['host']}/api/pcsx/position_details?position_id={job['id']}"
                  f"&domain={c['domain']}&hl=en")
    return strip_html((d.get("data") or {}).get("jobDescription", "")), None
