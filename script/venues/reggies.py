import requests
from bs4 import BeautifulSoup 
import json
import re

url_base = 'https://www.reggieslive.com/page/'
url_pages = [1, 2, 3, 4]

all_shows_list = []

def normalize_artist_name(name):
  cleaned = re.sub(r'\s+', ' ', name.strip())
  letters = [ch for ch in cleaned if ch.isalpha()]
  if not letters:
    return cleaned

  upper_ratio = sum(1 for ch in letters if ch.isupper()) / len(letters)
  if upper_ratio >= 0.9:
    # Convert mostly-uppercase strings to title case while preserving separators.
    return cleaned.title()
  return cleaned
 
for url_page in url_pages:
  url_concat = url_base + str(url_page)
  session = requests.Session()
  page = session.get(url_concat, headers={'User-Agent': 'Mozilla/5.0'})
  soup = BeautifulSoup(page.content, 'html.parser')
  calendar = soup.find('div', id='middle')
  shows = calendar.find_all('article', class_='show')

  for show in shows:
    all_shows_data = {}
    link = show.find('a', class_='expandshow')
    primary_title = (link.get('title') or '').strip() if link else ''

    artists_elements = show.find('hgroup').find_all(class_='band-title')
    artists_list = []
    excluded_keywords = ['Open Mic', 'SOX SUNDAYS', 'Tabletop Fleapit', 'Bingo with Tyler', 'UNDERGROUND WONDER', 'Underground Wonder', 'WRESTLING', 'MR. BLOTTO', 'MICHAEL JOHNSON', 'MICHAEL ROBINSON', 'TAILGATE PARTY', 'ART SHOW']
    for artist in artists_elements:
      artist_text = artist.text.strip()
      if any(keyword in artist_text for keyword in excluded_keywords):
        continue
      normalized_artist = normalize_artist_name(artist_text.replace(' / ', ', '))
      artists_list.append(normalized_artist)
    if primary_title:
      if artists_list:
        artists_list[0] = primary_title
      else:
        artists_list = [primary_title]
    if artists_list:
        all_shows_data['artist'] = artists_list

    date = show.find('time')
    all_shows_data['date'] = date.get('datetime')
    all_shows_data['link'] = link.get('href')
    all_shows_data['venue'] = 'Reggie’s'
    all_shows_list.append(all_shows_data)

all_shows_json = json.dumps(all_shows_list, indent=2)
print(all_shows_json)
