# Music module data pipeline

Source files and scripts behind Aletheia's Music section (Other -> Music -> LDS
Music). See the plan this was built from for the full design:
`C:\Users\david\.claude\plans\lexical-splashing-flask.md` (if it still exists).

## The three scripts, in the order you'd normally run them

1. **`xlsx-to-txt.py`** -- converts the reference spreadsheet ("LDS Hymnbook
   and Songbook History Running List.xlsx") into this folder's `english.txt`,
   `guide-languages.txt`, `other-languages.txt` and `open-items.txt`. Re-run
   this whenever the spreadsheet itself changes (new rows, corrected dates,
   etc.), then re-run `build-music.js`.

2. **`../build-music.js`** (one level up, in `packs/music/`) -- reads those
   four `.txt` files plus `history-essay.txt`, and writes
   `packs/music/music-index.json`, the shared metadata-only pack that drives
   every subpage list and the History of LDS Music page. It also updates
   `packs/manifest.json`. Run this after any change to the source `.txt`
   files, the essay, or after ingesting a new collection (step 3 flips that
   collection's `hasPack` to `true`).

3. **`ingest-collection.py`** -- turns one hymnbook/songbook's own scan (a
   PDF) into its own downloadable pack, `packs/music/<collection-id>.json`,
   with each song's page(s) embedded as base64 JPEGs. Usage:

   ```
   python ingest-collection.py <collection-id> <path-to-scan.pdf>
   ```

   Find `<collection-id>` by looking up the collection's `id` field in
   `music-index.json` (or in Aletheia itself: LDS Music -> the right
   subpage -> the collection -> its id isn't shown on screen, but its title
   is, so search `music-index.json` for that title).

   **First run**: if there's no song map yet for this collection, the script
   writes a *stub* to `song-maps/<collection-id>.txt` -- one row per PDF
   page, title blank -- and stops. Open that file and fill in each song's
   real title, tune (if the page notes one; otherwise leave the placeholder
   dash), and its actual start/end page in the PDF (a song can span more
   than one page; several songs can share a page only if you split them into
   separate start/end ranges within it -- the script doesn't handle two
   songs on literally the same page differently, flag it if that comes up
   and we'll extend the format).

   Song map format, one song per line, pipe-delimited:
   ```
   number|title|tune|startPage|endPage
   ```
   `tune` is optional -- leave it as `\u2014` (an em dash) if the book doesn't
   note one.

   **Second run** (same command, now that the song map is filled in):
   renders every page the map references, writes the collection's pack, and
   updates `packs/manifest.json`. Run `build-music.js` afterward so
   `music-index.json` picks up the new `hasPack: true`.

## Where things end up

- `packs/music/music-index.json` -- the one shared pack every subpage list
  reads from. No images.
- `packs/music/<collection-id>.json` -- one pack per ingested collection,
  containing that edition's own songs and page images. Only created once
  you've supplied and ingested that collection's scan.
- `packs/manifest.json` -- the shared manifest every pack (not just Music's)
  is listed in; both `build-music.js` and `ingest-collection.py` update it.

## Still ahead (not built yet)

- The Index of Songs (cross-referencing the same song across collections,
  languages and editions) -- needs real song-level data from more than one
  ingested collection before it's worth building for real.
- MIDI playback -- deliberately deferred; see the plan for the sourcing
  research already done.
- Other Mormon Movement collections: no scans are coming for these, so that
  subpage stays metadata-only (history/notes, no sheet music) indefinitely.
