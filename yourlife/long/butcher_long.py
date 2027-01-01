"""Case file 1: the Mad Butcher of Cleveland (the Cleveland torso murders, 1935 to 1938). Unsolved. All faces are made up; no wounds are shown.

Sources (checked 1/1/2027)
 - Encyclopedia of Cleveland History, Case Western Reserve University, "Torso murders": 23 Sept 1935, Edward Andrassy, 29, hospital orderly, by fingerprints; Florence Polillo, 26 Jan 1936; 12 victims, 7 men and 5 women, all decapitated; Rose Wallace; the Run is a creek bed from E. 90th St to the river; the huts burned; Merylo on the case for six years.
 - Cleveland Magazine, "Solving the Cleveland Torso Murders" (James Badal): the secret questioning at the Cleveland Hotel as told by David Cowles in 1983, aged 86; Keeler brought his machine in secret, "that's your man"; Fronek (1934, the meal, woozy, the boxcar, three days, the drive along Broadway in 1938); the office at Broadway and Pershing with the back stairs, the Raus Funeral Home next door; postcards, "paranoidal nemesis"; Merylo in 1940 on Sweeney (too heavy, out of shape); the torso clinic (Pearse), the butcher's laboratory; Gerber: one man, because of the precision; Badal: New Castle was somebody else, and his own doubts.
 - crimelibrary.org, "Kingsbury Run murders" (M. Bardsley): "I think you're the killer" / "Then prove it!"; Sweeney born at the edge of the Run, surgeon, drinking, the lost residency, the divorce; Sandusky 25 Aug 1938 and the stays during murders; heads and hands of the last two, Ness's and Cowles's doubts; the raid of 18 Aug 1938 and the Cleveland Press; Dolezal, Lyons, the brother who tested the stains.
 - Wikipedia, "Cleveland Torso Murderer": list of finds, two failed polygraphs, half-bushel baskets at East 20th St, six tattoos, J.D., the 1997 argument, New Castle 1921 to 1942, McKees Rocks 3 May 1940, the DNA work of 2024.
 - Buried Bones podcast, part 2 (Kate Winkler Dawson, Paul Holes): the clinic of 15 Sept 1936 with thirty people, Dolezal, 52, two days of questioning, the frozen lake, the professor who said dirt, Merylo on the trains in 1940.
 - clutchjustice.com (17 Sept 2026, corrected 28 Dec 2026): Dolezal arrested 5 July 1939, took it back 10 July, died 24 Aug, six broken ribs his friends said he did not have before.
 - Midnight Train podcast no. 76 and serialkillercalendar.com (after Badal): the raid at 12:40 am with 35 officers, 63 men; no blood at the scene. Kingsbury Run case text on tapatalk (after Bardsley): the two bodies washed and drained.
 - DNA Doe Project, John Doe 4 (Helen and Paul, W.C.G., J.D.); theclick.news: still undergoing testing on 4 Nov 2026. CBS News, 22 Aug 2024.
Where sources disagree the text stays general: how long the man was in the hotel, and when exactly he went to the hospital."""
import math

from .. import crime as X, ink as I, murder as M, stock as S
from ..ink import brush, g, light, person, shape
from ..wide import RED, ease, text
from . import sets as Z

PACE = 1.16
C = {
    "ness": dict(hair="slick", hair_v=0.12, tone=0.88, top=0.34, pants=0.16, jaw=0.98, age=0.25, bags=0.8, brow=11, collar=False),
    "man": dict(hair="short", hair_v=0.26, tone=0.78, top=0.20, pants=0.14, jaw=1.10, cheek=1.06, age=0.8, bags=1.4, build=1.14),
    "keeler": dict(hair="slick", hair_v=0.34, tone=0.84, top=0.50, pants=0.2, jaw=0.94, age=0.5, bags=0.7, mustache=True, build=0.95),
    "a": dict(hair="short", hair_v=0.10, tone=0.82, top=0.30, jaw=0.95, age=0.3), "b": dict(hair="long", hair_v=0.10, tone=0.84, top=0.4, jaw=0.9, age=0.4, build=0.88, collar=False), "c": dict(hair="bald", hair_v=0.3, tone=0.8, top=0.26, jaw=1.05, age=0.7),
    "cop": dict(hair="short", hair_v=0.10, tone=0.80, top=0.12, pants=0.08, jaw=1.06, age=0.4),
}


def suited(c, k, x, y, s, m="calm", u=0.5, hat=False, v=0.28, **kw):
    person(c, C[k], x, y, s, legs=False, **kw, **S.mood(m, u))
    if not I.HIDE[0]:
        X.suit(c, x, y, s, v)
        if hat:
            X.fedora(c, x, y, s)


# ------------------------------------------------------------------ the hotel room
def seated(c, t, d):
    Z.hang_lamp(c, 960, 190); Z.man_back(c, C["man"], 960, 660, 1.25); Z.chair_back(c, 960, 850, 1.25)


