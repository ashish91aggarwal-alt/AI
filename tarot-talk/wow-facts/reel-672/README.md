# Reel: 672 marks (fact bank idea 14)
337 lit diyas (good marks) and 335 unlit ones (bad marks) on night water. Each unlit one meets a lit one and both go under. Two lit ones stay.
One unbroken shot, made in code. The picture is a pure function of time, so any frame can be rendered again.

- `lamps.cpp`: picture. Build: `g++ -O3 -march=native -ffast-math -fopenmp -o lamps lamps.cpp`
- `tl.txt`: picture times in seconds: rise start, rise end, go down, first pair, last pair, final descent start, end, pull back, end of reel, demo hold start, hold end, up again, "337" glow, "335" cool light, the two join
- `plan.py`: voice line starts, captions (`*gold*` good, `~blue~` bad), sound levels. Writes `edl.json`.
- `full.sh`: full-size picture in 5 s chunks, about an hour on 4 cores; safe to restart
- `edit.py`: the reel-film-editor skill's cutter, plus coloured key words and a soft shade behind captions

New voice: put the nine lines as `g0.wav` to `g8.wav`, correct `ST` in `plan.py`, move the matching times in `tl.txt`, render again.
Music: `assets/audio/.../indian-calm-yaman-D-48s.mp3`. Lake water: freesound.org/s/758708 (CC0), not stored here. Bowl: `sfx-library/real/singing-bowl-hit.wav`.

Silent picture and sound files of the finished version: `/mnt/project-files/reel-672/rebuild/`.
