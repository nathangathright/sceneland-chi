#!/usr/bin/env node
const fs = require('fs')
const path = require('path')

const metadataPath = path.join(
  process.cwd(),
  'src',
  'data',
  'venue-metadata.json',
)

const allowedGeoTags = new Set([
  'loop',
  'northside',
  'westside',
  'southside',
  'suburbs',
  'other',
])

const metadata = JSON.parse(fs.readFileSync(metadataPath, 'utf8'))

const errors = []

for (const [venue, tags] of Object.entries(metadata)) {
  if (!Array.isArray(tags) || tags.length === 0) {
    errors.push(`${venue}: missing tag array`)
    continue
  }

  const firstTag = tags[0]
  if (!firstTag || typeof firstTag !== 'object') {
    errors.push(`${venue}: first tag is not an object`)
    continue
  }

  const geo = firstTag.geo
  if (!allowedGeoTags.has(geo)) {
    errors.push(`${venue}: invalid geo tag '${geo}'`)
  }
}

if (JSON.stringify(metadata).includes('"downtown"')) {
  errors.push("deprecated geo key 'downtown' found in venue metadata")
}

if (errors.length > 0) {
  console.error('Venue metadata validation failed:')
  for (const err of errors) {
    console.error(`- ${err}`)
  }
  process.exit(1)
}

console.log('Venue metadata validation passed')
