import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime

session = requests.Session()
page = session.get('https://hideoutchicago.com', headers={'User-Agent': 'Mozilla/5.0'})
soup = BeautifulSoup(page.content, 'html.parser')
shows = soup.find_all('div', class_=lambda c: c and 'uui-layout88_item' in c)

all_shows_list = []
seen = set()
current_date = datetime.now().date()

for show in shows:
  link_tag = show.find('a', href=lambda href: href and href.startswith('/shows/'))
  title_tag = show.find('h3')
  month_tag = show.find('div', class_='event-month')
  day_tag = show.find('div', class_='event-day')
  time_tag = show.find('div', class_='event-time-new')

  if not link_tag or not title_tag or not month_tag or not day_tag or not time_tag:
    continue

  artist = title_tag.text.strip()
  link = f"https://hideoutchicago.com{link_tag.get('href')}"

  try:
    month_number = datetime.strptime(month_tag.text.strip(), '%b').month
    day_number = int(day_tag.text.strip())
    parsed_time = datetime.strptime(time_tag.text.strip().upper(), '%I:%M %p').time()
  except ValueError:
    continue

  year = current_date.year + 1 if month_number < current_date.month else current_date.year
  parsed_date = datetime(year, month_number, day_number).date()

  key = (artist, link, parsed_date.isoformat(), str(parsed_time))
  if key in seen:
    continue
  seen.add(key)

  all_shows_list.append({
    'artist': [artist],
    'link': link,
    'date': f"{parsed_date.strftime('%Y-%m-%d')}T{parsed_time}",
    'venue': 'Hideout',
  })

print(json.dumps(all_shows_list, indent=2))
