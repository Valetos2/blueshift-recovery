# Blueshift recovery — engineering record and continuation guide

Status: 2026-12-13. Final listening master v8 approved by Valentin "Valet2" Kozin. Do not silently change v8 or conflate restoration with recovery. This document records the case-specific research, including failed assumptions, numerical results, implementation parameters and future work. It is intended for a developer or AI agent without the original chat. The published code is not yet a complete end-to-end pipeline.

## 1. Provenance, objectives and material

Splashdown, A Charming Spell, track 1 of the Capitol Records Blueshift reference CD-R (label date 03/09/99). The owner bought it on eBay in 2014; after about twelve years of seeking a solution, around 150 ripping attempts on dozens of drives were retained. Forty-nine "good" rips were selected for this analysis because they did not have obvious multi-second dropouts. They are NOT necessarily error-free or independent statistical observations. Other rips were retained by the owner; they have not been exhausted as a source of original PCM.

The disc shows recorded marks fading, disappearing and reappearing over multiple turns of the spiral. There are also apparent damage spots in the reflective layer. A jolt during writing causing loss of focus is the owner's hypothesis, not a proven historical cause. See https://youtu.be/0MLJmxTKcqQ and the public case study https://valet2.com/blueshift/. Physical photographs and microscopy are evidence of damage, not direct measurements of bit recovery.

CD-R uses optical marks in a recording layer rather than molded pits of a pressed CD. Optical transitions are detected, channel symbols are decoded (EFM), and interleaving and CIRC error correction recover PCM if possible. When errors exceed correction capability, firmware may conceal, interpolate, hold, mute, repeat, or lose tracking. The input to this project is already decoded PCM, NOT raw EFM, RF eye-pattern data, parity or a CIRC syndrome stream. We cannot reverse arbitrary missing information or prove authenticity merely through agreement. C2 indicators can provide evidence but are drive-dependent; the original logs are retained, not a complete per-sample hardware error trace.

Two separate objectives:
1. Archival recovery: maximize observed, defensible original PCM; preserve uncertainty and provenance. No donor or estimated sample can become an observed original by sounding plausible.
2. Listening restoration: fill gaps and remove audible digital artifacts with minimal alteration of unaffected music. May replace even previously accepted PCM in explicitly recorded local windows. Output is not a verified bit-perfect original.

## 2. Dataset and conventions

- Sample rate 44100 Hz; signed little-endian 16-bit PCM, 2 channels, L/R interleaved.
- Track length 14,701,176 stereo frames = 29,402,352 individual channel values = 333.360 s = 25,002 CD sectors of 588 stereo frames (2352 bytes). Standard 44-byte WAV size 58,804,748 bytes.
- Total channel values across 49 files: 1,440,715,248.
- Frame index is zero-based; intervals [start,end) unless specified. Time = frame / 44100. Do not confuse a stereo frame, a channel value and a CD sector. Use int32/float64 for differences and products to avoid int16 overflow.
- Physical group 0: first HL-DT-ST DVDRAM GH41N, 45 rips (32 track and 13 full-image extracts).
- Group 1: second GH41N, 112 and 113.
- Group 2: TSSTcorp TS-H492C, b and c.
- Image rip IDs: 031,032,033,034,036,038,039,047,053,054,055,056,057. Preserve original IDs and distinguish physical hardware even if model names match. EAC correction for GH41N example +667, TS-H492C +6; those settings were already applied in the WAVs. Do not apply twice.
- Original input hierarchy: each rip in its numbered folder; TS-b/TS-c in ts-h492c with WAV suffix _b/_c. Preserve LOG/CUE alongside source audio. Numbering is chronological within the owner's extraction database, not a contiguous 1–49 index.
- Extract full-image track using exactly 14,701,176 frames from INDEX 01 of track 1 (verify CUE/pregap; start-sector override if necessary). No resampling. Retain the full image.
- Original two donor files: "A Charming Spell - compilation version.flac" and "A Charming Spell - redshift version.flac". Alternate arrangements/mastering; do not assume entire song or instrumentation identical. Donor full lengths 4:59.333 and 4:58.980 respectively. Redshift polarity inverted relative to reference.

