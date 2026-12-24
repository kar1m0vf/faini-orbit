# Faini Orbit 1.1 · Phase

[![Faini Orbit — Phase visual identity](docs/artwork/hero.png)](docs/artwork/hero.png)

An angular variable display and interface type family developed from the original Blaster: Riven Orbit lettering. Typeface design and development by Kamil Kerimov / FAINI Tech, with AI-assisted outline development, engineering and verification.

Faini Orbit is intended for titles, game interfaces, technical labels, and expressive short text; it is not an all-purpose body-text family.

## Family

- 2 variable faces: upright and designed italic, each supporting weight 300–700 and width 85–115%.
- 30 named instances across five weights, three widths and two faces.
- 860 encoded characters per full face. The release manifest lists exact glyph counts and features for each binary.
- Latin (including Azerbaijani, Turkish and Vietnamese), extended Cyrillic, and modern Georgian Mkhedruli and Mtavruli. Language-aware Serbian italic variants.
- Tabular and proportional numerals, contextual fractions, superscripts/subscripts, 44 currency signs and optional Readable IDs (ss04).
- Full desktop TTF and web WOFF2, normal-width weight-only Office alternatives, 10 normal-width static desktop styles, and optional script-specific web subsets.

## What's new in 1.1

- 20 additional encoded characters per full face, including Welsh W accents, spacing accents, punctuation, and dotted circle.
- Refined combining-mark and language-specific handling; the standalone release retains tabular figures by default, optional proportional figures, readable IDs, and partial small caps.
- Losslessly optimized full WOFF2 fonts; optional script-specific subsets and limited EN/RU UI subsets for fixed copy.

[**Try the live type lab and glyph index**](https://fonts.kamilkerimov.com/)

## Download

[**Download Faini Orbit 1.1.0**](https://github.com/kar1m0vf/faini-orbit/releases/tag/v1.1.0) · Free and open source (OFL 1.1).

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

The [1.1.0 source archive](https://github.com/kar1m0vf/faini-orbit/releases/download/v1.1.0/Faini-Orbit-1.1.0-Sources.zip) contains the 18 editable UFOZ masters, designspaces, build scripts, prior standalone reference fonts, assembly scripts, provenance, and reproducible instructions in `BUILD.md`. It is separate from the legacy 1.0 source tree retained here for development history. The [1.0.0 tag](https://github.com/kar1m0vf/faini-orbit/tree/v1.0.0) remains available. The standalone project is not an accepted Google Fonts catalog family.

## Verification and limits

The 1.1 full pair and release variants passed independent font, layout, static-metric, shaping and archive verification. All 30 named instances and the full 860-character repertoire were checked. WOFF2 optimization retained kerning and variation behavior. See the release notes for the test scope. Native Word, physical iPhone Safari, and native application acceptance of the new 1.1 build have not been exhaustively verified. Earlier Windows, macOS and Figma checks were on the preserved 0.9 rendering tables, not this 1.1 build.

## License

Copyright 2026 Kamil Kerimov (FAINI Tech). Font software, including its font sources and associated build files, is licensed under the SIL Open Font License, Version 1.1. See `OFL.txt`. No Reserved Font Name is declared.

The license covers this standalone type-family project. It does not relicense the Blaster game, portfolio, or any unrelated assets or dependencies. The original font artwork was developed for Blaster; the legacy source and reference masters are retained to make the development provenance reproducible.

Project: https://fonts.kamilkerimov.com/ · Portfolio: https://kamilkerimov.com/
