# Greenroom

A dark, Spotify-inspired theme for [Rockbox](https://www.rockbox.org) on 320×240 colour players — built and tested on an iPod Classic (`ipod6g`) running Rockbox 4.0, and also valid for the iPod Video (5G/5.5G).

Near-black surfaces, one green accent, big type, album art up front.

![Now Playing screen, playing and paused](screenshots/now-playing.png)

![Main menu, with and without the mini player](screenshots/menu.png)

> Screenshots are pixel-accurate renders made from the theme's own bitmaps, viewport coordinates and Rockbox's bundled fonts (see [`tools/`](tools)), shown at 2×. They are not captures from the device.

## Features

**Now Playing (`greenroom.wps`)**
- Album art (116×116) with a placeholder when a folder has no cover
- "Playing from album", album, title (18 px bold), artist, codec and playlist position; long text scrolls
- Green progress bar with elapsed and remaining time
- Shuffle, previous, play/pause, next and repeat controls — shuffle and repeat turn green with a dot when active, and repeat shows *all*, *one*, *shuffle* and *A–B* modes
- Clock, battery level and charging indicator

**Menus, file browser and playlists (`greenroom.sbs`)**
- Large 27 px bold list title
- Custom-drawn list rows: 28 px tall, 18 px text, a full-width selection bar with green text
- 32 line icons in the theme's own style, grey normally and green when selected

  ![Shuffle and repeat icons](screenshots/shuffle-repeat-icons.png)
- Mini player docked at the bottom while music is playing or paused, with its own progress line; it disappears and gives the list the room back when playback stops

## Requirements

- A 320×240 colour Rockbox target (iPod Classic, iPod Video, and similar)
- Rockbox 4.0 (or a recent development build) — the list skinning uses `%Lb`, `%LT`, `%LI`, `%Lc` and `%Lt`
- The standard Rockbox fonts package (installed by Rockbox Utility). The theme uses `12-Adobe-Helvetica`, `18-Adobe-Helvetica`, and `12`/`18`/`27-Adobe-Helvetica-Bold`

## Install

1. Connect the player in USB mode.
2. Copy the `.rockbox` folder from this repository onto the root of the player, merging it with the existing `.rockbox` folder.
3. Eject and unplug, then on the player go to **Settings → Theme Settings → Browse Theme Files → greenroom**.

To go back, pick your previous theme (for example `cabbiev2`) in the same menu.

## What's inside

```
.rockbox/
├── themes/greenroom.cfg      colours, selector, base font, skin paths
└── wps/
    ├── greenroom.wps         Now Playing screen
    ├── greenroom.sbs         status bar, list title, list rows, mini player
    └── greenroom/            24-bit BMPs: controls, progress bars, battery,
                              list icon strips, mini player parts
screenshots/                  rendered previews used in this README
tools/                        scripts that draw the bitmaps and the previews
```

### Palette

| Role | Colour |
| --- | --- |
| Background | `#121212` |
| Mini player / surfaces | `#282828` |
| Selection | `#2A2A2A` |
| Accent | `#1ED760` |
| Text | `#FFFFFF` |
| Secondary text | `#B3B3B3` |

## Validation

Both skins and the `.cfg` pass `checkwps` built from current Rockbox source for `ipod6g` and `ipodvideo`:

```bash
checkwps.ipod6g -v .rockbox/wps/greenroom.wps .rockbox/wps/greenroom.sbs
checkwps.ipod6g -v .rockbox/themes/greenroom.cfg
```

`checkwps` comes from the Rockbox source tree (`tools/configure --target=ipod6g --type=C`, then `make`).

## Regenerating the artwork

The bitmaps are drawn with Python and Pillow:

```bash
python3 tools/make_bitmaps.py .rockbox/wps/greenroom
python3 tools/make_list_icons.py .rockbox/wps/greenroom
python3 tools/make_transport_icons.py .rockbox/wps/greenroom /tmp/icons-zoom.png
```

The previews need the BDF fonts from a Rockbox source checkout:

```bash
ROCKBOX_FONTS=/path/to/rockbox/fonts python3 tools/preview_menu.py . screenshots/now-playing.png screenshots/menu.png
```

## Known limitations

- List entries that have no icon of their own may show the folder icon (a side effect of how Rockbox numbers list icons).
- The base font is 18 px, so text-heavy screens such as long settings lists show fewer lines than the default theme.
- The USB-connected screen is drawn by Rockbox itself and is not themeable.
- Rockbox has no "liked songs", so there is no heart button.

## License

[MIT](LICENSE). The Rockbox fonts the theme uses are not included here; they come with Rockbox under their own licenses.

## Disclaimer

Greenroom is an independent fan theme inspired by the look of the Spotify app. It is not affiliated with or endorsed by Spotify, and contains no Spotify logos or assets.
