import argparse
import os
import subprocess
from datetime import datetime
import random
import shutil

TEMPLATES = [
    {
        "eyebrow": "THE PAID LEADERBOARD",
        "title": "BidMyRank",
        "hook": "Want your product seen?",
        "line2": "Where ambitious products compete",
        "line3": "List free. Bid to climb to #1.",
        "cta": "bidmyrank.com",
        "bullets": "No ads  •  No algorithms  •  Just bid",
        "b1": "List your product free",
        "b2": "Bid to climb the ranks",
        "b3": "Get real clicks & visibility",
        "voice": "Want more eyes on your product? Bid My Rank is the paid leaderboard where ambitious products compete. List your product for free, then bid to climb to number one. No ads. No algorithms. Just bid. Visit bid my rank dot com and claim your spot.",
    },
    {
        "eyebrow": "LAUNCH YOUR PRODUCT",
        "title": "Get Discovered",
        "hook": "Stop getting buried.",
        "line2": "Put your product on a public leaderboard",
        "line3": "Climb the ranks and get real clicks",
        "cta": "bidmyrank.com",
        "bullets": "Free listing  •  Bid to rise  •  Real traffic",
        "b1": "Claim a free founding spot",
        "b2": "Outbid to move up",
        "b3": "Turn rank into traffic",
        "voice": "Stop getting buried. Bid My Rank puts your product on a public leaderboard. Claim a free founding spot, outbid competitors to move up, and turn your rank into real traffic. No ads. No algorithms. Visit bid my rank dot com.",
    },
    {
        "eyebrow": "SHIP. LIST. RANK.",
        "title": "Launch Louder",
        "hook": "Built for builders.",
        "line2": "A leaderboard built for builders",
        "line3": "Your product deserves the spotlight",
        "cta": "bidmyrank.com",
        "bullets": "List in minutes  •  Outbid to rise  •  Own your rank",
        "b1": "Ship your product",
        "b2": "List it in minutes",
        "b3": "Bid your way to #1",
        "voice": "Built for builders. Ship your product, list it in minutes, and bid your way to number one. Bid My Rank is the public leaderboard where ambitious products compete. No ads. No algorithms. Visit bid my rank dot com.",
    },
]


def esc(s: str) -> str:
    return (
        s.replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "\\'")
        .replace("%", "\\%")
        .replace(",", "\\,")
    )


