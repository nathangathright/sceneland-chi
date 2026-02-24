import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime
import re

session = requests.Session()
page = session.get('https://beatkitchen.com/', headers={'User-Agent': 'Mozilla/5.0'})
soup = BeautifulSoup(page.content, 'html.parser')
shows = soup.find_all('li', class_=lambda c: c and 'seetickets-list-event-container' in c)

def should_skip_artist(artist_text):
  excluded_keywords = ['Extraordinary Popular Delusions', 'Bluegrass Brunch', 'Chicago Underground Comedy', 'CANCELLED', 'Splice Series']
  return any(keyword in artist_text for keyword in excluded_keywords)

def parse_show_time(value):
  raw = value.replace('Show:', '').strip().replace(' ', '').upper()
  for fmt in ('%I:%M%p', '%I%p'):
    try:
      return datetime.strptime(raw, fmt).time()
    except ValueError:
      pass
  return None

def parse_event_date(value, current_date):
  # Handle date ranges like "May 22 - May 23" by taking the first date.
  normalized = value.split('-', 1)[0].strip()

  for fmt in ('%a %b %d', '%b %d'):
    try:
      parsed = datetime.strptime(normalized, fmt).date()
      parsed = parsed.replace(year=current_date.year)
      if parsed.month < current_date.month:
        parsed = parsed.replace(year=current_date.year + 1)
      return parsed
    except ValueError:
      pass

  match = re.search(r'([A-Za-z]{3,9})\\s+(\\d{1,2})', value)
  if match:
    month_number = datetime.strptime(match.group(1)[:3], '%b').month
    day_number = int(match.group(2))
    year = current_date.year + 1 if month_number < current_date.month else current_date.year
    return datetime(year, month_number, day_number).date()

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
  parsed_date = parse_event_date(date_label, current_date)
  if not parsed_date:
    continue

  parsed_time = parse_show_time(time_tag.get_text(' ', strip=True))
  if not parsed_time:
    continue

  all_shows_data = {
    'artist': [artist_text],
    'link': link_tag.get('href'),
    'date': f"{parsed_date.strftime('%Y-%m-%d')}T{parsed_time}",
    'venue': 'Beat Kitchen',
  }

  sold_out = show.find('a', class_='seetickets-buy-btn')
  if sold_out and 'sold out' in sold_out.get_text(' ', strip=True).lower():
    all_shows_data['sold_out'] = True

  if parsed_date < current_date:
    continue

  all_shows_list.append(all_shows_data)

print(json.dumps(all_shows_list, indent=2))
