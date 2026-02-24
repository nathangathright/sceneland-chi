import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime

session = requests.Session()
page = session.get('https://rosemont.com/theatre/event-calendar/', headers={'User-Agent': 'Mozilla/5.0'})
soup = BeautifulSoup(page.content, 'html.parser')
shows = soup.find_all('article', class_=lambda c: c and 'bde-loop-item' in c)

all_shows_list = []
seen = set()

for show in shows:
  date_tag = show.find('div', class_=lambda c: c and 'bde-code-block' in c and '308-117' in c)
  time_tag = show.find(['h2', 'h3', 'h4', 'h5'], class_=lambda c: c and 'bde-heading' in c and '308-109' in c)
  artist_tag = show.find(['h2', 'h3', 'h4', 'h5'], class_=lambda c: c and 'bde-heading' in c and '308-110' in c)

  if not date_tag or not artist_tag or not time_tag:
    continue

  links = show.find_all('a', href=True)
  ticket_link = next((a.get('href') for a in links if 'ticketmaster.com' in a.get('href', '')), None)
  detail_link = next((a.get('href') for a in links if '/theatre/event/' in a.get('href', '')), None)
  link = ticket_link or detail_link
  if not link:
    continue

  date_text = date_tag.get_text(' ', strip=True)
  time_text = time_tag.get_text(' ', strip=True)

  try:
    parsed_date = datetime.strptime(date_text, '%A, %B %d, %Y')
    parsed_time = datetime.strptime(time_text.replace(' ', '').upper(), '%I:%M%p').time()
  except ValueError:
    continue

  artist = artist_tag.get_text(' ', strip=True)
  iso_date = f"{parsed_date.strftime('%Y-%m-%d')}T{parsed_time}"
  key = (artist, link, iso_date)
  if key in seen:
    continue
  seen.add(key)

  all_shows_list.append({
    'artist': [artist],
    'link': link,
    'date': iso_date,
    'venue': 'Rosemont Theatre',
  })

print(json.dumps(all_shows_list, indent=2))
