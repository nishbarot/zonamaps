<div align="center">

# zōna

**What does the new zoning mean for my lot?**

A plain-language 3D zoning map that any town, borough or city can run.

[**See the demo**](https://zonamaps.vercel.app) · [Report a wrong answer](../../issues/new?template=correction.md) · [Data sources](DATA.md)

[![Code: MIT](https://img.shields.io/badge/code-MIT-12585C)](LICENSE)
[![Footprints: ODbL](https://img.shields.io/badge/footprints-ODbL-0E2340)](DATA.md)
![No build tools](https://img.shields.io/badge/install-none-C85400)

<img src="docs/overview.jpg" alt="zōna overview: a 3D map with lots colored by how much a zoning draft changes their height limit, and a side panel saying the typical change is +3 ft">

</div>

## Why this exists

When a town rewrites its zoning, the draft usually runs hundreds of pages across PDFs, use tables and a district map. Most residents only want to know a few things: what changes on my street, can I do the thing I'm planning, and who decides.

zōna starts from those questions, not from the ordinance's structure. It answers in plain words, shows the answer on a map, and cites the section it came from.

## What it does

- **Shows the typical change.** It leads with the change most lots see, for example "+3 ft, about the height of a kitchen counter", and highlights the smaller set of lots that change a lot more.
- **Starts from your life, not the code.** Residents pick "A parent is moving in with me" or "I want to open a café", and zōna turns that into the zoning question underneath it.
- **Answers "Where can I…" with real counts.** For example, "Add a small second home: up to 2,156 lots", split by who says yes.
- **Says who decides.** Every answer is one of four: *Yes* (staff issue a permit), *Yes, after a hearing* (a hearing board or the governing body), *No*, or *Not decided yet*.
- **Looks like your town.** The map sits on an aerial photo with street names, so people find their own block without learning a new kind of map. A plain background with drawn streets and shaded hills is one tap away.
- **Shows a lot as a model.** Every lot in town opens as a small 3D model. On a house lot, tap "Backyard cottage", "Duplex" or "Fourplex" to see what could fit inside the draft's yard lines and height limit, with homes counted as front doors. Other districts offer townhomes, apartment buildings, and downtown buildings with the bonus floors an owner can earn drawn see-through on top. Where the lot's shape or the draft's text gives us too little to draw, the model shows the lot as it is today and says why. The model stands on the real aerial photo of that yard. See [how the lot view works](docs/lot-view.md).
- **Explains any lot.** Search an address or parcel number to see today's and the draft's height limits in stories, what really changes there (uses, lot sizes), what earns incentive height, a summary of the block, and what you could do there.
- **Points to the process.** It gives the draft timeline and how to send a public comment.
- **Works on phones.** The map comes with a bottom sheet you can drag to any height. 

<table>
<tr>
<td width="62%"><img src="docs/where-can-i.jpg" alt="Where can I add a small second home: a lot count, who says yes, and the matching lots highlighted on the map"></td>
<td width="38%"><img src="docs/phone.jpg" alt="zōna on a phone: map on top, overview in a draggable bottom sheet"></td>
</tr>
</table>

<table>
<tr>
<td width="68%"><img src="docs/lot-view.jpg" alt="The lot view on a laptop: a house and an orange backyard cottage inside the dashed frame a new building must stay within, with the answer beside it"></td>
<td width="32%"><img src="docs/lot-view-phone.jpg" alt="The lot view on a phone: a fourplex with four numbered front doors on an empty lot"></td>
</tr>
</table>

<table>
<tr>
<td width="50%"><img src="docs/lot-view-townhomes.jpg" alt="The lot view on a Residence 3 lot: a row of four orange townhomes with numbered front doors, standing on the aerial photo of the lot"></td>
<td width="50%"><img src="docs/lot-view-downtown.jpg" alt="The lot view on a downtown lot: a seven-story building with shops on the ground floor, and two see-through bonus floors on top"></td>
</tr>
</table>

The screenshots and demo use the sample data that ships in `app/data/`: one Pennsylvania borough's second zoning draft from June 2026. See [DATA.md](DATA.md).

## Run it locally

There's nothing to install. It's one HTML page plus a few JSON files, so any static server works.

```sh
git clone https://github.com/nishbarot/zonamaps.git
cd zonamaps/app
python3 -m http.server 8000
# open http://localhost:8000/simple.html
```

The page loads [MapLibre GL JS](https://maplibre.org) 4.7.1 from cdnjs. A copy is also kept in `app/vendor/` in case you need to work offline. The lot view loads [three.js](https://threejs.org) r128 from cdnjs the first time someone opens a lot with a model. Without it, the lot view shows a flat plan.

The background (aerial photos, street names, hill shading) loads from public tile servers named in `app/town.js`. If they are slow or down, the map falls back to plain paper and everything else still works.

## How it works

```
app/
  town.js           everything about one town: names, links, timeline, notes
  simple.tpl.html   the explorer: layout, styles, page logic (edit this)
  build_simple.py   builds simple.html (adds the MapLibre stylesheet to the page above)
  simple.html       the built page that gets served (don't edit by hand)
  lotmath.js        the lot view's geometry: street side, yard lines, what fits
  lot3d.js          draws the lot view in 3D (fetched when a lot opens)
  data/
    parcels.json    lots: shape, today's and draft district, height limits
    rules.json      today's and draft rules per district (uses, heights, parking)
    addresses.json  parcel number -> street address
    buildings.json  building footprints (Microsoft, ODbL)
  vercel.json       serves simple.html at /
tools/
  screenshots.js    Playwright screenshots at laptop, tablet and phone sizes
  check_lots.js     runs the lot math over every lot and prints what it found
  get_footprints.py cuts building footprints for your area from a statewide file
```

- **No framework and no backend.** The page reads `town.js`, fetches four JSON files and draws them with MapLibre. Everything else, including counts, block summaries, answers and the lot view's geometry, is computed in the browser.
- **Colors are tokens.** The palette sits at the top of `simple.tpl.html`. Orange only ever means "changes".
- **Rebuild after you edit:**

  ```sh
  cd app && python3 build_simple.py   # writes simple.html
  ```

## Set it up for your town

1. **Parcels.** Export your county's or town's parcels as GeoJSON polygons into `data/parcels.json`. Each feature needs an `id` (parcel number), `cur` and `draft` district codes, and the height limits `h_cur`, `h_draft` and `h_draft_max` in feet. A lot with no height on file can leave them `null`.
2. **Rules.** In `data/rules.json`, describe each district under `current` and `draft`: a `name`, `ft`, `stories`, and a `use` map whose values are `"P"` (permitted), `"S"` (special exception), `"C"` (conditional use) or `null` (not listed), plus optional `parking`, `incentives`, `changes` and `lot`. `incentives` lists what earns extra stories (`max`, and `options` with `t`, `st` stories, optional `w`, `drop`), plus `pending` changes not yet in the draft text. `changes` holds the plain-language items that matter most for a district, like new uses or lot sizes, each with a citation (`c`). `lot` turns on the full lot view for a district: yard distances, lot width and size, lot cover, height and parking for each kind of building, each with its section. A district without one still gets a plain model of each lot as it is today. [docs/lot-view.md](docs/lot-view.md) shows the block, and `node tools/check_lots.js` tells you how many lots get a model.
3. **Addresses.** Map parcel numbers to site addresses in `data/addresses.json`. Use parcel number and address only. Leave out owner names and sale data.
4. **Footprints (optional).** Run `tools/get_footprints.py` on your state's file from [Microsoft's footprints](https://github.com/microsoft/USBuildingFootprints) and keep the ODbL credit.
5. **Background (optional).** The `basemap` block in `app/town.js` lists the picture under the map. `photo` is a list of aerial photo tile layers, far to near. The USGS imagery layer covers the whole United States to zoom 16, and many states publish sharper photos of their own (the sample uses Pennsylvania's). `lotPhoto` is one picture address for the ground under a lot model. `names` is a set of OpenMapTiles-style vector tiles for streets and street names, and `hills` is elevation tiles for shading. Check each source's terms, and delete the block to keep the plain map.
6. **Town settings.** Everything about the place itself lives in `app/town.js`: its name, who decides (staff, hearing board, council), the draft's name and date, the timeline, the comment email, source links, notes, example places, the help panel and the map credits. Rewrite it for your ordinance and cite your own sections. No rebuild is needed.
7. **Credit your sources** in your own `DATA.md`.

If you set one up, open an issue and tell us about it.

## Contributing

Corrections matter most. If an answer is wrong for a lot, [open a correction](../../issues/new?template=correction.md) with the parcel number and the ordinance section that says otherwise.

Code changes are welcome too. See [CONTRIBUTING.md](CONTRIBUTING.md) for how to run, check and screenshot your change, and for the writing rules every answer follows:

- Verified facts only, and label any guess.
- Never call a draft "official", and never call a traced district map the government's own GIS.
- Use made-up examples ("123 Main Street", "Jane Doe"), never real people or real addresses.

## Limits

- A draft ordinance is **not law** and can change before adoption. The page shows the draft's date.
- District lines traced by hand from a PDF map are approximate, and zōna says so.
- The lot view applies yard distances, lot width, lot size and height in districts that have lot rules (every district with a table of dimensions in the sample data), and only on lots with a simple shape. Other lots get a plain model of the lot as it is today, with the rule in words. It works out which side faces the street from the lot lines. Where the draft sets a front yard by the buildings next door, the model measures the neighbors' outlines and labels the result as an estimate. Where the draft measures from the curb, the model draws from the front lot line, because the data has no curb. Lot cover counts buildings only. Open space, design standards and overlays are not applied.
- The aerial photos are a backdrop. They are a few years old, they load from public servers zōna does not run, and no answer is read from them.
- Everywhere else, setbacks, lot coverage, density and overlays are not applied yet.
- **Nothing here is legal advice.** The local planning and zoning office decides what applies to a lot.

zōna is an independent, nonpartisan project. It is not made by or for any government.

## License and credits

- **Code:** [MIT](LICENSE).
- **Data:** keeps its own terms, listed source by source in [DATA.md](DATA.md). Building footprints are © Microsoft under the ODbL.
- **Map:** [MapLibre GL JS](https://github.com/maplibre/maplibre-gl-js) (BSD-3-Clause).
- **Background:** aerial photos from the USGS and from PEMA through PASDA, streets from [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors through [OpenFreeMap](https://openfreemap.org), terrain from the Mapzen terrain tiles. See [DATA.md](DATA.md).
- **Lot view:** [three.js](https://github.com/mrdoob/three.js) (MIT).

Built by Nish Barot.