def ness(c, t, d):
    Z.hang_lamp(c, 560, 150, 0.9, 0.7); suited(c, "ness", 1180, 640, 1.32, "calm", t / d, look=(-0.7 + 0.5 * ease((t - d * 0.5) / 0.3), 0.1)); Z.table(c, 950, 500, 1900)


def machine(c, t, d):
    Z.hang_lamp(c, 760, 110, 0.8, 0.8); suited(c, "keeler", 1480, 520, 1.12, look=(-0.9, 0.7), v=0.5); Z.table(c, 760, 220, 1740); Z.polygraph(c, 720, 640, 0.92, t, 0.25)


def twelve(c, t, d):
    """twelve people, most of them without a face"""
    P = ("a", "b", "c")
    for k in range(12):
        r, q = divmod(k, 6); u = ease((t - 0.10 - 0.11 * k) / 0.22)
        if u > 0:
            x, y = 330 + q * 252, 330 + r * 420; c.save(); c.translate(x, y); c.scale(0.9 + 0.1 * u, 0.9 + 0.1 * u); c.push_group(); Z.card(c, 0, 0, 200, 340, 0.03 * math.sin(k * 2.3)); Z.R(c, -82, -152, 164, 220, 0.34, 5); c.save(); c.rectangle(-82, -152, 164, 220); c.clip(); Z.silhouette(c, C[P[(k * 2) % 3]], 0, 56, 0.50); c.restore(); text(c, "?" if k not in (1, 2) else "", 0, 148, 84, tuple(0.8 * v for v in RED), "Anton", "center"); [brush(c, [(-60, 98 + 24 * m), (0, 100 + 24 * m), (60 - 30 * m, 98 + 24 * m)], 7, g(0.1), taper=0.02) for m in range(2) if k in (1, 2)]; c.restore(); c.pop_group_to_source(); c.paint_with_alpha(u); c.restore(); Z.pin(c, x, y - 160)


def fails(c, t, d):
    a = t > d * 0.30; b = t > d * 0.72; Z.polygraph(c, 960, 560, 1.75, t, 1.6 if a else 0.3, RED if a else None)
    for on, x, y, r in ((a, 610, 360, -0.10), (b, 1000, 620, 0.07)):
        if on:
            c.save(); c.translate(x, y); c.rotate(r); c.set_source_rgb(*RED); c.set_line_width(12); c.rectangle(-210, -92, 420, 138); c.stroke(); text(c, "FAILED", 0, 26, 124, RED, "Anton", "center"); c.restore()


def across(c, t, d):
    Z.hang_lamp(c, 960, 130, 1.0, 0.8); suited(c, "ness", 560, 620, 1.18, "calm", 1.0, look=(0.85, 0.05), tilt=0.03); person(c, C["man"], 1380, 640, 1.26, legs=False, look=(-0.9, 0.0), **S.mood("happy", 0.55 * ease((t - d * 0.60) / 0.5))); Z.table(c, 880, 420, 1500)


def leaves(c, t, d):
    u = t / d; s = 0.86 - 0.34 * u; person(c, C["man"], 960, 470 - 10 * u + 7 * math.sin(t * 6.5), s, "back")


def nobody(c, t, d):
    Z.hang_lamp(c, 960 + 40 * math.sin(t * 1.3), 190, 1.0, 0.75); Z.chair_back(c, 960, 620, 1.1, 0.22)


def four(c, t, d):
    """the wall: four theories"""
    for k, (x, a, b) in enumerate(((330, "THE", "DOCTOR"), (750, "THE", "BRICKLAYER"), (1170, "THE MAN ON", "THE TRAIN"), (1590, "NOBODY", "AT ALL?"))):
        u = ease((t - d * (0.16 + 0.13 * k)) / 0.28)
        if u > 0:
            y = 560 - 500 * (1 - u) ** 2; Z.card(c, x, y, 350, 560, (-0.03, 0.02, -0.015, 0.035)[k]); text(c, str(k + 1), 0, -20, 220, tuple(0.72 * v for v in RED), "Anton", "center"); text(c, a, 0, 110, 56, g(0.06), "Anton", "center"); text(c, b, 0, 196, 72 if len(b) < 9 else 62, g(0.06), "Anton", "center"); c.restore(); Z.pin(c, x, y - 258)
    Z.string(c, [(330, 302), (750, 302), (1170, 302), (1590, 302)], ease((t - d * 0.66) / 0.9))


