#!/usr/bin/env bash
# Reproduce the tarpit-guard benchmark (see benchmark/README.md).
# Needs: node + npm, python3, and network access to npm and PyPI.
# Everything is written to ./work (git-ignored); nothing outside it is touched.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/.." && pwd)"
W="$HERE/work"
rm -rf "$W"; mkdir -p "$W"; cd "$W"
npm init -y -q >/dev/null

echo "== installing libraries and obfuscators (pinned versions)"
npm i -q --no-audit --no-fund \
  react@18.3.1 react-dom@18.3.1 vue@3.5.13 lodash@4.17.21 jquery@3.7.1 bootstrap@5.3.3 \
  moment@2.30.1 d3@7.9.0 three@0.170.0 chart.js@4.4.7 axios@1.7.9 underscore@1.13.7 \
  backbone@1.6.0 angular@1.8.3 rxjs@7.8.1 immutable@5.0.3 dayjs@1.11.13 handlebars@4.7.8 \
  marked@15.0.4 highlight.js@11.11.1 leaflet@1.9.4 socket.io-client@4.8.1 alpinejs@3.14.8 \
  preact@10.25.4 mobx@6.13.5 redux@5.0.1 zod@3.24.1 @popperjs/core@2.11.8 sortablejs@1.15.6 \
  gsap@3.12.5 pdfjs-dist@4.10.38 echarts@5.6.0 katex@0.16.19 dompurify@3.2.3 crypto-js@4.2.0 \
  htmx.org@2.0.4 fuse.js@7.0.0 luxon@3.5.0 papaparse@5.4.1 mathjs@14.0.1 markdown-it@14.1.0 \
  quill@2.0.3 video.js@8.21.0 hammerjs@2.0.8 animejs@3.2.2 swiper@11.1.15 chroma-js@3.1.2 \
  numeral@2.0.6 jszip@3.10.1 xlsx@0.18.5 lottie-web@5.12.2 tinymce@7.6.0 jspdf@2.5.2 \
  fabric@6.5.4 mermaid@11.4.1 aes-js@3.1.2 js-sha256@0.11.0 crc-32@1.2.2 pako@2.1.0 \
  tweetnacl@1.0.3 base64-js@1.5.1 punycode@2.3.1 \
  javascript-obfuscator@4.1.1 js-confuser@2.0.0 obfuscation-detector@3.1.1 bla-agents@3.7.0 terser@5.37.0 esbuild@0.24.2
python3 -m pip install -q pyarmor==9.3.1

N=node_modules; B=$N/.bin
mkdir -p set/libraries set/bundled set/readable set/crypto set/python set/obfuscated src
cp_to() { dest="$1"; shift; for f in "$@"; do cp "$N/$f" "set/$dest/$(echo "$f" | tr '/' '_' | sed 's/\.c\?mjs$/.js/;s/\.cjs$/.js/')"; done; }

echo "== collecting benign files"
cp_to libraries react/umd/react.production.min.js react-dom/umd/react-dom.production.min.js \
  vue/dist/vue.global.prod.js lodash/lodash.min.js jquery/dist/jquery.min.js \
  bootstrap/dist/js/bootstrap.bundle.min.js moment/min/moment-with-locales.min.js d3/dist/d3.min.js \
  three/build/three.module.min.js chart.js/dist/chart.umd.js axios/dist/axios.min.js \
  underscore/underscore-umd-min.js backbone/backbone-min.js angular/angular.min.js \
  rxjs/dist/bundles/rxjs.umd.min.js immutable/dist/immutable.min.js dayjs/dayjs.min.js \
  handlebars/dist/handlebars.min.js marked/marked.min.js leaflet/dist/leaflet.js \
  socket.io-client/dist/socket.io.min.js alpinejs/dist/cdn.min.js preact/dist/preact.min.js \
  mobx/dist/mobx.umd.production.min.js redux/dist/redux.browser.mjs @popperjs/core/dist/umd/popper.min.js \
  sortablejs/Sortable.min.js gsap/dist/gsap.min.js pdfjs-dist/build/pdf.worker.min.mjs \
  echarts/dist/echarts.min.js katex/dist/katex.min.js dompurify/dist/purify.min.js \
  htmx.org/dist/htmx.min.js fuse.js/dist/fuse.min.js luxon/build/global/luxon.min.js \
  papaparse/papaparse.min.js mathjs/lib/browser/math.js markdown-it/dist/markdown-it.min.js \
  quill/dist/quill.js video.js/dist/video.min.js hammerjs/hammer.min.js animejs/lib/anime.min.js \
  swiper/swiper-bundle.min.js chroma-js/dist/chroma.min.cjs numeral/min/numeral.min.js \
  jszip/dist/jszip.min.js xlsx/dist/xlsx.full.min.js lottie-web/build/player/lottie.min.js \
  tinymce/tinymce.min.js jspdf/dist/jspdf.umd.min.js fabric/dist/index.min.js \
  mermaid/dist/mermaid.min.js jszip/dist/jszip.js xlsx/xlsx.js lottie-web/build/player/lottie.js \
  jspdf/dist/jspdf.umd.js
