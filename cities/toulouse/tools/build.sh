P=/home/user/bl/bin/python; D=/home/user/w/data_toulouse
$P cities/toulouse/tools/make_story.py /home/user/w/raw_toulouse/osm && $P -m kit build toulouse --data $D > /tmp/tls_build.log 2>&1 || { tail -20 /tmp/tls_build.log; exit 1; }
$P -m kit.regia_check toulouse; $P -m kit.view_gate schedule_toulouse.json $D | tail -3
cp schedule_toulouse.json cities/toulouse/orbit/long/schedule_long.json   # lo schedule che usa il pod
