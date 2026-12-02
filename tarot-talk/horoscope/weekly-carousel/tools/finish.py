"""After render: contact sheets, phone-size view, 3:4 cover crops, zips.  python3 tools/finish.py <week_dir> <label>"""
import sys, pathlib, zipfile
from PIL import Image
w = pathlib.Path(sys.argv[1]); label = sys.argv[2] if len(sys.argv) > 2 else w.name
for l in ('en', 'hi'):
    ims = [Image.open(w / l / f'{n:02d}.png').convert('RGB').resize((360, 450), Image.LANCZOS) for n in range(1, 16)]
    S = Image.new('RGB', (5 * 368 + 8, 3 * 458 + 8), '#888')
    for i, im in enumerate(ims): S.paste(im, (8 + (i % 5) * 368, 8 + (i // 5) * 458))
    S.save(w / f'contact_{l}.png')
    Image.open(w / l / '01.png').crop((68, 0, 2092, 2700)).resize((506, 675)).save(w / f'cover_gridcrop_{l}.png')
    name = {'en': 'ENGLISH', 'hi': 'HINDI'}[l]
    with zipfile.ZipFile(w / f'TT_weekly_horoscope_{label}_{name}.zip', 'w', zipfile.ZIP_STORED) as z:
        for n in range(1, 16): z.write(w / l / f'{n:02d}.png', f'{n:02d}.png')
print('done', w)