cp_to readable axios/dist/axios.js marked/lib/marked.umd.js underscore/underscore-umd.js \
  dompurify/dist/purify.js crypto-js/core.js three/build/three.module.js vue/dist/vue.global.js \
  d3/dist/d3.js chart.js/dist/chart.js leaflet/dist/leaflet-src.js handlebars/dist/handlebars.js \
  moment/moment.js rxjs/dist/bundles/rxjs.umd.js
cp_to crypto aes-js/index.js js-sha256/src/sha256.js js-sha256/build/sha256.min.js crc-32/crc32.js \
  pako/dist/pako.min.js pako/dist/pako.js tweetnacl/nacl-fast.min.js tweetnacl/nacl-fast.js \
  base64-js/base64js.min.js punycode/punycode.js crypto-js/crypto-js.js highlight.js/lib/core.js
$B/esbuild $N/zod/lib/index.mjs --bundle --minify --format=iife --global-name=Z --outfile=set/bundled/zod.esbuild.min.js --log-level=error
$B/esbuild $N/highlight.js/lib/index.js --bundle --minify --format=iife --global-name=H --outfile=set/bundled/highlightjs.esbuild.min.js --log-level=error
$B/esbuild $N/redux/dist/redux.mjs --bundle --minify --format=iife --global-name=R --outfile=set/bundled/redux.esbuild.min.js --log-level=error
$B/terser $N/crypto-js/crypto-js.js -c -m -o set/bundled/crypto-js.terser.min.js
$B/terser $N/marked/lib/marked.umd.js -c -m --toplevel -o set/bundled/marked.terser.min.js
$B/terser $N/axios/dist/axios.js -c -m -o set/bundled/axios.terser.min.js
PYLIB="$(python3 -c 'import sysconfig;print(sysconfig.get_paths()["stdlib"])')"
for f in argparse.py typing.py asyncio/base_events.py json/decoder.py dataclasses.py; do cp "$PYLIB/$f" set/python/; done

echo "== generating obfuscated files"
for f in axios/dist/axios.js marked/lib/marked.umd.js underscore/underscore-umd.js dompurify/dist/purify.js \
         crypto-js/core.js backbone/backbone.js handlebars/dist/handlebars.js moment/moment.js \
         fuse.js/dist/fuse.js papaparse/papaparse.js hammerjs/hammer.js; do
  cp "$N/$f" "src/$(basename "$(dirname "$f")")_$(basename "$f")"; done
cp "$REPO/corpus/clean/sample_src.js" src/sample_app.js
for s in src/*.js; do b=$(basename "$s" .js)
  for p in default low-obfuscation medium-obfuscation high-obfuscation; do
    $B/javascript-obfuscator "$s" --output "set/obfuscated/jso-$p--$b.js" --options-preset "$p" >/dev/null; done
  for i in stealth balanced maximum bankrupt; do
    npx bla-agents protect "$s" -o "set/obfuscated/bla-$i--$b.js" --intensity "$i" --seed 42 >/dev/null; done
done
cat > confuse.mjs <<'JS'
import JsConfuser from "js-confuser"; import fs from "fs";
for (const f of fs.readdirSync("src")) { const code = fs.readFileSync("src/" + f, "utf8");
  for (const preset of ["low", "medium", "high"]) {
    const r = await JsConfuser.obfuscate(code, { target: "browser", preset });
    fs.writeFileSync(`set/obfuscated/jsconfuser-${preset}--${f}`, r.code); } }
JS
node confuse.mjs
mkdir -p pysrc && for f in colorsys.py bisect.py shlex.py fnmatch.py textwrap.py; do cp "$PYLIB/$f" pysrc/; done
(cd pysrc && for f in *.py; do pyarmor gen -O "../pyout_$f" "$f" >/dev/null; cp "../pyout_$f/$f" "../set/obfuscated/pyarmor--$f"; done)

echo "== scoring"
PYTHONPATH="$REPO" python3 "$HERE/score.py" "$W/set" || true

echo "== comparing with obfuscation-detector (JavaScript files only)"
PYTHONPATH="$REPO" python3 "$HERE/compare.py" "$W/set"
