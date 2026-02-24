import fs from 'fs'
import RSS from 'rss'
import { ShowProps } from '~/utils/types'
import { getVenueFiles, getVenueData } from './get-venues'

export default async function generateRssFeed() {
  const siteUrl = process.env.NEXT_PUBLIC_SITE_URL || 'https://chi.show'

  const feedOptions = {
    title: 'chi.show | Upcoming shows in Chicago, IL',
    description:
      'Aggregated concerts and events coming up at local Chicago venues.',
    site_url: siteUrl,
    feed_url: `${siteUrl}/feed.xml`,
  }

  const feed = new RSS(feedOptions)

  // Get all venue files and combine their data
  const venueFiles = getVenueFiles()
  const allShows = venueFiles.reduce<ShowProps[]>((acc, venueFile) => {
    const venueData = getVenueData(venueFile)
    return [...acc, ...venueData]
  }, [])

  allShows.forEach((show: ShowProps) => {
    show.artist &&
      feed.item({
        title: `${show.artist.join(', ')} at ${show.venue}`,
        description: `Get tickets to ${show.artist.join(', ')} at ${
          show.venue
        } on ${new Date(show.date).toLocaleDateString('en-US', {
          weekday: 'long',
          year: 'numeric',
          month: 'long',
          day: 'numeric',
        })}, ${new Date(show.date).toLocaleTimeString('en-US', {
          hour12: true,
          hour: '2-digit',
          minute: '2-digit',
        })}: ${show.link}`,
        url: show.link,
        date: show.date,
      })
  })

  fs.writeFileSync('./public/feed.xml', feed.xml({ indent: true }))
}
