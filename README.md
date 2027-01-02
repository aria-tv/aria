<div align="center">
  <a href="https://aria.5x0.org/"><img src="./Aria%20abstract%20waves%20GitHub%20banner.png" alt="ARIA" width="100%"></a>

  <h1>ARIA · IPTV &amp; VOD</h1>
  <p>A community-maintained live television and on-demand playlist directory.</p>
  <p><a href="https://aria.5x0.org/"><strong>Browse on the ARIA website</strong></a> · <a href="https://github.com/aria-tv/aria/issues">Report an issue</a> · <a href="./contributing.md">Contribute</a></p>
</div>

## Explore ARIA

| Service | Description |
|---|---|
| **ARIA IPTV** | Live television channels organized by country or region. Choose the stable or extended playlist. |
| **ARIA VOD (On Demand)** | On-demand titles organized into groups, synchronized from M3U4U. |

ARIA is a **website and playlist directory**, not a standalone streaming application. Open a compatible playlist in your preferred media player or browse the directory on the website.

## Playlists

| Playlist | What it contains | Source |
|---|---|---|
| `aria.m3u` | Official / stable IPTV entries | [View file](./aria.m3u) |
| `aria+.m3u` | Extended IPTV collection, including community and unstable entries | [View file](./aria%2B.m3u) |
| `playlists/fast.m3u` | ARIA On Demand collection (legacy filename retained) | [View file](./playlists/fast.m3u) |

Regional IPTV playlists are stored in [stable/](./stable/) and [aria+/](./aria%2B/). Availability varies; an endpoint marked stable is not a guarantee of playback.

## Playlist statistics

<!-- ARIA-STATS:START -->
| Collection | Listed entries | Regions / groups |
|---|---:|---:|
| IPTV — combined unique listings | 2,097 | 87 |
| IPTV — official, not marked offline | 340 | 51 |
| IPTV — extended playlist | 2,097 | 87 |
| VOD — on-demand listings | 134 | 6 |
<!-- ARIA-STATS:END -->

Counts describe listed entries from the repository, not verified playback or individual movie/series counts. They are updated by GitHub Actions every six hours and can also be refreshed manually.

## Website features

- Browse separate IPTV and VOD collections in list or grid view.
- Find channels and titles with search, region/group filters, status filters and alphabetical sorting.
- Star entries to keep favorites on the current browser. No account or app installation is needed. Favorites do not sync across devices.
- See playlist source-change dates, successful workflow history and estimated scheduled checks.
- View the latest IPTV health-check and VOD sync results in the service-status panel.
- Download playlists, copy stream URLs and report broken entries.

## Automation

The VOD service uses the existing `playlists/fast.m3u` path, `update-fast.yml` workflow and `M3U4U_FAST_URL` secret for backward compatibility. The workflow is displayed as **ARIA VOD - Playlist Sync**.

| Workflow | Purpose |
|---|---|
| [Generate M3U Playlists](./.github/workflows/generate_playlists.yml) | Builds IPTV playlists from the channel directory. |
| [Check IPTV Streams](./.github/workflows/check-streams.yml) | Daily endpoint checks and playlist regeneration when statuses change. |
| [Sync M3U to Markdown](./.github/workflows/update_playlist.yml) | Synchronizes IPTV source records and playlists on its configured triggers. |
| [ARIA VOD – Playlist Sync](./.github/workflows/update-fast.yml) | Refreshes the VOD playlist from M3U4U every six hours; manual runs are also available. |
| [Update Playlist Statistics](./.github/workflows/update-stats.yml) | Refreshes the README counts from the published playlist files every six hours, or on demand. |

View recent jobs in [GitHub Actions](https://github.com/aria-tv/aria/actions). Scheduled jobs can be delayed. Endpoint checks do not guarantee that a channel plays.

## Contributing

Read [contributing.md](./contributing.md) before submitting changes. Use [GitHub Issues](https://github.com/aria-tv/aria/issues) to report broken entries, suggest authorized channels or titles, or request corrections. Submit only sources that permit redistribution; never add private credentials, tokens or subscription-only sources.

## Credits and license

ARIA is maintained by the ARIA team and community contributors. Thank you to everyone who contributes channel metadata, code and fixes, including [VlastikYoutubeKo](https://github.com/VlastikYoutubeKo) for earlier tooling contributions.

See [LICENSE](./LICENSE) for the repository's license. Channel names, logos and programming remain the property of their respective owners; inclusion in a playlist does not imply ownership or affiliation.
