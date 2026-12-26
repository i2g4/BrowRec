# gives the tested build (site/stage) to the player's page (site/public)
cd /c/RebornRec/port2018/site && for f in stage/Build/*; do n=$(basename "$f"); cp "$f" "public/Build/$n.new" && mv -f "public/Build/$n.new" "public/Build/$n" || exit 1; done; diff -rq stage/Build public/Build && echo "the player's page now has the tested build"
