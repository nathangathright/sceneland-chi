import requests
import json

def get_events_from_sections(sections):
  events = []
  for section in sections or []:
    section_events = section.get('events')
    if isinstance(section_events, list):
      events.extend(section_events)

    items = section.get('items')
    if isinstance(items, list):
      for item in items:
        if isinstance(item, dict) and item.get('type') == 'event' and isinstance(item.get('event'), dict):
          events.append(item['event'])
  return events

response = requests.get(
  'https://api.dice.fm/venue_profiles/2010',
  headers={'User-Agent': 'Mozilla/5.0'},
  params={'all_events': 'true'},
)
response.raise_for_status()
data = response.json()

raw_events = get_events_from_sections(data.get('sections'))

all_shows_list = []
seen_ids = set()

for show in raw_events:
  event_id = show.get('id')
  if event_id and event_id in seen_ids:
    continue
  if event_id:
    seen_ids.add(event_id)

  name = show.get('name')
  date = show.get('dates', {}).get('event_start_date')
  link = show.get('social_links', {}).get('event_share')
  venues = show.get('venues') or []

  if not name or not date or not link or not venues:
    continue

  all_shows_data = {
    'artist': [name.replace(' / ', ', ').replace(' w/ ', ', ')],
    'link': link,
    'date': date.split('-05:00', 1)[0].split('-06:00', 1)[0],
    'venue': venues[0].get('name', 'Sleeping Village'),
  }

  if show.get('status') == 'sold-out':
    all_shows_data['sold_out'] = True

  all_shows_list.append(all_shows_data)

print(json.dumps(all_shows_list, indent=2))
