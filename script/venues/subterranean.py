import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime

session = requests.Session()
page = session.get('https://subt.net/', headers={'User-Agent': 'Mozilla/5.0'})
soup = BeautifulSoup(page.content, 'html.parser')
shows = soup.find_all('li', class_=lambda c: c and 'seetickets-list-event-container' in c)

def should_skip_artist(artist_text):
  excluded_keywords = ['Draggy', 'Reggae Gold', '606 Open Mic', 'Emo Nite', 'Dance Party', 'Cleva Cyphers', 'Nexus 6']
  return any(keyword in artist_text for keyword in excluded_keywords)

def parse_show_time(value):
  raw = value.replace('Show:', '').strip().replace(' ', '').upper()
  for fmt in ('%I:%M%p', '%I%p'):
    try:
      return datetime.strptime(raw, fmt).time()
    except ValueError:
      pass
  return None

all_shows_list = []
current_date = datetime.now().date()

for show in shows:
  title_tag = show.find('p', class_='event-title')
  date_tag = show.find('p', class_='event-date')
  time_tag = show.find('span', class_='event-time')
  if not title_tag or not date_tag or not time_tag:
    continue

  artist_text = title_tag.get_text(' ', strip=True)
  if should_skip_artist(artist_text):
    continue

  link_tag = title_tag.find('a', href=True) or show.find('a', class_='seetickets-buy-btn', href=True)
  if not link_tag:
    continue

  date_label = date_tag.get_text(' ', strip=True)
  parsed_date = datetime.strptime(f'{date_label} {current_date.year}', '%a %b %d %Y').date()
  if parsed_date.month < current_date.month:
    parsed_date = parsed_date.replace(year=current_date.year + 1)

  parsed_time = parse_show_time(time_tag.get_text(' ', strip=True))
  if not parsed_time:
    continue

  all_shows_data = {
    'artist': [artist_text],
    'link': link_tag.get('href'),
    'date': f"{parsed_date.strftime('%Y-%m-%d')}T{parsed_time}",
    'venue': 'Subterranean',
  }

  sold_out = show.find('a', class_='seetickets-buy-btn')
  if sold_out and 'sold out' in sold_out.get_text(' ', strip=True).lower():
    all_shows_data['sold_out'] = True

  all_shows_list.append(all_shows_data)

print(json.dumps(all_shows_list, indent=2))