def title(c, t, d):
    """a cardboard file on a table"""
    u = ease(t / 0.5); c.save(); c.translate(960, 560 + 60 * (1 - u)); c.rotate(-0.025); shape(c, [(-700, -330), (-330, -330), (-290, -386), (40, -386), (80, -330), (700, -330), (700, 390), (-700, 390)], g(0.62), 11, smooth=False); Z.R(c, -560, -210, 1120, 470, 0.94, 8); text(c, "CASE FILE No. 1", 0, -110, 62, g(0.10), "Courier Prime", "center", True); brush(c, [(-420, -74), (0, -72), (420, -74)], 6, g(0.2), taper=0.02); text(c, "THE MAD BUTCHER", 0, 58, 146, g(0.05), "Anton", "center"); text(c, "CLEVELAND, 1935 - 1938", 0, 160, 58, g(0.10), "Courier Prime", "center", True)
    if t > 1.15:
        q = ease((t - 1.15) / 0.10); c.save(); c.translate(410, 226); c.rotate(-0.16); c.scale(2 - q, 2 - q); c.set_source_rgb(*RED); c.set_line_width(13); c.rectangle(-262, -96, 524, 140); c.stroke(); text(c, "UNSOLVED", 0, 26, 128, RED, "Anton", "center"); c.restore()
    c.restore()


# ------------------------------------------------------------------ Kingsbury Run
def people_lost(c, t, d):
    for k, (x, y, s, f) in enumerate(((260, 830, 0.84, 1), (1640, 850, 0.90, -1), (520, 740, 0.44, -1), (1440, 735, 0.42, 1))):
        X.hut(c, x, y, s, 0.28 + 0.03 * k, f, k in (0, 1), k); S.smoke(c, x + f * 124 * s, y - 350 * s, 40 * s, 260 * s, t, 0.6, 9, k + 2, 0.4, 0.4)
    person(c, C["c"], 700, 700, 0.40, "back"); person(c, C["a"], 1290, 690, 0.36, look=(-0.6, 0.4), **S.mood("sick", 0.3))


def boys(c, t, d):
    u = t / d
    for k, dx in enumerate((0, 190)):
        x = 250 + dx + 620 * u; y = 330 + max(0.0, x - 180) * 0.44 + 14; Z.boy(c, x, y, 0.92 - 0.12 * k, t + 0.3 * k)


def stop(c, t, d):
    """they have stopped. The weeds move; something pale is lying in them"""
    for x in (1290, 1480):
        c.save(); c.translate(x, 905); c.rotate(1.5); S.sheeted(c, 0, 0, 0.42, 0.90); c.restore()
    for k in range(74):
        x = 1000 + (k * 97) % 900; q = 60 + (k * 37) % 70; b = 0.16 * math.sin(t * 1.6 + k); brush(c, [(x, 985 + (k % 5) * 14), (x + b * q * 0.5, 985 - q * 0.6), (x + b * q, 985 - q)], 8, g((0.05, 0.40, 0.18)[k % 3]), salt=k, taper=0.9)
    for x, s in ((560, 1.55), (800, 1.25)):
        Z.boy(c, x, 1010, s, 0, 1, 0.03, False)


def tags(c, t, d):
    for k in range(12):
        r, q = divmod(k, 6); u = ease((t - 0.07 * k) / 0.25); a = 0.05 * math.sin(t * 1.2 + k); X.tag(c, 300 + q * 264, 330 + r * 430, 0.52 * (0.7 + 0.3 * u), "No.", str(k + 1), None, a)


def clean(c, t, d):
    M.cop(c, C["cop"], 620, 470, 0.84, "calm", 0.5, M.kepi, look=(0.7, 0.9)); M.cop(c, C["cop"], 1330, 480, 0.80, "fear", 0.3, M.kepi, look=(-0.7, 0.9))
    for x in (860, 1060):
        c.save(); c.translate(x, 930); S.sheeted(c, 0, 0, 0.50, 0.93); c.restore()
    M.lantern(c, 760, 760, 0.9); M.lantern(c, 1200, 770, 0.8)


def carried(c, t, d):
    """a car without lights at the top of the slope"""
    u = ease(t / (d * 0.7)); X.black_car(c, 120 + 360 * u, 322 + 40 * u, 0.62); light(c, 640 + 360 * u, 300 + 40 * u, 200, (1, 1, 0.9), 0.25 * (t < d * 0.55))


def unknown_room(c, t, d):
    Z.hang_lamp(c, 900 + 26 * math.sin(t * 1.1), 200, 1.0, 0.85 if int(t * 13) % 17 else 0.25); Z.table(c, 640, 560, 1260, 0.44); shape(c, [(1420, 900), (1450, 1000), (1560, 1000), (1590, 900)], g(0.40), 8, smooth=False); c.save(); c.translate(1505, 900); c.scale(1, 0.25); c.arc(0, 0, 85, 0, 7); c.restore(); c.set_source_rgb(*g(0.75)); c.fill_preserve(); c.set_source_rgb(*I.INK); c.set_line_width(7); c.stroke(); k = (t * 0.9) % 1; c.arc(960, 330 + 640 * k ** 2, 7, 0, 7); c.set_source_rgb(*g(0.9)); c.fill()


