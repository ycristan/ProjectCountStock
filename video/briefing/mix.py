# Audio for the briefing: narration placed at its scene times (from index.html) over Yuri's music
# (assets/music/source.mp3, "Efficiency Briefing"), looped with a crossfade for the whole video,
# lowered under the voice (ducking) and faded out at the end. Then muxed with the silent render.
# Run: python3 -I mix.py renders/silent.mp4 renders/briefing.mp4 [index.html]
import re, subprocess, sys, json
silent, out = sys.argv[1], sys.argv[2]
doc = open(sys.argv[3] if len(sys.argv) > 3 else 'index.html').read()
total = float(re.search(r'id="root"[^>]*data-duration="([\d.]+)"', doc).group(1))
vos = re.findall(r'<audio id="[^"]+" src="([^"]+)" data-start="([\d.]+)"', doc)

music_len = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'assets/music/source.mp3']))
XF = 4.0                                  # crossfade between loops, seconds
loops = 1
while loops * (music_len - XF) + XF < total + 2: loops += 1

args = ['ffmpeg', '-loglevel', 'error', '-y', '-i', silent]
for _ in range(loops): args += ['-i', 'assets/music/source.mp3']
for src, _ in vos: args += ['-i', src]
f = []
# music: chain of crossfaded loops (the track ends in near silence, so trim its last half second)
prev = '[1:a]atrim=0:%.3f,asetpts=N/SR/TB[m0]' % (music_len - 0.5)
f.append(prev)
for k in range(1, loops):
    f.append('[%d:a]atrim=0:%.3f,asetpts=N/SR/TB[r%d]' % (k + 1, music_len - 0.5, k))
    f.append('[m%d][r%d]acrossfade=d=%s:c1=tri:c2=tri[m%d]' % (k - 1, k, XF, k))
f.append('[m%d]atrim=0:%.3f,volume=0.35,afade=t=in:d=1.5,afade=t=out:st=%.3f:d=4,aformat=sample_rates=48000:channel_layouts=stereo[mus]' % (loops - 1, total, total - 4))
# voice: each scene at its start
labels = []
for i, (src, start) in enumerate(vos):
    idx = loops + 1 + i
    ms = int(float(start) * 1000)
    f.append('[%d:a]aresample=48000,aformat=channel_layouts=stereo,adelay=%d|%d[v%d]' % (idx, ms, ms, i)); labels.append('[v%d]' % i)
f.append('%samix=inputs=%d:normalize=0,apad=whole_dur=%.3f,atrim=0:%.3f[vo]' % (''.join(labels), len(labels), total, total))
f.append('[vo]asplit=2[vo1][vo2]')
f.append('[mus][vo1]sidechaincompress=threshold=0.02:ratio=8:attack=40:release=600:makeup=1[duck]')
f.append('[vo2][duck]amix=inputs=2:normalize=0,alimiter=limit=0.95[aout]')
args += ['-filter_complex', ';'.join(f), '-map', '0:v', '-map', '[aout]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]
subprocess.run(args, check=True)
print('mixed', out, round(total, 1), 's,', loops, 'music loops,', len(vos), 'voice clips')
