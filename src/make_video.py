import argparse
import os
import subprocess
from datetime import datetime
import random
import shutil
import sys

TEMPLATES = [
    {
        "eyebrow": "THE PAID LEADERBOARD",
        "title": "BidMyRank",
        "line2": "Where ambitious products compete",
        "line3": "List free. Bid to climb to #1.",
        "cta": "bidmyrank.com",
        "bullets": "No ads  •  No algorithms  •  Just bid",
        "voice": "Bid My Rank. The paid leaderboard where ambitious products compete. List your product for free, then bid to climb to number one. No ads. No algorithms. Just bid. Visit bid my rank dot com.",
    },
    {
        "eyebrow": "LAUNCH YOUR PRODUCT",
        "title": "Get Discovered",
        "line2": "Put your product on a public leaderboard",
        "line3": "Climb the ranks and get real clicks",
        "cta": "bidmyrank.com",
        "bullets": "Free listing  •  Bid to rise  •  Real traffic",
        "voice": "Want more eyes on your product? Bid My Rank is a public leaderboard for products. List free, bid to rank higher, and get real clicks. No ads. No algorithms. Visit bid my rank dot com.",
    },
    {
        "eyebrow": "SHIP. LIST. RANK.",
        "title": "Launch Louder",
        "line2": "A leaderboard built for builders",
        "line3": "Your product deserves the spotlight",
        "cta": "bidmyrank.com",
        "bullets": "List in minutes  •  Outbid to rise  •  Own your rank",
        "voice": "Ship it. List it. Rank it. On Bid My Rank, your product competes on a live leaderboard. Claim a free spot, then outbid to rise. Visit bid my rank dot com.",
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
    # Same voice engine as C:\Users\shiva\Music\aianswerflow-shorts-automation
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
    # Non-Windows fallback: try espeak-ng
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
    args = p.parse_args()

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    rnd = random.Random(args.seed or datetime.utcnow().strftime("%Y-%m-%d-%H-%M"))
    t = rnd.choice(TEMPLATES)

    font = find_font(False)
    font_b = find_font(True)
    W, H = 1080, 1920
    shot = os.path.abspath(args.screenshot)
    has_shot = os.path.exists(shot)

    eyebrow, title, line2, line3, cta, bullets = [esc(t[k]) for k in ["eyebrow", "title", "line2", "line3", "cta", "bullets"]]

    voice_wav = os.path.splitext(args.out)[0] + ".wav"
    has_voice = make_voice(t["voice"], voice_wav)

    if has_shot:
        bg = (
            f"[1:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"gblur=sigma=22,eq=brightness=-0.45:saturation=0.55[bg];"
            f"[1:v]scale=860:620:force_original_aspect_ratio=increase,crop=860:620:0:0,"
            f"pad=876:636:8:8:color=0x6366F1@1,format=rgba[shot];"
            f"[bg][shot]overlay=(W-w)/2:730[v0];"
        )
        base = "[v0]"
    else:
        bg = f"[0:v]drawbox=x=0:y=0:w={W}:h={H}:color=0x0B1020@1:t=fill[v0];"
        base = "[v0]"

    vf = (
        bg
        + base +
        f"drawbox=x=60:y=300:w=960:h=390:color=0x0B1020@0.84:t=fill,"
        f"drawbox=x=60:y=300:w=960:h=6:color=0x6366F1@1:t=fill,"
        f"drawtext=fontfile='{font_b}':text='{eyebrow}':fontcolor=0xA5B4FC:fontsize=40:"
        f"x=(w-text_w)/2:y=345,"
        f"drawtext=fontfile='{font_b}':text='{title}':fontcolor=white:fontsize=112:"
        f"x=(w-text_w)/2:y=418:shadowcolor=black@0.7:shadowx=4:shadowy=4,"
        f"drawtext=fontfile='{font}':text='{line2}':fontcolor=0xF1F5F9:fontsize=46:"
        f"x=(w-text_w)/2:y=575,"
        f"drawtext=fontfile='{font}':text='{line3}':fontcolor=0xC7D2FE:fontsize=44:"
        f"x=(w-text_w)/2:y=632,"
        f"drawbox=x=60:y=1405:w=960:h=250:color=0x0B1020@0.86:t=fill,"
        f"drawtext=fontfile='{font}':text='{bullets}':fontcolor=0x86EFAC:fontsize=36:"
        f"x=(w-text_w)/2:y=1448,"
        f"drawbox=x=170:y=1515:w=740:h=110:color=0x4F46E5@1:t=fill,"
        f"drawtext=fontfile='{font_b}':text='{cta}':fontcolor=white:fontsize=66:"
        f"x=(w-text_w)/2:y=1548"
        f"[v]"
    )

    cmd = ["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=0x0B1020:s={W}x{H}:d=20:r=30"]
    if has_shot:
        cmd += ["-loop", "1", "-t", "20", "-i", shot]
    else:
        cmd += ["-f", "lavfi", "-i", f"color=c=0x111827:s={W}x{H}:d=20:r=30"]

    cmd += [
        "-f", "lavfi", "-i", "sine=frequency=110:sample_rate=44100:duration=20",
        "-f", "lavfi", "-i", "sine=frequency=220:sample_rate=44100:duration=20",
    ]
    if has_voice:
        cmd += ["-i", voice_wav]
        af = (
            "[2:a]volume=0.06[a2];[3:a]volume=0.04[a3];"
            "[a2][a3]amix=inputs=2:duration=first:normalize=0[bed];"
            "[4:a]aresample=44100,volume=1.1,apad=whole_dur=20,atrim=0:20[voice];"
            "[bed][voice]amix=inputs=2:duration=first:normalize=0:weights=0.25 1.3,"
            "afade=t=in:st=0:d=0.2,afade=t=out:st=19.2:d=0.8,alimiter=limit=0.95[a]"
        )
    else:
        af = (
            "[2:a]volume=0.30[a2];[3:a]volume=0.22[a3];"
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
