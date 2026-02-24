import json
import time
from selenium import webdriver
from selenium.webdriver import FirefoxOptions
from bs4 import BeautifulSoup

URL = 'https://www.livenation.com/venue/KovZpZAF6tIA/soldier-field-events'
VENUE = 'Soldier Field'

options = FirefoxOptions()
options.add_argument('--headless')
browser = webdriver.Firefox(options=options)
browser.implicitly_wait(10)
browser.get(URL)
time.sleep(6)

soup = BeautifulSoup(browser.page_source, 'html.parser')
browser.quit()

all_shows_list = []
seen = set()

for block in soup.find_all('div'):
  date_tag = block.find('time', datetime=True)
  artist_tag = block.find('h3')
  link_tag = block.find('a', href=lambda href: href and 'ticketmaster.com' in href)

  if not date_tag or not artist_tag or not link_tag:
    continue

  artist = artist_tag.text.strip()
  artist = artist.replace(' - Friday Ticket Only', '').replace(' - Sunday Ticket Only', '')
  if '2 Day Ticket' in artist:
    continue

  link = link_tag.get('href')
  date = date_tag.get('datetime')
  key = (artist, link, date)

  if key in seen:
    continue
  seen.add(key)

  all_shows_list.append({
    'artist': [artist],
    'link': link,
    'date': date,
    'venue': VENUE,
  })

print(json.dumps(all_shows_list, indent=2))
