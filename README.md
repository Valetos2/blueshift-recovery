# Blueshift Recovery

**A twelve-year journey to restore a unique version of Splashdown's “A Charming Spell” from a physically damaged 1999 Capitol Records reference CD-R.**

- [Interactive atlas and recovery story (RU / EN)](https://valet2.com/blueshift/)
- [Microscope video](https://youtu.be/0MLJmxTKcqQ)

The disc was acquired on eBay in 2014. Around 150 ripping attempts across dozens of optical drives were retained. Forty-nine “good” rips without obvious dropouts, produced by three physical drives, were selected for sample-level analysis. Two alternate masters were used to reconstruct unresolved gaps. The final listening restoration is v8, approved by the disc owner in December 2026.

## Method

1. Align repeated readings globally and correct local timing discontinuities.
2. Compare left and right PCM values independently, accounting for repeated drive-specific concealment and independent hardware.
3. Preserve observed candidate values and uncertainty in an archival confidence mask.
4. Align and adapt alternate masters to fill missing audio.
5. Detect and locally repair impulse-like residuals, using short crossfades.
6. Retain the archival reconstruction independently of the final listening version.

The track contains 14,701,176 stereo frames at 44,100 Hz and 16 bits per channel; 49 rips contain 1,440,715,248 individual channel values. Agreement across reads is evidence, not proof of authenticity. Donor reconstruction is not a bit-perfect recovery of the original.

## Credits and licensing

Research, disc extraction, photography, project concept and listening evaluation: **Valentin "Valet2" Kozin**. Computational analysis and software development with assistance from ChatGPT.

Music and performance: Splashdown (Adam Buhler, Melissa Kaplan, Kasson Crooker). Original reference CD label: Capitol Records. According to the disc owner, Capitol Records retains the master recording rights; this has not been independently verified.

The MIT license applies only to original software and its associated technical documentation contributed to this repository. It does **not** license the music, masters, original rips, reconstructed recordings, encoded audio payloads, third-party artwork or logos. These remain subject to their respective rights holders. No audio redistribution permission is granted.

The website is hosted separately on valet2.com. This repository is intended for code and technical documentation, not the copyrighted audio dataset.

## Source status

[`tools/recovery_core.py`](tools/recovery_core.py) contains the v1 sample voting and concealment-detection core and the v8-style local residual repair function. It is an initial source release, not yet a complete end-to-end reconstruction pipeline. The donor alignment and full historical build scripts are not included in this repository at this stage.

Python dependencies: NumPy, SciPy, Numba.

## Engineering handover

- [Detailed research and implementation record](docs/RECOVERY_RESEARCH.md) — algorithms, numerical parameters, experiments, negative results, provenance, v1–v8 history, checksums and roadmap.
- [Exact v8 repair windows](docs/v8_repair_windows.csv) — zero-based frame intervals in processing order.
- [Maintainer and AI-agent instructions](AGENTS.md) — read before extending the project.
