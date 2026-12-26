set -e
npx esbuild bridge_adv.js --bundle --minify --format=iife --target=es2019 --outfile=bridge.min.js --log-level=error
npx esbuild bridge_adv.js --bundle --minify --format=iife --target=es2019 --alias:@apps-in-toss/web-framework=./fake_sdk_adv.js --outfile=bridge.fake.js --log-level=error
python3 patch_adventure.py ${1:-../pung-apps/pungadventure/www} src_adv
python3 build.py src_adv pungadventure bridge.fake.js; rm -rf t_adv; cp -r dist t_adv
python3 build.py src_adv pungadventure >/dev/null
