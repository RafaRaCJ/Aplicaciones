#!/usr/bin/env python3
"""
Video 2 de la serie Neurodiversidad: «Aprender a leer su mapa».
Raíces y Alas · Constelaciones del Aprender

Reutiliza el estilo, los dibujos y la música de ../neurodiversidad/generar_video.py
y la voz clonada generada en ./voz/ (ver ../neurodiversidad/voz/generar_voz.py --dir voz).

    python3 generar_video2.py [--preview S1,S2,...]
"""
import os, sys, math, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "neurodiversidad"))
_argv = sys.argv; sys.argv = [sys.argv[0]]
import generar_video as gv
sys.argv = _argv
from PIL import Image, ImageDraw

W, H, FPS = gv.W, gv.H, gv.FPS
T, Sh = gv.Text, gv.Shape
CREAM, GOLD, SAGE, ROSE, MUTED = gv.CREAM, gv.GOLD, gv.SAGE, gv.ROSE, gv.MUTED
SER, SER_I, SER_B, SANS, SANS_M = gv.F_SERIF, gv.F_SERIF_I, gv.F_SERIF_B, gv.F_SANS, gv.F_SANS_M
LEAD = gv.VOICE_LEAD  # la voz entra 0,8 s después de empezar cada escena

NARR = json.load(open(os.path.join(HERE, "voz", "narracion.json")))
CLIPS = []
for i in range(1, len(NARR) + 1):
    p = os.path.join(HERE, "voz", f"{i:02d}.mp3")
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                       "-of", "csv=p=0", p]).decode())
    CLIPS.append((p, d))

def A(scene, phrase, early=0.3):
    """Momento (en la escena) en que la voz dice `phrase`, estimado por su posición en el texto."""
    txt = NARR[scene - 1]
    idx = txt.find(phrase)
    assert idx >= 0, (scene, phrase)
    return max(0.2, LEAD + CLIPS[scene - 1][1] * idx / len(txt) - early)

# ---------- Dibujos nuevos ----------
LABELS = ["Intereses", "Sentidos", "Energía", "Vínculos", "Fortalezas"]

def pentagon(cx, cy, r):
    return [(cx + r * math.cos(math.radians(-90 + 72 * k)), cy + r * math.sin(math.radians(-90 + 72 * k)))
            for k in range(5)]

def glow_at(layer, g, x, y, a):
    gg = g.copy()
    gg.putalpha(gg.getchannel("A").point(lambda v: int(v * a)))
    layer.alpha_composite(gg, dest=(int(x - g.width / 2), int(y - g.height / 2)))

BIG_GLOW = gv.make_glow(30, GOLD)

def star_map(cx, cy, r, times, close_t, labels=True, lsize=36):
    """Las cinco estrellas del mapa: aparecen una a una y se unen."""
    pts = pentagon(cx, cy, r)
    fnt = gv.font(SANS_M, lsize)
    def fn(layer, tl, a):
        d = ImageDraw.Draw(layer)
        for k in range(1, 5):
            u = gv.ease((tl - times[k]) / 0.9)
            if u > 0:
                d.line([pts[k - 1], gv.lerp(pts[k - 1], pts[k], u)], fill=gv.col(GOLD, a * 0.55), width=3)
        u = gv.ease((tl - close_t) / 0.9)
        if u > 0:
            d.line([pts[4], gv.lerp(pts[4], pts[0], u)], fill=gv.col(GOLD, a * 0.55), width=3)
        for k, (x, y) in enumerate(pts):
            sa = gv.ease((tl - times[k]) / 0.6) * a
            if sa <= 0:
                continue
            glow_at(layer, BIG_GLOW, x, y, sa)
            if labels:
                lx, ly = gv.lerp((cx, cy), (x, y), 1 + 62 / r)
                lx += {1: 60, 4: -60}.get(k, 0)
                d.text((lx, ly), LABELS[k], font=fnt, fill=gv.col(CREAM, sa), anchor="mm")
        # brillo del centro cuando la forma se completa
        ca = gv.ease((tl - close_t - 0.6) / 1.5) * a
        if ca > 0:
            glow_at(layer, gv.STAR_GLOW_S, cx, cy, ca * 0.6)
    return fn

