import argparse
import os
import subprocess
from datetime import datetime
import random
import shutil

TEMPLATES = [
    {
        "eyebrow": "STOP SCROLLING BUILDERS",
        "hook": "YOUR PRODUCT\\nDESERVES EYES",
        "proof": "A public leaderboard where products compete for attention",
        "b1": "List your product for FREE",
        "b2": "Bid to climb to #1",
        "b3": "Get real clicks & traffic",
        "cta": "bidmyrank.com",
        "cta2": "List free. Bid to climb.",
        "voice": "Stop scrolling. Your product deserves eyes. Bid My Rank is the public leaderboard where products compete for attention. List your product for free. Bid to climb to number one. Get real clicks and traffic. Visit bid my rank dot com and claim your spot now.",
    },
    {
        "eyebrow": "INDIE HACKERS / SAAS FOUNDERS",
        "hook": "STOP GETTING\\nBURIED",
        "proof": "Turn your rank into real visibility and clicks",
        "b1": "Claim a free founding spot",
        "b2": "Outbid rivals to rise",
        "b3": "Own the #1 position",
        "cta": "bidmyrank.com",
        "cta2": "No ads. No algorithms. Just bid.",
        "voice": "Stop getting buried. Bid My Rank turns your rank into real visibility and clicks. Claim a free founding spot. Outbid rivals to rise. Own the number one position. No ads. No algorithms. Just bid. Go to bid my rank dot com.",
    },
]


def esc(s: str) -> str:
    return (
        s.replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "\\'")
        .replace("%", "\\%")
        .replace(",", "\\,")
        .replace("\n", "\\n")
    )


