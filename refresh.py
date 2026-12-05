import os, re, json, time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.request import urlopen, Request
from icalendar import Calendar
from zoneinfo import ZoneInfo

now = datetime.now(timezone.utc)
slugs = list(dict.fromkeys(os.environ.get('MEETUP_GROUPS','').split()))
if not slugs: raise SystemExit('Configure MEETUP_GROUPS first.')
if any(not re.fullmatch(r'[A-Za-z0-9_-]+', s) for s in slugs): raise SystemExit('Invalid group identifier.')
events, failures = {}, 0

def as_dt(value, zone):
    if not isinstance(value, datetime): value = datetime.combine(value, datetime.min.time())
    return value.replace(tzinfo=zone) if value.tzinfo is None else value

def online_format(item):
    loc = str(item.get('LOCATION','')).strip().lower()
    title = str(item.get('SUMMARY','')).lower()
    desc = str(item.get('DESCRIPTION','')).lower()
    platform = r'(?:https?://)?(?:[a-z0-9-]+\.)?(?:zoom\.us|meet\.google\.com|teams\.microsoft\.com|webex\.com)(?:[/\s]|$)'
    explicit = r'\b(?:online event|online workshop|online session|online meeting|virtual event|virtual meeting|join (?:us )?online|held online|takes place online|via zoom|on zoom|via google meet|via microsoft teams|online participation|join remotely)\b'
    if re.fullmatch(r'(?:online(?: event)?|virtual(?: event)?|zoom|google meet|microsoft teams|discord|webex)',loc) or re.search(platform,loc) or re.search(r'\b(?:online|virtual)\b', title) or re.search(explicit,desc):
        if re.search(r'\b(?:not online|no online participation|in.person only|not a virtual event|online registration only)\b',title+' '+desc): return 'Unknown'
        return 'Online'
    return 'Unknown'

for slug in slugs:
    try:
        req = Request(f'https://www.meetup.com/{slug}/events/ical/', headers={'User-Agent':'EventScreener/1.0 (calendar reader)'})
        with urlopen(req, timeout=20) as response:
            raw = response.read(4_000_001)
        if len(raw)>4_000_000: raise ValueError('Feed too large')
        cal = Calendar.from_ical(raw)
        group = str(cal.get('X-WR-CALNAME', cal.get('NAME', slug)))
        for item in cal.walk('VEVENT'):
            if str(item.get('STATUS','')).upper()=='CANCELLED' or str(item.get('CLASS','')).upper()!='PUBLIC': continue
            if 'DTSTART' not in item: continue
            start=as_dt(item.decoded('DTSTART'),ZoneInfo('Europe/Amsterdam'))
            end=as_dt(item.decoded('DTEND'),start.tzinfo) if 'DTEND' in item else start
            if end < now or start > now+timedelta(days=30): continue
            url=str(item.get('URL',''))
            if not url.startswith('https://www.meetup.com/'): continue
            key=str(item.get('UID',url))+'|'+start.isoformat()
            if online_format(item) != 'Online': continue
            loc='Online'
            events[key]={'title':str(item.get('SUMMARY','Untitled event')),'group':group,'source':'Meetup','start':start.isoformat(),'end':end.isoformat(),'location':loc,'url':url,'format':'Online'}
    except Exception as exc:
        failures+=1
        print(f'Feed failed: {type(exc).__name__}')
    time.sleep(1)
if failures == len(slugs): raise SystemExit('All feeds failed; not replacing the deployed page.')
Path('site/events.json').write_text(json.dumps({'updated':now.isoformat(),'successful':len(slugs)-failures,'failed':failures,'events':sorted(events.values(),key=lambda e:e['start'])},ensure_ascii=False),encoding='utf-8')
print(f'{len(events)} events; {len(slugs)-failures} feeds succeeded; {failures} failed.')
