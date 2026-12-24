# Faini Orbit 1.0 · Phase

[![Faini Orbit — Phase visual identity](docs/artwork/hero.png)](docs/artwork/hero.png)

An angular variable display and interface type family developed from the original Blaster: Riven Orbit lettering. Typeface design and development by Kamil Kerimov / FAINI Tech, with AI-assisted outline development, engineering and verification.

Faini Orbit is intended for titles, game interfaces, technical labels, and expressive short text; it is not an all-purpose body-text family.

## Family

- 2 variable faces: upright and designed italic, each supporting weight 300–700 and width 85–115%.
- 30 named instances across five weights, three widths and two faces.
- 840 encoded characters per face. 1,198 glyphs upright and 1,212 italic.
- Latin (including Azerbaijani, Turkish and Vietnamese), extended Cyrillic, and modern Georgian Mkhedruli and Mtavruli. Language-aware Serbian italic variants.
- Tabular and proportional numerals, contextual fractions, superscripts/subscripts, 44 currency signs and optional Readable IDs (ss04).
- Full desktop TTF and web WOFF2, normal-width weight-only Office alternatives, 10 normal-width static desktop styles, and optional script-specific web subsets.

## Download

[**Download Faini Orbit 1.0.0**](https://github.com/kar1m0vf/faini-orbit/releases/tag/v1.0.0) · Free and open source (OFL 1.1).

Choose the complete pack, variable desktop, static desktop, Office, web WOFF2, or the source archive. The release includes a specimen PDF and SHA-256 checksums.

[![Weight and width](docs/artwork/variation.png)](docs/artwork/variation.png)

[![Multilingual lettering](docs/artwork/multilingual.png)](docs/artwork/multilingual.png)

## Installation

Uninstall earlier previews and choose **one** desktop set:

1. Full variable TTF pair for variable-aware creative applications.
2. TTF pair from `office/` for applications which handle variable weight but not variable width reliably.
3. Ten normal-width TTFs in `static/` if the application requires static fonts.

Do not install multiple sets together: they share the same family and style names. Restart font-caching applications after installation.

## Web

```css
@font-face {
  font-family: "Faini Orbit";
  src: url("FainiOrbit-VF.woff2") format("woff2");
  font-weight: 300 700;
  font-stretch: 85% 115%;
  font-style: normal;
}
@font-face {
  font-family: "Faini Orbit";
  src: url("FainiOrbit-Italic-VF.woff2") format("woff2");
  font-weight: 300 700;
  font-stretch: 85% 115%;
  font-style: italic;
}
.orbit { font-family: "Faini Orbit", sans-serif; font-synthesis: none; }
.readable-ids { font-feature-settings: "ss04" 1; }
```
Use actual language tags, e.g. `lang="sr-Cyrl"`. Native Safari's language-driven Serbian substitution worked in testing, but explicit `locl 0` was ignored. Supply a suitable fallback for unsupported scripts. For multilingual websites the full mixed-script WOFF2 is recommended; script subsets are for deliberate per-script delivery, not a drop-in replacement for mixed text.

## Building from source

Python dependencies in `requirements.txt`. The complete source archive contains all reference inputs and prepared masters. A clean rebuild of all 26 release fonts was verified: every table matches except the head timestamps and checksum adjustment. The nine reference masters in `masters/` preserve the earlier approved drawings. Normal and italic masters are derived deterministically; no proprietary editing software is required.

```sh
python -m pip install -r requirements.txt
python source/build_family.py --reference masters
python source/export_family.py --style both
python source/build_variable_tester.py
python catalog/build_catalog.py
```

The catalog uses a separate editorial font for annotations, and shapes the actual Faini Orbit outlines as vectors.

## Verification and limits

Release 1.0 retains the 0.9 outlines, metrics, variation axes, glyph maps, and OpenType layout. All 26 font binaries were checked for exact equality of unchanged table bytes. Only release metadata, version, checksum, and installable-embedding permissions changed.

The 1.0 full variable pair passed 195 universal FontBakery checks (0 warnings, failures or errors; external name service unavailable). The 0.9 family passed extensive FontBakery, geometry, shaping, browser and application verification, including native Windows and macOS test environments and Figma. These historical application tests were conducted on 0.9, not repeated on the 1.0 metadata update. Native Microsoft Word and physical iPhone Safari have not been verified. The normal-width Office and static alternatives address software that handles multi-axis families imperfectly. Hinting was evaluated but not enabled because it reduced the clarity of some accent marks. Native-reader critique of every supported language has not been completed.

## License

Copyright 2026 Kamil Kerimov (FAINI Tech). Font software, including its font sources and associated build files, is licensed under the SIL Open Font License, Version 1.1. See `OFL.txt`. No Reserved Font Name is declared.

The license covers this standalone type-family project. It does not relicense the Blaster game, portfolio, or any unrelated assets or dependencies. The original font artwork was developed for Blaster; the legacy source and reference masters are retained to make the development provenance reproducible.

Project: https://kamilkerimov.com/
