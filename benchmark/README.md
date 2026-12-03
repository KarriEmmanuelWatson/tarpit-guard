# Benchmark

`eval_corpus.py` checks a dozen hand-picked files. This benchmark asks a harder
question: **does tarpit-guard stay quiet on the real libraries people actually
ship, and does it catch the obfuscators people actually use?**

Run on 3 December 2026, default threshold 55.

## Results

| Normal files (should not flag) | Files | False alarms |
|---|---:|---:|
| Popular JS libraries (minified and full builds) | 56 | 0 |
| Bundler output (esbuild, terser) | 6 | 0 |
| Readable library source | 13 | 0 |
| Crypto / compression libraries | 12 | 0 |
| Python standard library modules | 5 | 0 |
| **Total** | **92** | **0** |

| Obfuscated files (should flag) | Files | Caught |
|---|---:|---:|
| BLA 3.7.0 (stealth, balanced, maximum, bankrupt) | 48 | 48 |
| javascript-obfuscator 4.1.1 (default, low, medium, high presets) | 48 | 48 |
| js-confuser 2.0.0 (low, medium, high presets) | 36 | 36 |
| PyArmor 9.3.1 | 5 | 5 |
| **Total** | **137** | **137** |

## Compared with another detector

[obfuscation-detector](https://www.npmjs.com/package/obfuscation-detector) 3.1.1
is a free, open-source JavaScript obfuscation detector on npm. Both tools ran on
the same 219 JavaScript files (it does not read Python), with default settings.
It names obfuscation types rather than giving a yes/no verdict, so any
detection counts as "flagged".

![Benchmark chart](../assets/benchmark.png)

| | tarpit-guard | obfuscation-detector |
|---|---:|---:|
| BLA caught | 48/48 | 48/48 |
| javascript-obfuscator caught | 48/48 | 48/48 |
| js-confuser caught | 36/36 | 0/36 |
| **All obfuscated caught** | **132/132** | **96/132** |
| **Normal files wrongly flagged** | **0/87** | **47/87** |

The two tools are built for different jobs. obfuscation-detector helps
reverse engineers see *which* techniques a file uses, so reporting patterns in
ordinary bundles is reasonable for it. tarpit-guard answers one question for
an agent, "should I stop reading this?", so a false alarm on React or pdf.js
is a real failure for us. js-beautify's unpacker detectors were also tried:
they only recognise old `eval` packers and caught 0 of the 132 files, so they
are left out of the chart.

### Before this benchmark (v0.2.3)

The same files exposed two real problems in v0.2.3, which are now fixed:

| | v0.2.3 | now |
|---|---:|---:|
| False alarms on the 92 normal files | 19 | 0 |
| js-confuser files caught | 28 / 36 | 36 / 36 |

- **False alarms.** v0.2.3 treated any file with three `fromCharCode` +
  `charCodeAt` pairs as a tarpit. Libraries that handle text, fonts, PDFs, zip
  files or crypto do that all the time: KaTeX, pdf.js, pako, crypto-js, jszip,
  xlsx, jsPDF, lottie-web, markdown-it, mermaid, TinyMCE, video.js and math.js
  were all flagged. Decoder loops now only add to the weighted score.
- **js-confuser.** v0.2.3 had no rule for it and only caught some files by
  accident. js-confuser writes booleans and `undefined` as hex literals
  (`!0x1`, `void 0x0`), which minifiers and people essentially never do. That
  is now the `hex_literal_tricks` marker.

### What the files are

- **Popular JS libraries:** React, React DOM, Vue, lodash, jQuery, Bootstrap,
  Moment, D3, three.js, Chart.js, axios, Underscore, Backbone, AngularJS, RxJS,
  Immutable, Day.js, Handlebars, marked, Leaflet, Socket.IO, Alpine.js, Preact,
  MobX, Redux, Popper, Sortable, GSAP, pdf.js worker, ECharts, KaTeX, DOMPurify,
  htmx, Fuse.js, Luxon, Papa Parse, math.js, markdown-it, Quill, Video.js,
  Hammer.js, anime.js, Swiper, chroma.js, Numeral.js, JSZip, SheetJS (xlsx),
  lottie-web, TinyMCE, jsPDF, Fabric.js and Mermaid, as published on npm.
- **Bundler output:** zod, highlight.js and Redux bundled with esbuild
  `--minify`; crypto-js, marked and axios minified with terser.
- **Crypto / compression:** aes-js, js-sha256, crc-32, pako, TweetNaCl,
  base64-js, punycode, crypto-js and highlight.js core. These are the files most
  likely to look "obfuscated" to a naive detector (hex tables, bit math,
  `fromCharCode`).
- **Obfuscated:** 12 real source files (axios, marked, Underscore, DOMPurify,
  crypto-js core, Backbone, Handlebars, Moment, Fuse.js, Papa Parse, Hammer.js
  and the corpus `sample_src.js`) run through every preset of each obfuscator.
  PyArmor was run on five standard-library modules (its free trial limits file
  size).

## Caveats

- The two fixes above were made while building this benchmark, using these
  files. A second batch of 24 libraries and 42 obfuscated files was then
  checked before the final numbers, but no benchmark proves a heuristic is
  right on code it has never seen.
- Four obfuscators are covered. Others (for example commercial ones like
  Jscrambler) are not.
- tarpit-guard only reads these files as text. It never runs them or tries to
  reverse the obfuscation.

Found a normal file that gets flagged, or an obfuscated one that slips through?
Please [open an issue](https://github.com/ManiraM-1/tarpit-guard/issues) with
the file or a link to it.

## Reproduce it

Needs Node.js with npm, Python 3, and network access to npm and PyPI.

```bash
./benchmark/run.sh
```

It installs pinned versions of every library and obfuscator into
`benchmark/work/` (git-ignored), builds the obfuscated files, and prints the
tables above, then the comparison with obfuscation-detector. js-confuser output changes from run to run, so its exact bytes
differ, but the results should not.
