# Provider audit — 2026-12-08, Europe/Kyiv

Preliminary audit only. No provider is approved for production or redistribution yet. Repository push time is not schedule freshness.

| Candidate | Evidence | Decision |
|---|---|---|
| [chaichuk](https://github.com/chaichuk/UA-power-outages-monitor) | README claims MIT; no SPDX detected; artifacts/last-message.json parsed, date_today/date_tomorrow/regions | Candidate; verify license and upstream dependency per region |
| [OE_OUTAGE_DATA](https://github.com/yaroslav2901/OE_OUTAGE_DATA) | 12 JSON files in data; custom license requires visible repository and feedback chat links; third-party rights excluded | Candidate, conditional on attribution and upstream terms |
| [outage-data-ua](https://github.com/uapowerguardkit/outage-data-ua) | MIT for original materials only; DISCLAIMER excludes upstream rights; four regional JSON files | Candidate for DTEK, verify operator terms |
| [CEK](https://github.com/szheliab/DNIPRO_CEK_PARSER) | out/cek.json parsed; Telegram scraper; no license identified | Hold until rights and official channel verified |
| [ZOE](https://github.com/milkmann/gpv-zoe-zaporizhzhia) | MIT metadata; JSON parsed; README describes official website, Telegram and OE fallback | Candidate; not independent when OE fallback used |
| [fastiuk](https://github.com/fastiuk/ukraine-energy-monitor) | MIT metadata; Python library and source registry described | Reference for official endpoints; verify individually |
| [ua-power-status](https://github.com/lasercat12/ua-power-status) | Metadata describes unofficial regional grid status; no license identified | Not a queue schedule |
| [blackout](https://github.com/RobinCK/blackout) | MIT metadata; integration describes 21 regions | Reference only, not verified data feed |
| [Vinnytsia](https://github.com/vn-progr/gpv-voe-vinnytsia) | Repository metadata accessible; no license identified | Deferred per specification |

## JSON inspection
Five files parsed successfully with JSON.parse during audit. Blob SHAs:
- OE data/Poltavaoblenergo.json: dea4c924b6058fa1c07e30fd4ee3ce62991499ef
- DTEK data/dnipro.json: a962699316ed88ebbd706f65d012890358a468b6
- CEK out/cek.json: 6575ee21458e78d6d34eef92d0593a77032564ef
- ZOE data/Zaporizhzhiaoblenergo.json: e08389bcb5562c44a85a337b700335e3aa4eccd6
- chaichuk artifacts/last-message.json: dc81a2dc55ea4f10608c4921e3b21d7f13675830

DTEK and CEK both use regionId dnipro: operator identity must come from configured source, not regionId. OE contains mfirst/msecond as well as first/second; do not infer their meaning before verification. DTEK has group identifiers beyond 6.2; do not hardcode twelve groups. DTEK lastUpdateStatus and attention must be checked separately from lastUpdated. No raw third-party schedules copied into this repository.

## Next
Build region/operator catalog and synthetic normalization tests while checking official terms, slot semantics, provenance and independence. Production coverage remains zero.

## Additional candidate adapters (Ukraine Energy Monitor)

Reference: https://github.com/fastiuk/ukraine-energy-monitor/blob/main/docs/SOURCES.md . Documentation inspected 2026-12-09; live responses not yet verified by this project. Preserve existing 16 adapters. Prioritize CEK (YASNO region 3, dso 303) and Mykolaiv (off.energy.mk.ua queue/time-series/active JSON), then Kirovohrad (official public Telegram text), Chernivtsi (official HTML, groups 1–12; documented datacenter restrictions), Volyn (dated PNG grid), Sumy (official news PNG, strict recognition). Do not bypass access controls. MIT code license does not establish data redistribution rights. Include all six in private review CSV with source provenance and missing/unverified status until live validation. Future unified API/HTML integration only after manual approval; no production changes.
