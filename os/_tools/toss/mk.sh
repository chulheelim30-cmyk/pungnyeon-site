set -e
g=$1; app=$2; src=$3
npx esbuild bridge.js --bundle --minify --format=iife --target=es2019 --outfile=bridge.min.js --log-level=error
npx esbuild bridge.js --bundle --minify --format=iife --target=es2019 --alias:@apps-in-toss/web-framework=./fake_sdk.js --outfile=bridge.fake.js --log-level=error
python3 strip_os.py ../pungnyeon-site/os/$g src_$g
[ "$g" = dessertpung ] && python3 patch_dessert.py src_$g
python3 build.py src_$g $app bridge.fake.js; rm -rf t_$g; cp -r dist t_$g
python3 build.py src_$g $app >/dev/null
npx ait build 2>&1 | tail -4; ls -la *.ait