The data, donor recordings and album imagery are not licensed by the repository's MIT license. Keep these out of the source repository. Use user-supplied local copies for research and synthetic/licensed signals for public tests.

## 3. Alignment and risk localization (archival v1)

All 49 rips matched exactly outside the conservative analysis windows [87,95) and [140,151) seconds; observed discrepancy clusters were approximately 87.63–94.58 s and 140.99–150.21 s. These bounds are specific to this disc and must be rediscovered for new media. The reference for the case was rip 059. The earlier preliminary 36-rip analysis had 98.6657% full-rip agreement before local alignment and 99.2593% afterwards by the reported preliminary agreement metric; not a recovery percentage.

Global alignment: use exact distinctive PCM sequences in clean regions at multiple positions, not just cross-correlation or file length. In a generic tool detect constant offsets, inserted/deleted frames, missing ranges and repeat blocks. Correlation is a candidate generator; confirm with consecutive exact PCM matches. Avoid silence and periodic ambiguities. A local jump is not a sample-rate error.

Case-specific local corrections, verified with exact four-frame anchors. Mapping is source index = reference index + d. Exclude uncertain timing rather than filling it with votes.

| Rip | Reference start | Reference end exclusive | Action |
|---|---:|---:|---|
| 014 | 6441461 | 6453221 | exclude muted/uncertain |
| 014 | 6453221 | 6582508 | source offset +73 |
| 014 | 6582508 | 6582581 | exclude transition |
| TS-b | 6487986 | 6500334 | exclude muted/uncertain |
| TS-b | 6500334 | 6574376 | source offset +46 |
| TS-b | 6574376 | 6574422 | exclude transition |
| 042 | 6377581 | 6382662 | exclude repeated future block at wrong nominal position |

Rip 042 had later music repeated about 6090 frames earlier. Retain the nominal later copy; auxiliary analysis extracted 98 alternative channel values at the proper later positions (72 class 4, 26 class 3), not used in v1. They are not independent reads and may be useful for subsequent archival study.

### Concealment screening

Operate per channel after timing alignment. An observed value that equals another read is evidence, not proof: drives can output identical concealment and wrong values. Use flags 0=direct candidate, 1=hold, 2=near-linear concealment, 3=invalid timing. Convert to int32. Flag current value if identical to previous value (not the first value of a plateau merely because it repeats later). For interior i, second difference d=2*x[i]-x[i-1]-x[i+1]; flag as 2 when abs(d)<=1 unless already flagged. For runs of abs(d)<=2 of length >=3, flag corresponding interior samples unless already flagged.

Do not apply these tests indiscriminately to clean music. Case risk mask per channel:
- Any nonidentical eligible reading relative to aligned stereo-frame mode within a 17-frame maximum filter (radius 8).
- Common-mode holds of at least three equal values.
- Dense common-mode concealment flags: centered 17-frame moving mean >=3.99/17; combine with common holds and dilate by a 9-frame max filter.
- Clear hold/linear flags outside risk; invalid timing always gets flag 3.
These criteria are heuristics. The same local tests on clean controls (60–68 s and 160–171 s) flagged about 0.180% L and 0.165% R. True DC/quiet passages, slopes and natural repeated samples exist. Do not assert every flagged sample is incorrect.

### Weighted exact-value vote (see tools/recovery_core.py)

At each frame and channel, enumerate unique values among valid-timing rips; keep raw counts, direct counts per physical group, source IDs. Only flag 0 contributes to direct support. For counts a,b,c (groups 0,1,2), score=min(a,8)+b+c+2*(number of groups with nonzero direct support). Saturation prevents 45 reads from one drive overwhelming the others. Score is not a calibrated probability. Winner uses score; ties can choose display candidate by direct count and raw count, but remain disputed. Accept unanimous direct observations, or >=2 direct votes with no score tie and a score lead >=2 when a runner-up exists. If no runner-up, repeated direct candidate is eligible. Class 1 requires >=2 distinct physical devices, not necessarily different models. Outside risk, identical values are class 0. A single observed candidate stays class 3.

