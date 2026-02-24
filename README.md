# sceneland-chi

Chicago fork of [sceneland](https://github.com/skullface/sceneland), updated to the modern upstream architecture.

This app statically builds a weekly index of upcoming shows from venue-specific JSON files in `src/data/venues`.

## Requirements

- Node.js 18+
- npm 9+
- Python 3.11+ (3.11 recommended for scraper dependency compatibility)

## Setup

```bash
npm install
```

Optional: local Python venv for scraper runs.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

## Development

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

## Data Flow

- Scrapers live in `script/venues/*.py`
- Generated data lives in `src/data/venues/*.json`
- App load path is `src/utils/get-venues.ts` (no merged `allShows.js` file)

## Refresh Venue Data

With your Python environment active (or by passing `PYTHON=/path/to/python`):

```bash
./script/local-fetch
```

The fetch script:
- runs each venue scraper independently
- keeps existing JSON if a scraper fails
- reports success/failure counts
- formats generated venue JSON

## Validation

```bash
npm run lint
npm run build
```

## Automation

GitHub Actions refreshes data via `.github/workflows/fetch-data.yml` on schedule and manual dispatch.

## Contributing

1. Create a branch from `main`
2. Keep changes scoped (data pipeline, UI, metadata, scraper, CI/docs)
3. Run lint/build before opening a PR
4. Include migration notes in the PR description:
   - what changed
   - what did not change
   - exact verification commands run
