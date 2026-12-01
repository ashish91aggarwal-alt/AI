# Mix v3: ElevenLabs score (152 bpm, choir chant) re-edited to the picture, real-sounding ElevenLabs SFX spotted to the cuts,
# Pavan voice on top. usage: python3 score3.py out.wav 59.5
import sys, numpy as np, soundfile as sf, librosa, pyloudnorm as pyln
from scipy.signal import butter, sosfilt, resample_poly
import os
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000; E = os.path.join(HERE, 'sfx') + '/'
def ld(n): y, _ = librosa.load(E + n, sr=SR, mono=False); y = np.atleast_2d(y); y = np.vstack([y, y]) if y.shape[0] == 1 else y; return y.T
def filt(x, kind, fc): sos = butter(2, fc, kind, fs=SR, output='sos'); return np.stack([sosfilt(sos, x[:, c]) for c in (0, 1)], 1)
def fade(x, a=.01, r=.05):
    x = x.copy(); A, R = int(a * SR), int(r * SR)
    if A: x[:A] *= np.linspace(0, 1, A)[:, None]
    if R: x[-R:] *= np.linspace(1, 0, R)[:, None]
    return x
def main(out, dur):
    n = int(SR * dur); bus = {k: np.zeros((n, 2)) for k in ('mus', 'sfx', 'amb')}
    def put(b, x, at, g=1.0, src=0.0, L=None):
        s0 = int(src * SR); x = x[s0:] if L is None else x[s0:s0 + int(L * SR)]
        st = int(at * SR); x = x[:n - st]; bus[b][st:st + len(x)] += x * g
    M = ld('music.mp3')
    # score edit: the dark build plays under the hook and Meru (0-13.70); the drums drop in on the wrath hit (music 16.0 -> film 13.82)
    put('mus', fade(M[:int(13.70 * SR)], .5, .08), 0.0, 1.0)
    rest = fade(M[int(16.0 * SR):], .005, 1.5); put('mus', rest, 13.82, 1.0)
    # the curse and the wandering (22.0-29.2): the score sinks under a low-pass and drops 12 dB, then opens back up for Kashi
    mus = bus['mus']; lpd = filt(mus, 'low', 700); t = np.arange(n) / SR
    w = np.clip((t - 21.9) / .6, 0, 1) * np.clip((29.3 - t) / .8, 0, 1)
    bus['mus'] = mus * (1 - w)[:, None] + lpd * (.3 * w)[:, None]
    # ---------- SFX ----------
    S = {k: ld(k + '.mp3') for k in ('boom', 'fire', 'conch', 'damaru', 'slash', 'whoosh', 'riser', 'thunder', 'heart', 'wind', 'splash', 'bells', 'pyre')}
    put('sfx', S['damaru'], 0.0, .55, .4, 1.6)                 # cold open: a damaru roll in the dark
    put('sfx', S['riser'], 0.0, .35, 1.0, 2.4)
    put('sfx', S['thunder'], 0.2, .9); put('sfx', S['thunder'], 0.75, .5, .2)            # lightning reveals the shadow
    put('sfx', S['bells'], 1.2, .3, 1.0, 1.5)                                            # Brahma glimpse
    put('sfx', S['boom'], 2.38, .95)                            # pillar ignites
    for k in range(5):                                          # the restless leaps across the lokas: a whoosh on each cut, a thud on each landing
        put('sfx', S['whoosh'], 24.6 + k * .88 - .25, .55); put('sfx', filt(S['boom'], 'low', 300), 24.6 + (k + .8) * .88, .5, 0, 1.2)
    put('sfx', S['whoosh'], 3.3, .8)                            # whip tilt
    put('sfx', S['thunder'], 9.05, .7)                          # thunder flash on "Mahadev bhi nahi"
    put('sfx', S['riser'], 10.45, .55, 0, 3.25)                 # tension into the smash cut
    put('sfx', S['boom'], 13.82, 1.2); put('sfx', S['fire'], 13.15, .9)   # wrath: fire eruption peak on the hit
    put('sfx', S['conch'], 14.0, .65)
    put('sfx', S['damaru'], 15.3, .55, .3, 1.4)
    put('sfx', S['heart'], 17.0, .9, .2, 2.6)                   # the nail rises
    put('sfx', S['riser'], 16.55, .5, 0, 3.25)
    put('sfx', S['slash'], 19.0, 1.25)                          # slash peak at 19.80
    put('sfx', S['boom'], 19.82, 1.25)
    put('sfx', S['whoosh'], 19.6, .6)                           # the head spins away
    put('sfx', S['fire'], 19.4, .5)                             # it burns to embers
    put('amb', S['wind'], 22.0, .5, 2.0, 7.4)
    put('sfx', S['bells'], 28.9, .55, 1.0, 7.0)                 # Kashi
    put('sfx', S['fire'], 31.5, .35, 0, 1.0); put('sfx', S['whoosh'], 32.0, .7)   # light seeps, the skull lets go and dives
    put('sfx', S['splash'], 32.6, 1.0)                          # into the Ganga
    put('sfx', S['boom'], 33.08, 1.45); put('sfx', S['thunder'], 33.0, 1.0); put('sfx', filt(S['boom'], 'low', 120), 33.15, 1.6)   # the earth shakes
    put('sfx', S['bells'], 33.3, .6, 1.0, 4.0)
    put('sfx', S['whoosh'], 35.35, .9); put('sfx', S['conch'], 35.75, .6)
    put('amb', S['pyre'], 36.0, .45, 4.0, 7.4)
    put('sfx', filt(S['boom'], 'low', 900), 39.75, 1.8)          # the trishul is planted
    put('sfx', S['damaru'], 36.2, .45, .3, 2.0)
    put('sfx', S['bells'], 43.6, .4, 1.0, 6.0)                  # dawn
    put('sfx', S['damaru'], 49.3, .5, .3, 2.5)
    put('sfx', S['riser'], 54.0, .45, 0, 3.25)
    put('sfx', S['boom'], 57.3, 1.3); put('sfx', S['conch'], 57.4, .5)
    # ---------- voice + mix ----------
    v, _ = librosa.load(os.path.join(HERE, 'voice', 'voice_final.mp3'), sr=SR); vox = np.zeros(n); vox[:min(n, len(v))] = v[:n]
    env = np.convolve(np.abs(vox), np.ones(int(SR * .25)) / int(SR * .25), 'same'); vk = np.clip(env / (env.max() * .25), 0, 1)[:, None]
    def under(x, depth, cut): return x * (1 - depth * vk) - cut * filt(x, 'band', [250, 4000]) * vk
    mus = under(filt(bus['mus'], 'high', 35), .6, .8) * .55
    amb = under(bus['amb'], .5, .4) * .55
    sfx = under(bus['sfx'], .45, .5) * .8
    vx = np.stack([vox, vox], 1) * 1.35
    m = vx + mus + amb + sfx
    meter = pyln.Meter(SR); L = meter.integrated_loudness(m); m *= 10 ** ((-13.0 - L) / 20)
    for _ in range(5):
        lim = 10 ** (-2.0 / 20); k0 = lim * .7
        m = np.where(np.abs(m) > k0, np.sign(m) * (k0 + (lim - k0) * np.tanh((np.abs(m) - k0) / (lim - k0))), m)
        tp = 20 * np.log10(max(np.abs(resample_poly(m[:, c], 4, 1)).max() for c in (0, 1)))
        if tp <= -1.2: break
        m *= 10 ** ((-1.4 - tp) / 20)
    sf.write(out, m, SR); print('LUFS', round(meter.integrated_loudness(m), 1), 'TP', round(tp, 2))
    # review stems
    np.save('/tmp/bed.npy', (mus + amb + sfx)[:, 0] * 10 ** ((-13.0 - L) / 20)); np.save('/tmp/vx.npy', vx[:, 0] * 10 ** ((-13.0 - L) / 20))
if __name__ == '__main__': main(sys.argv[1], float(sys.argv[2]))
