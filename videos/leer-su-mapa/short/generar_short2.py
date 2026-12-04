#!/usr/bin/env python3
"""
Short / Reel vertical (9:16) de la Parte 2: «Aprender a leer su mapa».
Reutiliza ../../neurodiversidad/generar_video.py (estilo, música, mezcla)
y ../generar_video2.py (el mapa de cinco estrellas). Voz en ./voz/.

    python3 generar_short2.py [--preview S1,S2,...]
"""
import os, sys, json, random, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
VIDEOS = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(VIDEOS, "neurodiversidad"))
sys.path.insert(0, os.path.dirname(HERE))
_argv = sys.argv; sys.argv = [sys.argv[0]]
import generar_video as gv
import generar_video2 as v2
sys.argv = _argv
from PIL import Image

W, H, FPS = 1080, 1920, 24
gv.W, gv.H = W, H
random.seed(17)
gv.STARS = [(random.uniform(0, W), random.uniform(0, H * 0.97), random.uniform(0.6, 2.2),
             random.uniform(0, 6.28), random.uniform(0.3, 1.2)) for _ in range(200)]
gv.VOICE_LEAD = LEAD = 0.5
T, Sh = gv.Text, gv.Shape
CREAM, GOLD, SAGE, MUTED = gv.CREAM, gv.GOLD, gv.SAGE, gv.MUTED
SER, SER_I, SANS, SANS_M = gv.F_SERIF, gv.F_SERIF_I, gv.F_SANS, gv.F_SANS_M
CW = 900

NARR = json.load(open(os.path.join(HERE, "voz", "narracion.json")))
CLIPS = []
for i in range(1, len(NARR) + 1):
    p = os.path.join(HERE, "voz", f"{i:02d}.mp3")
    CLIPS.append((p, float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode())))

def A(scene, phrase, early=0.3):
    txt = NARR[scene - 1]
    idx = txt.find(phrase)
    assert idx >= 0, (scene, phrase)
    return max(0.0, LEAD + CLIPS[scene - 1][1] * idx / len(txt) - early)

def scenes():
    S = []
    # 1 · Gancho
    S.append([
        Sh(0, gv.constellation_shape([(300, 1180), (800, 1300)], seed=5, scale=110, per=0.8)),
        T("Raíces y Alas  ·  Constelaciones del Aprender", 30, 270, 0.0, GOLD, SANS_M),
        T("¿Aprende\ndistinto?", 112, 400, 0.0, CREAM, SER_I, width=CW),
        T("Antes de corregir,\nobserva.", 74, 760, A(1, "Antes de corregir"), SAGE, SER_I, width=CW),
    ])
    # 2 · Cinco estrellas
    times = [A(2, w, 0.1) for w in ("intereses", "sentidos", "energía", "vínculos", "fortalezas")]
    S.append([
        T("Cada niño es\nuna constelación.", 64, 290, A(2, "Cada niño", 0.0), CREAM, SER_I, width=CW),
        Sh(0, v2.star_map(540, 870, 250, times, times[-1] + 1.0, lsize=38)),
        T("Cinco estrellas para leer su mapa", 48, 1260, A(2, "Para leer"), GOLD, SER_I, width=CW),
    ])
    # 3 · Diario de estrellas
    S.append([
        T("Una herramienta sencilla:", 52, 470, A(3, "Y te dejo"), MUTED, SANS, width=CW),
        T("el diario\nde estrellas", 100, 570, A(3, "el diario"), GOLD, SER_I, width=CW),
        Sh(A(3, "el diario") + 0.6, gv.sparkle(540, 880, 22)),
        T("Cada día, tres líneas.", 58, 960, A(3, "Cada día"), CREAM, SER, width=CW),
    ])
    # 4 · Las tres preguntas
    qs = [("¿Qué lo hizo\nbrillar hoy?", "¿Qué lo hizo", 420), ("¿Qué lo\ndesbordó?", "¿Qué lo desbordó", 700),
          ("¿Qué lo ayudó a volver\na la calma?", "¿Qué lo ayudó", 980)]
    els = []
    for q, key, y in qs:
        t = A(4, key)
        els += [Sh(t, gv.sparkle(540, y - 40, 16)), T(q, 66, y, t, CREAM, SER_I, width=CW)]
    S.append(els)
    # 5 · Compartir y cuidado de rigor
    S.append([
        T("Revísalo cada semana,\nentre familia y escuela.", 56, 460, A(5, "Revísalo"), CREAM, SANS, width=CW),
        T("Observar no es diagnosticar:", 62, 760, A(5, "Observar no"), GOLD, SER_I, width=CW),
        T("es comprender para\nacompañar mejor.", 66, 860, A(5, "es comprender"), SAGE, SER_I, width=CW),
    ])
    # 6 · Cierre + llamado
    S.append([
        Sh(0, v2.star_map(540, 560, 190, [0.0, 0.25, 0.5, 0.75, 1.0], 1.3, labels=False)),
        T("Leer su mapa es\nun acto de amor.", 76, 880, A(6, "Leer su mapa", 0.0), CREAM, SER, width=CW),
        T("Video completo en el canal", 54, 1300, A(6, "El video"), GOLD, SANS_M, width=CW),
        T("Raíces y Alas  ·  Constelaciones del Aprender", 30, 1390, A(6, "El video") + 0.5, CREAM, SANS),
    ])
    for e in S[0]:  # el gancho se ve completo desde el primer cuadro
        if e.t_in == 0 and isinstance(e, gv.Text):
            e.fade, e.t_in = 0.01, -0.05
    out = [(LEAD + vd + 0.9, els) for els, (_, vd) in zip(S, CLIPS)]
    out[-1] = (out[-1][0] + 1.5, out[-1][1])
    return out

def main():
    preview = None
    if "--preview" in sys.argv:
        preview = [float(x) for x in sys.argv[sys.argv.index("--preview") + 1].split(",")]
    bg = gv.make_background()
    S = scenes()
    starts, acc = [], 0.0
    for d, _ in S:
        starts.append(acc); acc += d
    total = acc

    def frame_at(t):
        fr = bg.copy()
        gv.draw_stars(fr, t)
        for (d, els), s0 in zip(S, starts):
            if s0 <= t < s0 + d:
                for e in els:
                    e.render(fr, t - s0, d)
        g = min(1, (total - t) / 1.2)
        if g < 1:
            fr = Image.blend(bg, fr, max(0, g))
        return fr.convert("RGB")

    if preview:
        for t in preview:
            frame_at(t).save(os.path.join(HERE, f"preview_{t:05.1f}.png"))
        print("inicios:", [round(s, 1) for s in starts], "total", round(total, 1))
        return
    music = os.path.join(HERE, "musica.wav")
    gv.make_music(total, music)
    mix = gv.mix_voice(music, CLIPS, starts, total)
    out = os.path.join(HERE, "leer_su_mapa_short_vertical.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", mix,
                          "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out],
                         stdin=subprocess.PIPE)
    for i in range(int(total * FPS)):
        p.stdin.write(frame_at(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    frame_at(1.5).save(os.path.join(HERE, "portada_short.png"))
    for f in (music, mix):
        os.remove(f)
    print(f"Listo: {out} ({total:.1f} s)")

if __name__ == "__main__":
    main()
