# San Francisco: correzioni del Long (solo 12 tratti, 3834 fotogrammi)

## Pod NUOVO (A40)
```
cd /workspace && { [ -d city3d ] || git clone -q https://github.com/doctail/city3d; } && cd city3d && git fetch -q origin yb/sanfrancisco && git show origin/yb/sanfrancisco:cities/sanfrancisco/delivery/go_fix.sh > /workspace/go_fix.sh && bash /workspace/go_fix.sh
```
Fine: scaricare out/sanfrancisco_fix.tar, poi Terminate.

## PC (cmd, nella cartella con sanfrancisco_full.mp4 e il tar; esce sanfrancisco_full_fix.mp4)
```
tar -xf sanfrancisco_fix.tar && ffmpeg -y -i sanfrancisco_full.mp4 -i fix_01.mp4 -i fix_02.mp4 -i fix_03.mp4 -i fix_04.mp4 -i fix_05.mp4 -i fix_06.mp4 -i fix_07.mp4 -i fix_08.mp4 -i fix_09.mp4 -i fix_10.mp4 -i fix_11.mp4 -i fix_12.mp4 -filter_complex "[1:v]setpts=PTS-STARTPTS+132/24/TB[c1];[2:v]setpts=PTS-STARTPTS+498/24/TB[c2];[3:v]setpts=PTS-STARTPTS+858/24/TB[c3];[4:v]setpts=PTS-STARTPTS+1464/24/TB[c4];[5:v]setpts=PTS-STARTPTS+2220/24/TB[c5];[6:v]setpts=PTS-STARTPTS+2700/24/TB[c6];[7:v]setpts=PTS-STARTPTS+3396/24/TB[c7];[8:v]setpts=PTS-STARTPTS+5028/24/TB[c8];[9:v]setpts=PTS-STARTPTS+6384/24/TB[c9];[10:v]setpts=PTS-STARTPTS+7020/24/TB[c10];[11:v]setpts=PTS-STARTPTS+8088/24/TB[c11];[12:v]setpts=PTS-STARTPTS+8712/24/TB[c12];[0:v][c1]overlay=eof_action=pass[v1];[v1][c2]overlay=eof_action=pass[v2];[v2][c3]overlay=eof_action=pass[v3];[v3][c4]overlay=eof_action=pass[v4];[v4][c5]overlay=eof_action=pass[v5];[v5][c6]overlay=eof_action=pass[v6];[v6][c7]overlay=eof_action=pass[v7];[v7][c8]overlay=eof_action=pass[v8];[v8][c9]overlay=eof_action=pass[v9];[v9][c10]overlay=eof_action=pass[v10];[v10][c11]overlay=eof_action=pass[v11];[v11][c12]overlay=eof_action=pass[v12]" -map "[v12]" -map 0:a? -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a copy sanfrancisco_full_fix.mp4
```