Mask format: uint8 shape (14701176,2), interleaved L/R; .npy or raw .u8.
0 = unanimous/direct or clean identical; 1 = accepted across physical drives; 2 = repeated on one physical drive; 3 = disputed/one direct candidate; 4 = no convincing direct candidate. Classes 0–2 are accepted heuristically, not ground truth. Strict WAV uses actual selected observed values for 0–2 and zero for 3–4. Candidate_observed adds observed class-3 candidates, not synthesized audio; class 4 zero. Zero in Strict is a placeholder, not a declaration of silence; mask is essential.

### Quantitative v1 results (from archived Summary.json and README_ru.txt)

| Class | Individual PCM values |
|---|---:|
| 0 | 29,190,433 |
| 1 | 88,257 |
| 2 | 12,286 |
| 3 | 16,557 |
| 4 | 94,819 |

Accepted 29,290,976 (99.6212%); unresolved 111,376 (0.3788%). 86,486 stereo frames have >=1 unresolved channel, 24,890 have both. 34,023 L and 34,100 R unresolved runs; maximum L/R run 92/93 frames (~2.11 ms). 21,087 accepted channel values differ from aligned stereo-frame mode. 67,426 unanimous values were nevertheless rejected (67,231 class 4). This is why majority voting alone fails.

Risk subset 445,320 channel positions: 333,944 accepted. Best individual rip 017 directly supports 315,483 of those; all 49 support 18,461 more accepted values. Group 0 supports 331,413, group 1 318,469, group 2 291,244; overlaps are large. Removing TS-H492C loses direct support for 2,097 accepted values, removing second GH41N 158. These figures measure support for the fixed result, not the result of revoting after removal.

Interesting empirical result: in zone 2, class-4 mask Jaccard overlap L/R = 0.262 without shift and 0.728 when L shifted +144 frames relative to R. Hypothesis: decoder/interleave structure; mechanism unproven. This is a shift of the error masks, NOT the music. Do not shift audio channels by 144. Investigation remains open.

## 4. Gap estimation without alternate masters (v1)

