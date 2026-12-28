#!/usr/bin/env python3
"""Regenerate the Event JSON-LD block in index.html from the Upcoming shows list.

Run after editing shows:  python3 scripts/gen_event_schema.py

Rules: only <li class="show"> items inside the first <ul class="shows"> count.
Entries titled "Private Event" or with a TBA date are skipped (Google only wants
public events). Times are read from "5:00 PM to 7:00 PM" style text when present.
"""
import json, re, sys
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
TZ = ZoneInfo("America/Los_Angeles")
START, END = "<!-- events-jsonld:start -->", "<!-- events-jsonld:end -->"
BAND = {"@type": "MusicGroup", "name": "Toby and the Reno Grass", "url": "https://tobyandtherenograss.com/"}

def strip(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).replace("&middot;", "·").replace("&amp;", "&").strip()

def parse_show(li):
    title = strip(re.search(r'class="show-title">(.*?)</h4>', li, re.S).group(1))
    meta_html = re.search(r'class="show-meta">(.*?)</p>', li, re.S).group(1)
    meta = strip(meta_html)
    date = re.search(r"([A-Z][a-z]+ \d{1,2}, \d{4})", meta)
    if not date or title.lower() == "private event":
        return None
    day = datetime.strptime(date.group(1), "%B %d, %Y")
    times = re.search(r"(\d{1,2}:\d{2} [AP]M)(?: to (\d{1,2}:\d{2} [AP]M))?", meta)
    def at(t):
        return datetime.combine(day.date(), datetime.strptime(t, "%I:%M %p").time(), TZ).isoformat()
    place = re.search(r"([A-Za-z .']+), ([A-Z]{2})\s*$", meta)
    locality, region = (place.group(1).strip(), place.group(2)) if place else ("Reno", "NV")
    note = re.search(r'class="show-note">(.*?)</p>', li, re.S)
    ev = {
        "@context": "https://schema.org", "@type": "MusicEvent",
        "name": f"Toby and the Reno Grass at {title}",
        "startDate": at(times.group(1)) if times else day.date().isoformat(),
        "eventStatus": "https://schema.org/EventScheduled",
        "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
        "location": {"@type": "Place", "name": title,
                     "address": {"@type": "PostalAddress", "addressLocality": locality, "addressRegion": region, "addressCountry": "US"}},
        "performer": BAND, "organizer": BAND,
        "image": "https://tobyandtherenograss.com/static/images/hero-brown.jpg",
    }
    if times and times.group(2):
        ev["endDate"] = at(times.group(2))
    desc = (f"Live bluegrass from Toby and the Reno Grass at {title} in {locality}, {region}: "
            "guitar, banjo, mandolin, fiddle and upright bass, tight harmonies and hot picking.")
    if note:
        desc += " " + strip(note.group(1))
    ev["description"] = desc
    tickets = re.search(r'<a class="btn btn-small" href="([^"]+)"', li)
    free = bool(note and "free" in note.group(1).lower())
    if tickets:
        ev["offers"] = {"@type": "Offer", "url": tickets.group(1), "availability": "https://schema.org/InStock",
                        "validFrom": datetime.now(TZ).date().isoformat()}
    elif free:
        ev["isAccessibleForFree"] = True
        ev["offers"] = {"@type": "Offer", "price": "0", "priceCurrency": "USD",
                        "url": "https://tobyandtherenograss.com/#shows", "availability": "https://schema.org/InStock",
                        "validFrom": datetime.now(TZ).date().isoformat()}
    return ev

def main():
    html = INDEX.read_text()
    upcoming = re.search(r'<ul class="shows">(.*?)</ul>', html, re.S).group(1)
    upcoming = re.sub(r"<!--.*?-->", "", upcoming, flags=re.S)          # drop the commented example
    events = [e for e in (parse_show(li) for li in re.findall(r'<li class="show">.*?</li>', upcoming, re.S)) if e]
    block = START + "\n" + ("".join(
        '  <script type="application/ld+json">\n' + json.dumps(e, indent=2, ensure_ascii=False) + "\n  </script>\n" for e in events)
    ) + "  " + END
    if START not in html:
        sys.exit("markers missing in index.html")
    new = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: block, html, flags=re.S)
    INDEX.write_text(new)
    print(f"wrote {len(events)} event(s):", ", ".join(e["name"] for e in events))

if __name__ == "__main__":
    main()