def andrassy(c, t, d):
    Z.card(c, 640, 540, 620, 780, -0.02); Z.print_(c, 0, -30, 2.0, ease(t / (d * 0.5)) * 1.0); text(c, "FINGERPRINT", 0, 330, 46, g(0.15), "Courier Prime", "center", True); c.restore(); Z.pin(c, 640, 180)
    u = ease((t - d * 0.34) / 0.3)
    if u > 0:
        c.push_group(); Z.card(c, 1300, 540, 560, 640, 0.025); text(c, "EDWARD", 0, -130, 120, g(0.05), "Anton", "center"); text(c, "ANDRASSY", 0, 10, 120, g(0.05), "Anton", "center"); text(c, "age 29", 0, 110, 60, g(0.15), "Courier Prime", "center", True); text(c, "worked in a hospital", 0, 186, 42, g(0.15), "Courier Prime", "center", True); c.restore(); c.pop_group_to_source(); c.paint_with_alpha(u); Z.pin(c, 1300, 250); Z.string(c, [(640, 180), (1300, 250)], u)


def unknown(c, t, d):
    Z.card(c, 960, 540, 640, 820, 0.015); Z.R(c, -250, -350, 500, 520, 0.36, 7); c.save(); c.rectangle(-250, -350, 500, 520); c.clip(); Z.silhouette(c, C["a"], 0, 150, 1.18); c.restore(); u = ease((t - d * 0.25) / 0.2)
    if u > 0:
        text(c, "UNKNOWN", 0, 330, 150, tuple(0.80 * v for v in RED), "Anton", "center")
    c.restore(); Z.pin(c, 960, 160)


SH = lambda scene, bg=None, **k: dict(scene=scene, **({"bg": bg} if bg else {}), **k)
SHOTS = [
    SH(Z.lit_window, Z.front, cam="push", music=-4, pause=0.9, calm=True, **{"in": "black"}),
    SH(seated, Z.hotel_room, cam="slow", music=-3, sfx=[("creak", 0.5, 0.6)]),
    SH(ness, Z.hotel_room, cam="slow", music=-3, label=("ELIOT NESS", "runs Cleveland's police and fire departments")),
    SH(machine, Z.hotel_room, cam="push", music=-2, label=("THE LIE DETECTOR", "still a new invention in 1938"), sfx=[("scrape", 0.4, 0.5)]),
    SH(twelve, Z.board, cam="slow", music=0, calm=True, pause=0.8),
    SH(fails, Z.room, cam="push", music=1, calm=True, sfx=[("slam", 1.0, 0.6), ("slam", 2.2, 0.7)], pause=0.8),
    SH(across, Z.hotel_room, cam="slow", music=-3, quote=('"THEN PROVE IT."', 0.74), pause=1.1),
    SH(leaves, Z.corridor, cam="still", music=-2, sfx=[("door", 2.4, 0.5)]),
    SH(nobody, Z.hotel_room, cam="pull", music=-1, pause=0.9),
    SH(four, Z.board, cam="still", music=1, calm=True, pause=0.9, out="black"),
    SH(title, Z.room, cam="slow", music=3, calm=True, min_dur=4.2, sfx=[("hit", 1.1, 1.0), ("gong", 1.15, 0.8)], out="black", chapter=""),
    SH(Z.map_, Z.board, cam="push", music=-4, calm=True, chapter="WHAT WE KNOW", **{"in": "black"}),
    SH(people_lost, Z.run_set, cam="slow", music=-3, sfx=[("engine", 0.3, 0.7)]),
    SH(boys, Z.hill, cam="still", music=-4, label=("SEPTEMBER 23, 1935", "Jackass Hill, Kingsbury Run")),
    SH(stop, Z.hill, cam="push", music=0, pause=1.2, sfx=[("rub2", 0.2), ("gong_soft", 2.2)]),
    SH(tags, Z.board, cam="slow", music=-5, calm=True, pause=1.0),
    SH(clean, Z.run_set, cam="slow", music=-2, sfx=[("rub", 0.8, 0.7)]),
    SH(carried, Z.hill_night, cam="slow", music=-1),
    SH(unknown_room, Z.tiled, cam="push", music=2, pause=1.3, sfx=[("drops", 0.2, 1.0), ("creak", 2.0, 0.6), ("gong_soft", 3.4)]),
    SH(andrassy, Z.board, cam="slow", music=-3, calm=True),
    SH(unknown, Z.board, cam="push", music=0, calm=True, pause=1.4, sfx=[("gong_soft", 2.0)], out="black"),
]

from .butcher_rest import SHOTS as REST  # noqa: E402
SHOTS += REST
assert len(SHOTS) == 91
