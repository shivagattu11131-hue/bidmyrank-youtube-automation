import argparse
import os
import subprocess
from datetime import datetime
import random

TEMPLATES = [
    ("BidMyRank", "A paid leaderboard for products", "List free. Bid to climb.", "bidmyrank.com"),
    ("Get discovered", "Put your product on a public leaderboard", "No ads. No algorithms. Just bid.", "bidmyrank.com"),
    ("Launch louder", "Climb the ranks on BidMyRank", "Claim your spot in minutes", "bidmyrank.com"),
    ("Ship. List. Rank.", "A leaderboard where ambitious products compete", "Bid to reach #1", "bidmyrank.com"),
]

def esc_drawtext(s: str) -> str:
    return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'").replace("%", "\\%")

def find_font():
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c.replace("\\", "/").replace(":", "\\:")
    return "DejaVuSans"

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--seed", default="")
    args = p.parse_args()

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    rnd = random.Random(args.seed or datetime.utcnow().strftime("%Y-%m-%d-%H"))
    title, line2, line3, cta = rnd.choice(TEMPLATES)

    font = find_font()
    t1, t2, t3, t4 = map(esc_drawtext, [title, line2, line3, cta])

    vf = (
        "drawbox=x=0:y=0:w=iw:h=ih:color=0x0B1020@1:t=fill,"
        f"drawtext=fontfile='{font}':text='{t1}':fontcolor=white:fontsize=96:x=(w-text_w)/2:y=(h/2)-220:"
        "shadowcolor=black@0.6:shadowx=3:shadowy=3,"
        f"drawtext=fontfile='{font}':text='{t2}':fontcolor=0xE5E7EB:fontsize=52:x=(w-text_w)/2:y=(h/2)-90,"
        f"drawtext=fontfile='{font}':text='{t3}':fontcolor=0xA5B4FC:fontsize=54:x=(w-text_w)/2:y=(h/2)+10,"
        f"drawtext=fontfile='{font}':text='{t4}':fontcolor=0xFDE68A:fontsize=72:x=(w-text_w)/2:y=(h/2)+170:"
        "box=1:boxcolor=0x111827@0.55:boxborderw=24"
    )

    cmd = [
        "ffmpeg","-y",
        "-f","lavfi","-i","color=c=0x0B1020:s=1080x1920:d=20:r=30",
        "-f","lavfi","-i","anullsrc=channel_layout=stereo:sample_rate=44100",
        "-vf", vf,
        "-shortest",
        "-c:v","libx264","-pix_fmt","yuv420p","-preset","veryfast","-crf","23",
        "-c:a","aac","-b:a","128k",
        args.out
    ]
    subprocess.check_call(cmd)
    print(args.out)

if __name__ == "__main__":
    main()