def mini_map(i, cx=1690, cy=205, r=92):
    """Mapa pequeño arriba a la derecha: indica en qué estrella estamos."""
    pts = pentagon(cx, cy, r)
    fnt = gv.font(SANS_M, 22)
    def fn(layer, tl, a):
        d = ImageDraw.Draw(layer)
        for k in range(5):
            d.line([pts[k], pts[(k + 1) % 5]], fill=gv.col(GOLD, a * 0.25), width=2)
        for k, (x, y) in enumerate(pts):
            if k == i:
                glow_at(layer, BIG_GLOW, x, y, a)
                lx, ly = gv.lerp((cx, cy), (x, y), 1 + 34 / r)
                lx += {1: 42, 4: -42}.get(k, 0)
                d.text((lx, ly), LABELS[k], font=fnt, fill=gv.col(GOLD, a), anchor="mm")
            else:
                d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=gv.col(CREAM, a * 0.5))
    return fn

def energy_wave(x0=360, x1=1560, base=760, amp=230):
    def f(u):  # energía a lo largo del día: alta en la mañana, baja tras el almuerzo, repunte, descenso
        return (0.85 * math.exp(-((u - 0.18) / 0.14) ** 2) + 0.35 * math.exp(-((u - 0.45) / 0.07) ** 2) * 0
                + 0.6 * math.exp(-((u - 0.68) / 0.12) ** 2) + 0.15)
    xs = [x0 + (x1 - x0) * k / 200 for k in range(201)]
    ys = [base - amp * f(k / 200) for k in range(201)]
    fnt = gv.font(SANS, 30)
    marks = [("Mañana", 0.15), ("Mediodía", 0.42), ("Tarde", 0.68), ("Noche", 0.93)]
    def fn(layer, tl, a):
        d = ImageDraw.Draw(layer)
        d.line([(x0, base), (x1, base)], fill=gv.col(MUTED, a * 0.4), width=2)
        n = int(200 * gv.ease(tl / 3.0))
        if n > 1:
            d.line(list(zip(xs[:n + 1], ys[:n + 1])), fill=gv.col(GOLD, a), width=5, joint="curve")
            glow_at(layer, gv.STAR_GLOW_S, xs[n], ys[n], a)
        for name, u in marks:
            ma = gv.ease((tl - 3.0 * u) / 0.6) * a
            if ma > 0:
                d.text((x0 + (x1 - x0) * u, base + 36), name, font=fnt, fill=gv.col(MUTED, ma), anchor="mm")
    return fn

def hline(x0, x1, y):
    def fn(layer, tl, a):
        u = gv.ease(tl / 1.0)
        ImageDraw.Draw(layer).line([(x0, y), (x0 + (x1 - x0) * u, y)], fill=gv.col(GOLD, a * 0.35), width=2)
    return fn

