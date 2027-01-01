<div align="center">
  <a href="https://aria.5x0.org/"><img src="./Aria%20abstract%20waves%20GitHub%20banner.png" alt="ARIA" width="100%"></a>

  <h1>ARIA · IPTV &amp; FAST</h1>
  <p>A free, community-maintained television channel and playlist directory.</p>
  <p><a href="https://aria.5x0.org/"><strong>Browse on the ARIA website</strong></a> · <a href="https://github.com/aria-tv/aria/issues">Report an issue</a> · <a href="./contributing.md">Contribute</a></p>
</div>

## Explore ARIA

| Service | Description |
|---|---|
| **ARIA IPTV** | Live television channels organized by country or region. Choose the stable or extended playlist. |
| **ARIA FAST** | Free ad-supported streaming channels organized into groups, synchronized from M3U4U. |

ARIA is a **website and playlist directory**, not a standalone streaming application. Open a compatible playlist in your preferred media player or browse the directory on the website.

## Playlists

| Playlist | What it contains | Source |
|---|---|---|
| `aria.m3u` | Official / stable IPTV entries | [View file](./aria.m3u) |
| `aria+.m3u` | Extended IPTV collection, including community and unstable entries | [View file](./aria%2B.m3u) |
| `playlists/fast.m3u` | ARIA FAST collection | [View file](./playlists/fast.m3u) |

Regional IPTV playlists are stored in [stable/](./stable/) and [aria+/](./aria%2B/). Availability varies; an endpoint marked stable is not a guarantee of playback.

## Website features

- Browse separate IPTV and FAST collections in list or grid view.
- Find channels with search, region/group filters, status filters and alphabetical sorting.
- Star channels to keep favorites on the current browser. No account or app installation is needed. Favorites do not sync across devices.
- See playlist source-change dates, successful workflow history and estimated scheduled checks.
- Download playlists, copy stream URLs and report broken entries.

## Automation

| Workflow | Purpose |
|---|---|
| [Generate M3U Playlists](./.github/workflows/generate_playlists.yml) | Builds IPTV playlists from the channel directory. |
| [Check IPTV Streams](./.github/workflows/check-streams.yml) | Daily endpoint checks and playlist regeneration when statuses change. |
| [Sync M3U to Markdown](./.github/workflows/update_playlist.yml) | Synchronizes IPTV source records and playlists on its configured triggers. |
| [ARIA FAST – Playlist Sync](./.github/workflows/update-fast.yml) | Refreshes the FAST playlist from M3U4U every six hours; manual runs are also available. |

View recent jobs in [GitHub Actions](https://github.com/aria-tv/aria/actions). Scheduled jobs can be delayed. Endpoint checks do not guarantee that a channel plays.

## Contributing

Read [contributing.md](./contributing.md) before submitting changes. Use [GitHub Issues](https://github.com/aria-tv/aria/issues) to report broken entries, suggest channels or request corrections. Submit only sources that permit redistribution; never add private credentials, tokens or subscription-only sources.

## Credits and license

ARIA is maintained by the ARIA team and community contributors. Thank you to everyone who contributes channel metadata, code and fixes, including [VlastikYoutubeKo](https://github.com/VlastikYoutubeKo) for earlier tooling contributions.

See [LICENSE](./LICENSE) for the repository's license. Channel names, logos and programming remain the property of their respective owners; inclusion in a playlist does not imply ownership or affiliation.
