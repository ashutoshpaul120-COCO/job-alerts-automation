#!/usr/bin/env python3
"""Daily IT support job alerts for Ashutosh Paul.
Searches public job RSS feeds, filters by role + location, saves latest_jobs.md.
Roles: Application Support, Service Desk, System Administrator,
Incident Support/Management, IT Support, Tech Specialist.
Locations: Delhi NCR, Noida, Gurgaon/Gurugram, Remote (India).
"""
import re, sys, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone

ROLES = ["application support", "service desk", "system administrator",
         "system admin", "incident support", "incident management",
         "it support", "tech specialist", "technical support engineer"]
LOCATIONS = ["delhi", "ncr", "noida", "gurgaon", "gurugram", "remote"]
QUERIES = ["Application Support Delhi NCR", "Service Desk Gurgaon",
           "System Administrator Noida", "Incident Management Delhi",
           "IT Support Gurugram"]

def fetch(query):
    url = "https://news.google.com/rss/search?q=" + urllib.request.quote(
        query + " job hiring") + "&hl=en-IN&gl=IN&ceid=IN:en"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=20).read()
        root = ET.fromstring(data)
        return [(i.findtext("title", ""), i.findtext("link", ""),
                 i.findtext("pubDate", "")) for i in root.iter("item")]
    except Exception as e:
        print(f"fetch failed for {query}: {e}", file=sys.stderr)
        return []

def main():
    seen, jobs = set(), []
    for q in QUERIES:
        for title, link, date in fetch(q):
            low = title.lower()
            if link in seen:
                continue
            if any(r in low for r in ROLES) or any(l in low for l in LOCATIONS):
                seen.add(link)
                jobs.append((title, link, date))
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    lines = [f"# Latest IT Support Jobs - {today}", "",
             "Roles: Application Support, Service Desk, System Administrator, "
             "Incident Support/Management, IT Support",
             "Locations: Delhi NCR, Noida, Gurgaon, Remote", ""]
    for title, link, date in jobs[:30]:
        lines.append(f"- [{title}]({link}) ({date})")
    if not jobs:
        lines.append("- No matching jobs found today.")
    open("latest_jobs.md", "w").write("\n".join(lines) + "\n")
    print(f"{len(jobs)} jobs saved to latest_jobs.md")

if __name__ == "__main__":
    main()
