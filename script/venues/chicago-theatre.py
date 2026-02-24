import requests
from bs4 import BeautifulSoup
import json
import re
from datetime import datetime

session = requests.Session()
page = session.get('https://www.msg.com/the-chicago-theatre', headers={'User-Agent': 'Mozilla/5.0'})
soup = BeautifulSoup(page.content, 'html.parser')

shows = soup.find_all('div', class_=lambda c: c and 'VenueEventList_venue-event-item' in c)

all_shows_list = []
seen = set()

for show in shows:
  title_tag = show.find('h3')
  date_tag = show.find('h4')
  if not title_tag or not date_tag:
    continue

  artist = title_tag.text.strip()

  link_tag = show.find('a', href=lambda href: href and 'ticketmaster.com' in href)
  if link_tag:
    link = link_tag.get('href')
  else:
    detail_tag = show.find('a', href=lambda href: href and '/events-tickets/' in href)
    if not detail_tag:
      continue
    link = detail_tag.get('href')
    if link.startswith('/'):
      link = f'https://www.msg.com{link}'

  date_text = date_tag.text.strip().replace('\n', ' ')
  match = re.search(r'([A-Za-z]{3},\s+[A-Za-z]{3}\s+\d{1,2},\s+\d{4})\s*-\s*([0-9:]+\s*[AP]M)', date_text)
  if not match:
    continue

  parsed_date = datetime.strptime(match.group(1), '%a, %b %d, %Y')
  parsed_time = datetime.strptime(match.group(2).replace(' ', ''), '%I:%M%p').time()

  iso_date = f"{parsed_date.strftime('%Y-%m-%d')}T{parsed_time}"
  key = (artist, link, iso_date)
  if key in seen:
    continue
  seen.add(key)

  all_shows_list.append({
    'artist': [artist],
    'link': link,
    'date': iso_date,
    'venue': 'Chicago Theatre',
  })

all_shows_json = json.dumps(all_shows_list, indent=2)
print(all_shows_json)