# ---------- Escenas ----------
def scenes():
    S = []
    # 1 · Portada / puente con el video 1
    S.append([
        Sh(0, gv.constellation_shape([(1580, 230), (320, 840)], seed=12, scale=105, per=0.9)),
        T("Neurodiversidad  ·  Parte 2", 32, 280, 0.3, GOLD, SANS_M),
        T("Aprender a leer su mapa", 100, 370, 1.0, CREAM, SER_I),
        T("Cómo observar y acompañar a un niño que aprende distinto", 44, 530, A(1, "aprender a leer"), SAGE, SANS),
        T("Raíces y Alas  ·  Constelaciones del Aprender", 30, 790, 2.2, MUTED, SANS),
    ])
    # 2 · Observar antes de corregir
    S.append([
        Sh(0, gv.constellation_shape([(1560, 250), (380, 260)], seed=33, scale=90, per=7.0)),
        T("Antes de corregir, observar.", 78, 400, A(2, "antes de corregir"), CREAM, SER_I),
        T("Observar no es vigilar ni buscar errores.", 44, 570, A(2, "Y observar"), CREAM, SANS),
        T("Es mirar con curiosidad y sin juicio.", 54, 660, A(2, "Es mirar"), SAGE, SER_I),
        T("…como quien mira el cielo de noche y espera a que aparezcan las estrellas.",
          36, 820, A(2, "como quien"), MUTED, SANS),
    ])
    # 3 · Las cinco estrellas
    times = [A(3, w, 0.1) for w in ("intereses", "sentidos", "energía", "vínculos", "fortalezas")]
    S.append([
        T("Las cinco estrellas de su mapa", 60, 90, 0.3, CREAM, SER_I),
        Sh(0, star_map(960, 555, 235, times, A(3, "juntas"))),
        T("Juntas empiezan a dibujar una forma.", 44, 950, A(3, "juntas"), GOLD, SER_I),
    ])
    # 4 · Intereses
    S.append([
        Sh(0, mini_map(0)),
        T("1  ·  Sus intereses", 68, 140, 0.3, GOLD, SER_I),
        T("¿Qué lo apasiona? ¿De qué podría hablar durante horas?", 46, 330, A(4, "¿Qué lo apasiona"), CREAM, SANS),
        T("Ese interés no es una distracción:", 46, 470, A(4, "Muchas veces"), CREAM, SANS),
        T("es una puerta de entrada.", 64, 545, A(4, "puerta de entrada"), SAGE, SER_I),
        T("Si ama los dinosaurios, puede leer, medir, comparar y escribir… con dinosaurios.",
          42, 760, A(4, "Si ama"), GOLD, SANS, width=1500),
    ])
    # 5 · Sentidos
    S.append([
        Sh(0, mini_map(1)),
        T("2  ·  Sus sentidos", 68, 140, 0.3, GOLD, SER_I),
        T("Ruidos  ·  luces  ·  texturas  ·  movimiento", 44, 310, A(5, "Cada cerebro"), MUTED, SANS),
        T("Lo que para ti es leve, para él puede ser muy intenso.", 48, 430, A(5, "Lo que para ti"), CREAM, SANS),
        T("O al revés: puede necesitar moverse, tocar o apretar algo para concentrarse.",
          42, 550, A(5, "O al revés"), CREAM, SANS, width=1500),
        T("Lo que parece un berrinche puede ser un sistema nervioso desbordado.",
          52, 760, A(5, "A veces, lo que"), SAGE, SER_I, width=1750),
    ])
    # 6 · Energía y ritmo
    S.append([
        Sh(0, mini_map(2)),
        T("3  ·  Su energía y su ritmo", 68, 140, 0.3, GOLD, SER_I),
        T("¿Cuándo está más disponible? ¿Qué lo desborda? ¿Qué lo calma?", 44, 290,
          A(6, "¿En qué momento"), CREAM, SANS),
        Sh(A(6, "¿En qué momento") + 0.8, energy_wave(base=730, amp=250)),
        T("Un pequeño registro muestra patrones que el día a día esconde.", 46, 880,
          A(6, "Llevar"), GOLD, SER_I),
    ])
    # 7 · Vínculos
    S.append([
        Sh(0, mini_map(3)),
        T("4  ·  Sus vínculos", 68, 140, 0.3, GOLD, SER_I),
        T("¿Con quién se siente seguro?", 56, 320, A(7, "¿Con quién se siente"), CREAM, SER),
        T("¿Con quién se anima a intentar, a equivocarse, a preguntar?", 44, 430,
          A(7, "¿Con quién se anima"), CREAM, SANS),
        T("Un niño aprende mejor cuando se siente visto y aceptado.", 46, 580, A(7, "Un niño aprende"), CREAM, SANS),
        T("El vínculo es la raíz.", 76, 730, A(7, "el vínculo es"), SAGE, SER_I),
    ])
    # 8 · Fortalezas
    chips = [("memoria", 500, 320), ("creatividad", 960, 320), ("sensibilidad", 1420, 320),
             ("sentido de justicia", 500, 420), ("humor", 960, 420), ("mirada para el detalle", 1420, 420)]
    els = [Sh(0, mini_map(4)), T("5  ·  Sus fortalezas", 68, 140, 0.3, GOLD, SER_I)]
    for w_, x, y in chips:
        key = {"sentido de justicia": "sentido de la justicia", "mirada para el detalle": "mirada"}.get(w_, w_)
        els.append(T(w_, 48, y, A(8, key), GOLD, SER_I, x=x))
    els += [T("No siempre aparecen en las libretas de notas: hay que buscarlas a propósito.",
              42, 590, A(8, "Las fortalezas no"), CREAM, SANS, width=1500),
            T("Nombrarlas en voz alta también es acompañar.", 58, 760, A(8, "Y nombrarlas"), SAGE, SER_I)]
    S.append(els)
    # 9 · Unir las estrellas
    S.append([
        T("Cuando unes las estrellas, aparece una forma.", 56, 90, 0.3, CREAM, SER_I),
        Sh(0, star_map(960, 545, 235, [0.6, 1.0, 1.4, 1.8, 2.2], 2.6)),
        T("No es para encasillarlo. Es para comprenderlo.", 50, 940, A(9, "No es para"), GOLD, SER_I),
    ])
    # 10 · Ejemplo: Tomás
    LX, VX = 260, 720
    S.append([
        T("Ejemplo ilustrativo", 28, 95, 0.2, MUTED, SANS),
        T("Tomás, 8 años", 68, 140, 0.4, CREAM, SER_I),
        Sh(0.6, hline(260, 1660, 270)),
        T("Lo que se decía", 38, 320, A(10, "En clase"), ROSE, SANS_M, align="left", x=LX),
        T("«No para quieto». «No termina las tareas».", 42, 318, A(10, "En clase") + 0.4, CREAM, SER_I,
          align="left", x=VX, width=980),
        T("Lo que se observó", 38, 450, A(10, "Al observarlo"), CREAM, SANS_M, align="left", x=LX),
        T("Se concentra mejor de pie. Ama los mapas. El ruido del recreo lo desborda.", 42, 448,
          A(10, "Al observarlo") + 0.4, CREAM, SANS, align="left", x=VX, width=980),
        T("Los ajustes", 38, 620, A(10, "Con pequeños"), SAGE, SANS_M, align="left", x=LX),
        T("Pausas de movimiento. Problemas con mapas. Un rincón tranquilo después del recreo.", 42, 618,
          A(10, "Con pequeños") + 0.4, CREAM, SANS, align="left", x=VX, width=980),
        T("El mismo niño. Otra experiencia de aprender.", 58, 860, A(10, "Tomás sigue"), GOLD, SER_I),
    ])
    # 11 · Observar no es diagnosticar
    S.append([
        T("Observar no es diagnosticar.", 76, 320, A(11, "observar no es"), GOLD, SER_I),
        T("Si algo te preocupa, busca una evaluación profesional.", 48, 490, A(11, "Si algo"), CREAM, SANS),
        T("Ahí tu mirada será un aporte valioso: nadie conoce mejor a ese niño que quienes lo acompañan cada día.",
          46, 640, A(11, "Y ahí tu mirada"), SAGE, SER_I, width=1450),
    ])
    # 12 · Diario de estrellas
    qs = [("¿Qué lo hizo brillar hoy?", "¿qué lo hizo"), ("¿Qué lo desbordó?", "¿Qué lo desbordó"),
          ("¿Qué lo ayudó a volver a la calma?", "¿Qué lo ayudó")]
    els = [T("Una herramienta: el diario de estrellas", 62, 110, 0.3, GOLD, SER_I),
           T("Una libreta o una nota en el celular. Cada día, tres líneas:", 42, 250, A(12, "Una libreta"), MUTED, SANS)]
    for k, (q, key) in enumerate(qs):
        y = 370 + k * 105
        t = A(12, key)
        els += [Sh(t, gv.sparkle(560, y + 32, 16)), T(q, 54, y, t, CREAM, SER_I, align="left", x=610)]
    els += [T("Revísalo cada semana y compártelo entre familia y escuela.", 42, 740, A(12, "Revísalo"), CREAM, SANS),
            T("Así, el mapa se dibuja entre todos.", 56, 850, A(12, "Así, el mapa"), SAGE, SER_I)]
    S.append(els)
    # 13 · Pregúntale a él
    S.append([
        T("Y lo más importante: pregúntale a él.", 64, 130, A(13, "Y lo más", 0.0), GOLD, SER_I),
        T("«¿Qué te ayuda a concentrarte?»", 50, 300, A(13, "¿Qué te ayuda"), CREAM, SER_I),
        T("«¿Qué te molesta en el salón?»", 50, 390, A(13, "¿Qué te molesta"), CREAM, SER_I),
        T("«¿Cuándo te sientes bien aprendiendo?»", 50, 480, A(13, "¿Cuándo te"), CREAM, SER_I),
        T("Los niños saben mucho de sí mismos cuando les damos espacio para decirlo.",
          42, 660, A(13, "Los niños"), CREAM, SANS, width=1500),
        T("Él también es experto en su propio mapa.", 60, 820, A(13, "Él también"), SAGE, SER_I),
    ])
    # 14 · Cierre
    S.append([
        Sh(0, gv.constellation_shape([(330, 220), (1600, 820)], seed=44, scale=100, per=0.6)),
        T("Leer su mapa es un acto de amor.", 80, 300, A(14, "Leer el mapa", 0.0), CREAM, SER),
        T("«Te veo, y quiero comprenderte.»", 60, 430, A(14, "Es decirle"), GOLD, SER_I),
        T("Raíces para sostener. Alas para volar.", 46, 590, A(14, "Raíces para"), SAGE, SER_I),
        T("Raíces y Alas  ·  Constelaciones del Aprender", 34, 830, A(14, "Si este video"), CREAM, SANS_M),
        T("Nos vemos en el próximo video.", 30, 895, A(14, "Nos vemos"), MUTED, SANS),
    ])
    return [(LEAD + vd + 1.8, els) for els, (_, vd) in zip(S, CLIPS)]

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
        g = min(1, t / 1.2, (total - t) / 1.8)
        if g < 1:
            fr = Image.blend(bg, fr, max(0, g))
        return fr.convert("RGB")

    if preview:
        for t in preview:
            frame_at(t).save(os.path.join(HERE, f"preview_{t:06.1f}.png"))
        print("inicios:", " ".join(f"{int(s)//60}:{int(s)%60:02d}" for s in starts), f"total {total:.1f}")
        return
    print("Capítulos:", " ".join(f"{int(s)//60}:{int(s)%60:02d}" for s in starts), f"· total {total:.1f} s", flush=True)
    music = os.path.join(HERE, "musica.wav")
    gv.make_music(total, music)
    mix = gv.mix_voice(music, CLIPS, starts, total)
    out = os.path.join(HERE, "leer_su_mapa_raices_y_alas.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", mix,
                          "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out],
                         stdin=subprocess.PIPE)
    for i in range(int(total * FPS)):
        p.stdin.write(frame_at(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    frame_at(4.0).save(os.path.join(HERE, "miniatura.png"))
    for f in (music, mix):
        os.remove(f)
    print("Listo:", out)

if __name__ == "__main__":
    main()