Linear interpolation joins endpoints; PCHIP uses monotonic cubic interpolation with up to 8 known points on each side. AR20 predicts missing oscillations using local autoregressive model and known values on BOTH sides. The actual historical restore_ar.py uses:
- Order p=20 (tested 12,20,32); blocks 512 frames with 128-frame context on either side.
- Training radius 8192 frames, expand fourfold if fewer than 100 fully known p+1 windows. PCHIP fallback if still insufficient.
- At most ~12000 training windows via deterministic stride.
- Solve normal equations with ridge max(trace(X'X)/p * 2e-5,1).
- Construct sparse residual operator H from coefficients [-coef,1] and solve for unknown samples minimizing ||H*x||² with 1e-5 diagonal regularization. Known data fixed in constraints. Clip estimates to 1.25 times local known peak (floor peak 500) and PCM limits. Round to int16. Only change bad positions.
- Validation: reuse real defect masks (eight 4096-frame windows from zone 2 with greatest missing counts) on clean music. Training/control positions 60+3*i seconds, separate holdout 170+4*i. Compare RMSE only on masked values. RNG seed 42 in archived script. Model-selection RMSE PCHIP 2103.96, AR12 1788.37, AR20 1741.14, AR32 1763.31. Separate holdout (25,032 hidden values) PCHIP 1631.51, AR20 1451.79, ~11% reduction. These tests are estimates on known audio, not verification of the actual missing values.

Preserve Strict, mask, Candidate_observed, PCHIP and AR20 separately. Never iterate on a previous synthesized track as if it were the original observations.

## 5. Donor-assisted restoration (v2)

User proposed restoring holes from two alternate recordings, preserving the original longer arrangement. Full-track time stretching proved unnecessary and potentially harmful: local tempo nearly identical despite ~34 s total duration difference. Do not use global WSOLA/phase vocoder merely to equalize total track lengths. Accurate local phase matters more than exact global donor duration.

Measured median correlation in 900–8500 Hz around defects after alignment: Redshift 98.40% zone 1 and 98.58% zone 2; Compilation 42.72% and 47.67%. Redshift requires polarity inversion; residual drift ~0.8–0.9 frame/s, very small. Use piecewise local anchors and fractional-sample mapping; historical method used 32-point sinc interpolation. No appreciable pitch change at this drift. Distinguish donor mapping from exact integer shifts of the CD rips.

The earlier experimental implementation used ten frequency bands with local amplitude/phase corrections, stereo mixing/balance, recalculated about every 186 ms. Low-frequency phase differed even where high-frequency agreement was good; simple EQ/gain not enough. Zone 1 used Redshift, zone 2 a combination of donors. Validate alignment and mapping against nearby accepted target samples; do not train on masked zero placeholders or use donor sections with different instruments. If a local rematch has worse holdout error, reject it. Exact filter-bank and fitting code is not yet in the public repository; this section describes the recorded implementation, not a guarantee of reproducing identical output from text alone.

Key method: predict target PCM from a donor d, estimate the residual e=target-d on accepted observations, use AR20 to reconstruct residual across gaps, then add d back only at missing positions. This is superior to synthesizing the whole waveform when a close donor exists. Preserve all v1 accepted values in v2. Handle clipping explicitly (26 values across 8 small gaps used alternate filling).

Validation with same held-out known values per method:
| Zone | Hidden values | AR20 v1 | Donor + boundary | Donor + AR20 residual |
|---|---:|---:|---:|---:|
| 1 | 2594 | 405.12 | 78.55 | 61.36 |
| 2 | 21896 | 3215.95 | 1346.06 | 1272.15 |

RMSE in 16-bit PCM units; reductions 84.9% and 60.4% from AR20. Not independent proof of target truth. v2 hybrid retained all 29,290,976 previously accepted values and filled 111,376 missing/disputed. Alternative donor-only restorations saved for comparison.

## 6. Boundary audit and click removal (v3–v8)

Listening revealed residual rustling and clicks. Hypothesis confirmed as a useful predictor: some accepted observations have implausibly abrupt impulses not present in the time/phase-matched donor. Another source is discontinuity between a reconstructed gap and adjacent accepted samples. Avoid global de-click/noise reduction: natural transients and treble matter.

Compute fourth difference of residual r=target-donor:
D4[i]=r[i-2]-4*r[i-1]+6*r[i]-4*r[i+1]+r[i+2].
Large response indicates high-frequency curvature, NOT a direct sound level in dB. Compare to local clean-control distribution (including p99.5), donor D4, original confidence flags, distance to gaps and exact raw support. A legitimate drum attack may be sharp in both recordings. A donor with different arrangement may also be unsuitable. Do not assume a fixed threshold generalizes.

v3: within 4 samples of gap boundaries, flagged 1390 formerly accepted values (197 class 0,353 class 1,840 class 2; 196 unanimous). Two variants: Boundary Only (all accepted intact) and Boundary Audit (reconstruct flagged positions as well). Preserve the archival v1 mask; v3 experimental mask separate. Reported false rejects 172/349848 (~0.05%) on artificial clean controls, not true damaged-area FPR. Zone 2 residual-HF metrics L/R: v2 2807/2694, boundary only 2606/2527, audit 1473/1585. Listening was improved but individual clicks remained.

v4 onward: user explicitly accepted local alterations of some formerly accepted samples for listening version. The successful approach smooths the DIFFERENCE from the matched donor, not the music indiscriminately. Given channel z and aligned donor p, compute residual r=z-p; smooth with median_filter(size=5) followed by gaussian_filter1d(sigma=3.0). In historical Strong approach use a raised cosine weight w from 0 to 1 across the boundary fades; replace with round(clip(z+w*(smooth-r))). Keep w=0 outside approved window. Context beyond core is needed for filtering. Use a single channel where appropriate. Code in tools/recovery_core.py illustrates this operation. Preserve all other positions bit-for-bit; compare decoded output to previous version. Store each modified interval and provenance separately, including accepted PCM changes. The processed area can be wider than the isolated click to preserve continuity.

Version history and user evaluation:
- v4: R 90.815–90.951 s, R 143.638–143.762 s, both channels 146.548–146.672 s; 12 ms fades. Tried local donor rematching but it validated worse than retained v3 donor prediction. Strong preferred to ordinary Crossfade.
- 150.6 s (2:30.6) voice irregularity: NOT repaired; all 49 reads identical in 150.25–151.20, last v3 reconstructed value ~150.204. Owner later confirmed same vocal effect on Redshift. Important negative control: don't erase intentional musical detail.
- v5: R 143.839–143.943 s, 12 ms fades, click at 143.908594. 4539 values changed, HF metric 2915→274.
- v6: R 91.052–91.078 s, 5 ms fades, click 91.059909 (7 reads matched). 1096 changes, HF metric 515.49→55.37.
- v7: R 145.445–145.820 s, 12 ms fades, cluster including 145.464,145.671,145.725,145.780. 16512 changes, HF metric 2467.82→116.97. One read value near 145.464 was -1 amid ~-15000 samples.
- v7 audit: 76 candidate groups, 30 high (21 L,9 R; all zone 2), 46 review (24 L/21 R zone 2,1 R zone 1). Strong impulses at 145.964286 L,145.990612 L,144.567120 R,145.201338 L and others. At 144.486372 L suspicious value matched 44/49 reads; even high raw support is not sufficient. Owner confirmed audible L clicks.
- v8: batch repair only 30 high groups, combine nearby windows per channel. Extend each detected cluster by 4 ms on each side; merge cores if separation <=18 ms; 12 ms raised cosine fade outside core. Use ~30 ms filtering context and retained v3 donor prediction for zone starting at 137 s. Do not explicitly target the 46 review groups. 27 windows; overall support span 143.762721–147.688662 s, not one continuous patch. The individual windows are the reproducible repair plan, not just the overall span. See v8_repair_windows.csv in docs if present. Historical per-window sum 50,307 changed values (35,975 accepted under experimental v3 mask); overlapping windows can double-count. Recomputed unique v8 vs v7 decoded differences: 34,004 L + 16,088 R = 50,092; 36,014 of these were accepted under ORIGINAL v1 mask. Across all versions v8 differs from Strict at 65,913 v1-accepted values (29,383 L,36,530 R). Do not use historical per-window sums as a unique count. 
- At 30 candidate centers, median absolute D4 residual 45,755.4→11.1; none remained above 20,000 at the measured centers. This is not a claim that every nearby peak vanished or all moderate candidates were removed. 16 review centers remained above 20,000. Owner listened and approved v8 as sounding clean. Stop further aesthetic modifications unless specifically requested.

Final audio checksums, computed from retained files:
FLAC Restored_v8_auto_strong.flac SHA-256 b68256b10461d3751e3c3f3132eed824616feb240d6eb5a07a66a49f7130d053
Decoded interleaved signed 16-bit little-endian PCM (no WAV header) SHA-256 96a8ef1d37fa0d3cf04013bdcd0f707cfef89e58bf91b10dee04daf7dbb7b91d
44100 Hz stereo, 14,701,176 frames. Keep immutable.

## 7. Atlas and deliverables

Public website is self-hosted at https://valet2.com/blueshift/. The standalone v8 RU/EN build and self-host build were delivered separately to owner. The page has a story, bilingual UI, waveform/sample inspector, group/rip toggles, synchronized A/B audio, channel solo, looping, and full lossless WAV export for 49 rips + 15 presets. Language switching must preserve selected frame, zoom, channel, enabled sources, and playing position. Archival map refers to v1, waveform reconstruction in the original sample inspector is PCHIP, while audio can be selected independently. Do not falsely label later audio as the v1 displayed wave. The group toggle computes loss of support for FIXED accepted values; not revoting. Expose that distinction in UI.

V1 atlas: 140 windows of interest, 264,982 stereo frames. Active risk/invalid mask dilated by 49-frame maximum filter; merge windows with <=256-frame gaps. Atlas_data.json stores IDs, physical groups, per-window start/end, gzip+base64 data. Serialization for each window (little-endian; C-contiguous): v[rip,frame,channel] int16; flags same shape uint8; selected PCM int16 [frame,channel]; class, direct support, diversity, runner-up, raw support, source each uint8 [frame,channel]; PCHIP PCM int16 [frame,channel]. Source 255 = unavailable. Do not confuse display aligned arrays with raw rip audio.

Audio windows [85,97) and [138,153) s: original unaligned rip PCM and listening presets represented separately. Shared base stereo frames packed as little-endian uint32, gzip compressed, per-source XOR deltas gzip compressed. Full-track export reconstructs using shared full base plus selected exact window frames, writes RIFF PCM16 stereo at 44100 Hz. All sources agree outside the audio windows in this case; assert before sharing a base for other discs. Export should retain stereo even if player solo is on unless explicitly requested. Do not derive archival data from playback float buffers or add normalization. Validate byte-for-byte against independently decoded FLAC/WAV.

Self-host archive: index.html + assets/atlas-engine.js + assets/full-base.js + assets/audio/*.js and images. Deferred loading: story first, atlas when opened, selected audio on demand, full base only for export. Modern Web Audio and DecompressionStream required; use local HTTP server for preview. Earlier offline/browser tests verified core viewer and language state; full new architecture browser test was blocked in original environment; full exported PCM reconstructed independently and JS syntax checked. Owner deployed site and approved listening master; do not infer every UI path has automated tests. No server update is required for this documentation.

## 8. Reproducibility and archival inventory

Owner received these files in the original project chat; request the archive from owner if local copies are unavailable. Do not assume /mnt/data survives across chats. The public repository only has the core functions and research documentation at this stage; full v2–v8 build and donor fit scripts and audio are not in GitHub.

- Blueshift_Recovery_v1_analysis.zip: README_ru.txt, recover.py, auxiliary.py, build_atlas.py, restore_ar.py, Summary.json (49 input identities and SHA256), Recovery_mask.npy and .u8, Damage.csv, Rip_stats.csv, Offsets.csv, Rip042_auxiliary_candidates.csv. Contains exact archival v1 code, masks and results. The historical recover.py expects 49 files, this case's folder IDs, standard 44-byte WAV layout, and hardcoded timing windows; adapt for general use rather than blindly executing on other discs.
- Python 3, NumPy, SciPy, Numba; later FLAC I/O used soundfile. For v1: python recover.py <rips> <out>; python auxiliary.py <rips> <out>; python build_atlas.py <out>; python restore_ar.py <rips> <out>. The scripts assume output from prior steps; retain original inputs read-only. Source file checksums in Summary.json are hashes of WAV files including header, not pure PCM.
- Extract_Blueshift_Track01.zip: Python/CMD extractor for full-image WAVs. 
- Historical artifacts: Recovered_strict.flac, Candidate_observed.flac, Restored_listening.flac, Restored_AR20.flac; v2 hybrid and donor variants; v3 Boundary Audit/Only; v4 Local/Strong; v5–v8 Strong. v2 alignment anchors/fine CSVs; v3 Suspect_boundaries.csv; Blueshift_v7_click_candidates.csv; v8 windows.csv. Store original and experimental masks separately. Retain donor predictions (pred_84.npy, pred_137.npy) and historical scripts if still available; essential for exact v2–v8 regeneration. They are not guaranteed to have been retained outside the original working environment.
- Blueshift_Web_v8_selfhost.zip and Blueshift_Atlas_v8_RU_EN.zip: user-facing historical builds. These contain copyrighted PCM, not suitable for indiscriminate public source redistribution. Do not copy Base64 audio to repository.
- Recommended next backup: local versioned manifest of all inputs/outputs, scripts/configs, dependency versions, raw donor predictions, alignment maps, repair windows, test metrics and hashes. Public docs may contain coordinates and aggregate stats, not original recordings.

## 9. Future general-purpose tool roadmap

1. Build a reusable CLI and UI accepting arbitrary WAV/FLAC sets and optional CUE/EAC logs, physical drive IDs, extraction modes, chronological IDs and optional donor tracks. Parse RIFF chunks robustly rather than assume 44-byte headers. Validate sample format; avoid resampling original evidence. Use lossless storage, immutable input hashes, chunked memmaps and configurable memory limits. Support >255 rips by wider counters/source IDs.
2. Auto-discover global offsets using distinctive exact anchors, then piecewise monotone local maps (including skips, repeats, and missing ranges). Record uncertainty per source and every accepted alignment anchor. Test synthetic integer shifts, mute blocks, repeated blocks, offset correction and different source lengths.
3. Include all retained bad rips as potential partial evidence; many-second holes elsewhere do not disqualify a useful local sample. Deduplicate identical reads, discount dependence within drive/cache, track firmware and settings. Investigate drive fatigue by chronology with confounders; not established. Capture C2 if available but validate hardware behavior. If raw optical/CIRC traces ever available, analyze independently rather than treating PCM flags as decoder parity.
4. Improve confidence using sequences, neighboring channels, cross-drive consistency, probabilistic concealment patterns, candidate alternatives and actual holdout calibration. Test the +144 error-mask relation, never force it. Consider local alternative observed sequences instead of voting every sample independently. Retain class 3/4 unknowns rather than silently promoting. Keep per-sample source/provenance; distinguish unobserved, observed uncertain, accepted, donor estimated, synthesized and later altered.
5. For donors, map musical structure first (edits/alternate takes), fractional alignment only where verified, time/phase/gain/filter fitting with held-out observed data and explicit failure modes. If no matching donor, use PCHIP/AR or other constrained estimators. Preserve Strict independent of any restoration; test every change on known/hidden regions and use stereo coherency checks.
6. Detect residual impulse candidates by robust local statistics, not just amplitude, with cross-donor validation and audition. Provide conservative/experimental presets and editable repair intervals. Record click candidates with exact frame, channel, source support, score, chosen action, original/new status. Don't smooth the entire track to minimize an error metric.
7. Make results reproducible: versioned configuration, exact dependency versions, deterministic seeds, per-run reports, unit/integration tests on synthetic signals with known missing truth. Tests must include true sharp transients, exact repeated values, silence, clipping, phase inversion, cache correlation, alignment ambiguity and real donor edits. Report precision/recall, false positive rate, actual ground-truth RMSE where available; distinguish from unverified recovered truth. Assert unchanged PCM outside authorized edits, no unintended clipping, duration unchanged, FLAC/WAV roundtrip equality, correct masks/export and UI state.
8. Keep historical v8 immutable, and use a new version or a separate project for other discs. Prefer generic improvements validated on synthetic data and future recordings; don't retroactively claim more original information just because listening quality improves.

## 10. Credits

Disc, extraction campaign, photographs, project concept, listening evaluation: Valentin "Valet2" Kozin. Computational analysis, programming and drafting assisted by ChatGPT. Music: Splashdown (Adam Buhler, Melissa Kaplan, Kasson Crooker); Capitol Records historical label, master rights reportedly retained by Capitol according to owner, not independently verified. MIT for software and associated original technical documentation only. No rights granted to music, artwork or logos. 