def find_font(bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c.replace("\\", "/").replace(":", "\\:")
    return "DejaVuSans"


def make_voice_windows(text: str, out_wav: str) -> bool:
    safe_wav = out_wav.replace("'", "''")
    safe_text = str(text).replace("'", "''").replace("\r", " ").replace("\n", " ")
    ps = f"""
Add-Type -AssemblyName System.Speech;
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer;
$voices = $s.GetInstalledVoices() | ForEach-Object {{ $_.VoiceInfo.Name }};
$pick = $voices | Where-Object {{ $_ -match 'Zira|Aria|Jenny|Natural|Samantha|Google|David|Mark' }} | Select-Object -First 1;
if ($pick) {{ $s.SelectVoice($pick) }}
$s.Rate = 1;
$s.Volume = 100;
$s.SetOutputToWaveFile('{safe_wav}');
$s.Speak('{safe_text}');
$s.Dispose();
"""
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    if r.returncode != 0:
        print(f"tts_fallback_windows={r.stderr[-400:]}")
        return False
    return os.path.exists(out_wav) and os.path.getsize(out_wav) > 0


def make_voice(text: str, out_wav: str) -> bool:
    if os.name == "nt":
        return make_voice_windows(text, out_wav)
    espeak = shutil.which("espeak-ng") or shutil.which("espeak")
    if not espeak:
        return False
    cmd = [espeak, "-v", "en-us", "-s", "160", "-w", out_wav, text]
    subprocess.check_call(cmd)
    return os.path.exists(out_wav) and os.path.getsize(out_wav) > 0


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--seed", default="")
    p.add_argument("--screenshot", default=os.path.join(os.path.dirname(__file__), "..", "assets", "home-mobile.png"))
    p.add_argument("--screenshot2", default=os.path.join(os.path.dirname(__file__), "..", "assets", "home-desktop.png"))
    args = p.parse_args()

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    rnd = random.Random(args.seed or datetime.utcnow().strftime("%Y-%m-%d-%H-%M"))
    t = rnd.choice(TEMPLATES)

    font = find_font(False)
    font_b = find_font(True)
    W, H = 1080, 1920
    shot = os.path.abspath(args.screenshot)
    shot2 = os.path.abspath(args.screenshot2)
    has_shot = os.path.exists(shot)
    has_shot2 = os.path.exists(shot2)
    if not has_shot2:
        shot2 = shot
        has_shot2 = has_shot

    eyebrow, title, hook, line2, line3, cta, bullets, b1, b2, b3 = [esc(t[k]) for k in
        ["eyebrow", "title", "hook", "line2", "line3", "cta", "bullets", "b1", "b2", "b3"]]

    voice_wav = os.path.splitext(args.out)[0] + ".wav"
    has_voice = make_voice(t["voice"], voice_wav)

    # Inputs: 0=color, 1=shot1, 2=shot2, 3=sine, 4=sine, [5=voice]
    cmd = ["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=0x0B1020:s={W}x{H}:d=20:r=30"]
    if has_shot:
        cmd += ["-loop", "1", "-t", "20", "-i", shot]
    else:
        cmd += ["-f", "lavfi", "-i", f"color=c=0x111827:s={W}x{H}:d=20:r=30"]
    if has_shot2:
        cmd += ["-loop", "1", "-t", "20", "-i", shot2]
    else:
        cmd += ["-f", "lavfi", "-i", f"color=c=0x111827:s={W}x{H}:d=20:r=30"]
    cmd += [
        "-f", "lavfi", "-i", "sine=frequency=110:sample_rate=44100:duration=20",
        "-f", "lavfi", "-i", "sine=frequency=220:sample_rate=44100:duration=20",
    ]
    if has_voice:
        cmd += ["-i", voice_wav]

    # Dynamic background: slow-zoom blurred screenshot
    vf = (
        f"[1:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
        f"zoompan=z='min(zoom+0.0008,1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=600:s={W}x{H}:fps=30,"
        f"gblur=sigma=18,eq=brightness=-0.5:saturation=0.45[bg];"
        # mobile screenshot card for scene 2
        f"[1:v]scale=820:-2,format=rgba,pad=836:ih+16:8:8:color=0x6366F1@1[shot1];"
        # desktop screenshot card for scene 3
        f"[2:v]scale=940:-2,format=rgba,pad=956:ih+16:8:8:color=0x22C55E@1[shot2];"
        f"[bg][shot1]overlay=(W-w)/2:760:enable='between(t,5,10)'[v1];"
        f"[v1][shot2]overlay=(W-w)/2:820:enable='between(t,10,15)'[v2];"
        # global top bar
        f"[v2]drawbox=x=0:y=260:w={W}:h=10:color=0x6366F1@0.9:t=fill,"
        f"drawbox=x='mod(t*120\\,{W}+300)-300':y=260:w=300:h=10:color=0xF59E0B@1:t=fill,"
        # SCENE 1 (0-5): Hook
        f"drawbox=x=70:y=430:w=940:h=520:color=0x0B1020@0.78:t=fill:enable='between(t,0,5)',"
        f"drawbox=x=70:y=430:w=940:h=6:color=0x6366F1@1:t=fill:enable='between(t,0,5)',"
        f"drawtext=fontfile='{font_b}':text='{eyebrow}':fontcolor=0xA5B4FC:fontsize=40:x=(w-text_w)/2:y=500:enable='between(t,0,5)',"
        f"drawtext=fontfile='{font_b}':text='{hook}':fontcolor=white:fontsize=84:x=(w-text_w)/2:y=600:shadowcolor=black@0.7:shadowx=4:shadowy=4:enable='between(t,0.4,5)',"
        f"drawtext=fontfile='{font_b}':text='{title}':fontcolor=0xFDE68A:fontsize=96:x=(w-text_w)/2:y=730:enable='between(t,0.8,5)',"
        f"drawtext=fontfile='{font}':text='{line2}':fontcolor=0xE5E7EB:fontsize=44:x=(w-text_w)/2:y=860:enable='between(t,1.2,5)',"
        # SCENE 2 (5-10): Live leaderboard / screenshot
        f"drawbox=x=60:y=320:w=960:h=360:color=0x0B1020@0.82:t=fill:enable='between(t,5,10)',"
        f"drawtext=fontfile='{font_b}':text='LIVE LEADERBOARD':fontcolor=0x22C55E:fontsize=40:x=(w-text_w)/2:y=365:enable='between(t,5,10)',"
        f"drawtext=fontfile='{font_b}':text='{title}':fontcolor=white:fontsize=100:x=(w-text_w)/2:y=430:enable='between(t,5,10)',"
        f"drawtext=fontfile='{font}':text='{line3}':fontcolor=0xC7D2FE:fontsize=44:x=(w-text_w)/2:y=565:enable='between(t,5.4,10)',"
        f"drawbox=x=120:y=1450:w=840:h=120:color=0x111827@0.86:t=fill:enable='between(t,5,10)',"
        f"drawtext=fontfile='{font_b}':text='Your product can be #1':fontcolor=0xFDE68A:fontsize=50:x=(w-text_w)/2:y=1485:enable='between(t,5.6,10)',"
        # SCENE 3 (10-15): How it works
        f"drawbox=x=70:y=320:w=940:h=360:color=0x0B1020@0.82:t=fill:enable='between(t,10,15)',"
        f"drawtext=fontfile='{font_b}':text='HOW IT WORKS':fontcolor=0xA5B4FC:fontsize=40:x=(w-text_w)/2:y=365:enable='between(t,10,15)',"
        f"drawtext=fontfile='{font_b}':text='3 simple steps':fontcolor=white:fontsize=86:x=(w-text_w)/2:y=440:enable='between(t,10,15)',"
        f"drawbox=x=120:y=1385:w=840:h=86:color=0x111827@0.88:t=fill:enable='between(t,10.3,15)',"
        f"drawtext=fontfile='{font_b}':text='1. {b1}':fontcolor=0x86EFAC:fontsize=42:x=170:y=1408:enable='between(t,10.3,15)',"
        f"drawbox=x=120:y=1485:w=840:h=86:color=0x111827@0.88:t=fill:enable='between(t,10.8,15)',"
        f"drawtext=fontfile='{font_b}':text='2. {b2}':fontcolor=0x86EFAC:fontsize=42:x=170:y=1508:enable='between(t,10.8,15)',"
        f"drawbox=x=120:y=1585:w=840:h=86:color=0x111827@0.88:t=fill:enable='between(t,11.3,15)',"
        f"drawtext=fontfile='{font_b}':text='3. {b3}':fontcolor=0x86EFAC:fontsize=42:x=170:y=1608:enable='between(t,11.3,15)',"
        # SCENE 4 (15-20): CTA
        f"drawbox=x=70:y=520:w=940:h=760:color=0x0B1020@0.80:t=fill:enable='between(t,15,20)',"
        f"drawbox=x=70:y=520:w=940:h=6:color=0xF59E0B@1:t=fill:enable='between(t,15,20)',"
        f"drawtext=fontfile='{font_b}':text='CLAIM YOUR SPOT':fontcolor=0xFDE68A:fontsize=48:x=(w-text_w)/2:y=610:enable='between(t,15,20)',"
        f"drawtext=fontfile='{font_b}':text='{title}':fontcolor=white:fontsize=118:x=(w-text_w)/2:y=730:shadowcolor=black@0.7:shadowx=4:shadowy=4:enable='between(t,15,20)',"
        f"drawtext=fontfile='{font}':text='{bullets}':fontcolor=0xCBD5E1:fontsize=38:x=(w-text_w)/2:y=900:enable='between(t,15.4,20)',"
        f"drawbox=x=170:y=1020:w=740:h=130:color=0x4F46E5@1:t=fill:enable='between(t,15.6,20)',"
        f"drawtext=fontfile='{font_b}':text='{cta}':fontcolor=white:fontsize=72:x=(w-text_w)/2:y=1055:enable='between(t,15.6,20)',"
        f"drawtext=fontfile='{font}':text='List free. Bid to climb.':fontcolor=0xA5B4FC:fontsize=44:x=(w-text_w)/2:y=1210:enable='between(t,16.2,20)'"
        f"[v]"
    )

    if has_voice:
        af = (
            "[3:a]volume=0.06[a2];[4:a]volume=0.04[a3];"
            "[a2][a3]amix=inputs=2:duration=first:normalize=0[bed];"
            "[5:a]aresample=44100,volume=1.1,apad=whole_dur=20,atrim=0:20[voice];"
            "[bed][voice]amix=inputs=2:duration=first:normalize=0:weights=0.25 1.3,"
            "afade=t=in:st=0:d=0.2,afade=t=out:st=19.2:d=0.8,alimiter=limit=0.95[a]"
        )
    else:
        af = (
            "[3:a]volume=0.30[a2];[4:a]volume=0.22[a3];"
            "[a2][a3]amix=inputs=2:duration=first:normalize=0,"
            "afade=t=in:st=0:d=0.5,afade=t=out:st=19.2:d=0.8,alimiter=limit=0.95[a]"
        )

    cmd += [
        "-filter_complex", vf + ";" + af,
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "22",
        "-c:a", "aac", "-b:a", "160k",
        "-movflags", "+faststart",
        "-t", "20",
        args.out,
    ]
    subprocess.check_call(cmd)
    if has_voice and os.path.exists(voice_wav):
        os.remove(voice_wav)
    print(args.out)


if __name__ == "__main__":
    main()