def find_font(bold=False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/impact.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c.replace("\\", "/").replace(":", "\\:")
    return "Arial"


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
    return r.returncode == 0 and os.path.exists(out_wav) and os.path.getsize(out_wav) > 0


def make_voice(text: str, out_wav: str) -> bool:
    if os.name == "nt":
        return make_voice_windows(text, out_wav)
    espeak = shutil.which("espeak-ng") or shutil.which("espeak")
    if not espeak:
        return False
    subprocess.check_call([espeak, "-v", "en-us", "-s", "165", "-w", out_wav, text])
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
    if not os.path.exists(shot2):
        shot2 = shot

    eyebrow = esc(t["eyebrow"])
    hook = esc(t["hook"])
    proof = esc(t["proof"])
    b1, b2, b3 = esc(t["b1"]), esc(t["b2"]), esc(t["b3"])
    cta, cta2 = esc(t["cta"]), esc(t["cta2"])

    voice_wav = os.path.splitext(args.out)[0] + ".wav"
    has_voice = make_voice(t["voice"], voice_wav)

    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"color=c=0x070B18:s={W}x{H}:d=20:r=30",
        "-loop", "1", "-t", "20", "-i", shot,
        "-loop", "1", "-t", "20", "-i", shot2,
        "-f", "lavfi", "-i", "sine=frequency=90:sample_rate=44100:duration=20",
        "-f", "lavfi", "-i", "sine=frequency=180:sample_rate=44100:duration=20",
        "-f", "lavfi", "-i", "sine=frequency=900:sample_rate=44100:duration=20",
    ]
    if has_voice:
        cmd += ["-i", voice_wav]

    vf = (
        # animated blurred bg
        f"[1:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
        f"zoompan=z='min(zoom+0.0006,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps=30,"
        f"gblur=sigma=24,eq=brightness=-0.58:saturation=0.35,format=rgba[bg];"
        # floating product cards
        f"[1:v]scale=860:-2,format=rgba,pad=876:ih+16:8:8:color=0x6366F1@1.0[shot1];"
        f"[2:v]scale=960:-2,format=rgba,pad=976:ih+16:8:8:color=0x22C55E@1.0[shot2];"
        f"[0:v][bg]overlay=0:0,"
        # global chrome
        f"drawbox=x=0:y=0:w={W}:h=220:color=0x000000@0.40:t=fill,"
        f"drawbox=x=0:y=1700:w={W}:h=220:color=0x000000@0.50:t=fill,"
        f"drawbox=x=0:y=260:w={W}:h=8:color=0x6366F1@1:t=fill,"
        f"drawbox=x='mod(t*180\\,{W}+400)-400':y=260:w=400:h=8:color=0xF59E0B@1:t=fill,"
        f"drawbox=x=0:y=1885:w={W}:h=12:color=0x1F2937@0.9:t=fill,"
        f"drawbox=x=0:y=1885:w='min({W}\\,{W}*t/20)':h=12:color=0x22C55E@1:t=fill,"
        # SCENE 1 0-2.5 hook
        f"drawbox=x=70:y=520:w=940:h=700:color=0x0B1020@0.72:t=fill:enable='between(t,0,2.5)',"
        f"drawbox=x=70:y=520:w=940:h=10:color=0xEF4444@1:t=fill:enable='between(t,0,2.5)',"
        f"drawtext=fontfile='{font_b}':text='{eyebrow}':fontcolor=0xFCA5A5:fontsize=42:x=(w-text_w)/2:y=590:enable='between(t,0,2.5)',"
        f"drawtext=fontfile='{font_b}':text='{hook}':fontcolor=white:fontsize=104:line_spacing=18:x=(w-text_w)/2:y=700:shadowcolor=black@0.8:shadowx=5:shadowy=5:enable='between(t,0.15,2.5)',"
        # SCENE 2 2.5-6 proof
        f"drawbox=x=60:y=320:w=960:h=300:color=0x0B1020@0.84:t=fill:enable='between(t,2.5,6)',"
        f"drawtext=fontfile='{font_b}':text='BIDMYRANK':fontcolor=0xFDE68A:fontsize=112:x=(w-text_w)/2:y=360:enable='between(t,2.5,6)',"
        f"drawtext=fontfile='{font}':text='{proof}':fontcolor=0xE5E7EB:fontsize=40:x=(w-text_w)/2:y=500:enable='between(t,2.8,6)'[v1];"
        f"[v1][shot1]overlay=(W-w)/2:700:enable='between(t,2.5,6)'[v2];"
        # SCENE 3 6-9 steps
        f"[v2]drawbox=x=70:y=420:w=940:h=980:color=0x0B1020@0.80:t=fill:enable='between(t,6,9)',"
        f"drawbox=x=70:y=420:w=940:h=10:color=0x6366F1@1:t=fill:enable='between(t,6,9)',"
        f"drawtext=fontfile='{font_b}':text='HOW IT WORKS':fontcolor=0xA5B4FC:fontsize=46:x=(w-text_w)/2:y=500:enable='between(t,6,9)',"
        f"drawbox=x=130:y=620:w=820:h=120:color=0x111827@0.92:t=fill:enable='between(t,6.2,9)',"
        f"drawtext=fontfile='{font_b}':text='1. {b1}':fontcolor=0x86EFAC:fontsize=46:x=170:y=655:enable='between(t,6.2,9)',"
        f"drawbox=x=130:y=780:w=820:h=120:color=0x111827@0.92:t=fill:enable='between(t,6.8,9)',"
        f"drawtext=fontfile='{font_b}':text='2. {b2}':fontcolor=0x86EFAC:fontsize=46:x=170:y=815:enable='between(t,6.8,9)',"
        f"drawbox=x=130:y=940:w=820:h=120:color=0x111827@0.92:t=fill:enable='between(t,7.4,9)',"
        f"drawtext=fontfile='{font_b}':text='3. {b3}':fontcolor=0x86EFAC:fontsize=46:x=170:y=975:enable='between(t,7.4,9)',"
        f"drawtext=fontfile='{font}':text='Simple. Fast. Transparent.':fontcolor=0xCBD5E1:fontsize=42:x=(w-text_w)/2:y=1160:enable='between(t,7.8,9)'[v3];"
        # SCENE 4 9-15 product
        f"[v3][shot2]overlay=(W-w)/2:760:enable='between(t,9,15)'[v4];"
        f"[v4]drawbox=x=60:y=320:w=960:h=340:color=0x0B1020@0.84:t=fill:enable='between(t,9,15)',"
        f"drawtext=fontfile='{font_b}':text='LIVE LEADERBOARD':fontcolor=0x22C55E:fontsize=44:x=(w-text_w)/2:y=370:enable='between(t,9,15)',"
        f"drawtext=fontfile='{font_b}':text='Your product could be #1':fontcolor=white:fontsize=68:x=(w-text_w)/2:y=455:enable='between(t,9.2,15)',"
        f"drawtext=fontfile='{font}':text='Outbid competitors. Get seen.':fontcolor=0xFDE68A:fontsize=44:x=(w-text_w)/2:y=560:enable='between(t,9.8,15)',"
        # SCENE 5 15-20 CTA
        f"drawbox=x=70:y=480:w=940:h=860:color=0x0B1020@0.84:t=fill:enable='between(t,15,20)',"
        f"drawbox=x=70:y=480:w=940:h=10:color=0xF59E0B@1:t=fill:enable='between(t,15,20)',"
        f"drawtext=fontfile='{font_b}':text='CLAIM YOUR SPOT':fontcolor=0xFDE68A:fontsize=54:x=(w-text_w)/2:y=580:enable='between(t,15,20)',"
        f"drawtext=fontfile='{font_b}':text='BIDMYRANK':fontcolor=white:fontsize=126:x=(w-text_w)/2:y=700:shadowcolor=black@0.8:shadowx=5:shadowy=5:enable='between(t,15,20)',"
        f"drawbox=x=150:y=930:w=780:h=150:color=0x4F46E5@1:t=fill:enable='between(t,15.3,20)',"
        f"drawtext=fontfile='{font_b}':text='{cta}':fontcolor=white:fontsize=82:x=(w-text_w)/2:y=968:enable='between(t,15.3,20)',"
        f"drawtext=fontfile='{font}':text='{cta2}':fontcolor=0xA5B4FC:fontsize=46:x=(w-text_w)/2:y=1160:enable='between(t,16,20)',"
        f"drawtext=fontfile='{font_b}':text='LINK IN BIO / VISIT NOW':fontcolor=0x22C55E:fontsize=40:x=(w-text_w)/2:y=1265:enable='between(t,16.5,20)'"
        f"[v]"
    )

    if has_voice:
        af = (
            "[3:a]volume=0.07[a2];[4:a]volume=0.04[a3];[5:a]volume=0.18,atrim=0:0.15,afade=t=out:st=0.05:d=0.1[hit];"
            "[a2][a3]amix=inputs=2:duration=first:normalize=0[bed];"
            "[bed][hit]amix=inputs=2:duration=first:normalize=0[bedh];"
            "[6:a]aresample=44100,volume=1.2,apad=whole_dur=20,atrim=0:20[voice];"
            "[bedh][voice]amix=inputs=2:duration=first:normalize=0:weights=0.22 1.4,"
            "afade=t=in:st=0:d=0.2,afade=t=out:st=19.1:d=0.9,alimiter=limit=0.95[a]"
        )
    else:
        af = (
            "[3:a]volume=0.28[a2];[4:a]volume=0.2[a3];[5:a]volume=0.12,atrim=0:0.15,afade=t=out:st=0.05:d=0.1[hit];"
            "[a2][a3]amix=inputs=2:duration=first:normalize=0[bed];"
            "[bed][hit]amix=inputs=2:duration=first:normalize=0,"
            "afade=t=in:st=0:d=0.4,afade=t=out:st=19.2:d=0.8,alimiter=limit=0.95[a]"
        )

    cmd += [
        "-filter_complex", vf + ";" + af,
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "21",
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
