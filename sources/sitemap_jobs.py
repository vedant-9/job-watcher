"""Radancy/TalentBrew career sites that publish a public job sitemap (e.g. schwabjobs.com).

The site's robots.txt advertises sitemap-jobs.xml, so reading it is allowed. Each job URL looks like
    https://www.schwabjobs.com/job/<city>/<title-slug>/<org-id>/<job-id>
so title and city come from the URL, and the job page is fetched only for roles that pass the filters
(to read the experience line). /search-jobs/ is disallowed by robots.txt and is never touched.

Config: {"name": "...", "ats": "sitemap_jobs", "host": "www.schwabjobs.com",
         "cities": ["hyderabad", "bengaluru", "pune", "mumbai"], "country": "India"}
"""
import re
from .common import http_text, strip_html

_JOB = re.compile(r"<loc>\s*(https?://[^<\s]+?/job/([a-z0-9\-]+)/([a-z0-9\-%]+)/(\d+)/(\d+))\s*</loc>", re.I)
_ALIASES = {"bangalore": "bengaluru", "bengaluru": "bengaluru"}


def fetch(c):
    host = c["host"]
    cities = {_ALIASES.get(x.lower(), x.lower()) for x in c.get("cities", [])}
    xml = http_text(f"https://{host}/sitemap-jobs.xml")
    out, seen, total = [], set(), 0
    for url, city, slug, _org, jid in _JOB.findall(xml):
        total += 1
        if _ALIASES.get(city.lower(), city.lower()) not in cities or jid in seen:
            continue
        seen.add(jid)
        title = re.sub(r"\s+", " ", slug.replace("-dot-", " .").replace("-", " ")).strip()
        out.append({"id": jid, "title": title,
                    "location": f"{city.replace('-', ' ').title()}, {c.get('country', 'India')}", "url": url})
    if total == 0:
        raise RuntimeError("sitemap-jobs.xml listed 0 job URLs (layout changed?)")
    return out


def detail(c, job):
    html = http_text(job["url"])
    return strip_html(html), None
