#!/usr/bin/env python3
"""Compose the full GitHub profile banner SVG with readme-banner.jpg behind
the Shields-style badges, About Me section, and live animated contribution snake.
"""

import argparse
import base64
import io
import re
from pathlib import Path
from PIL import Image

W, H = 920, 470
FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_BADGE = "Verdana, Geneva, DejaVu Sans, sans-serif"

# Authentic Simple Icons 24x24 paths for the 6 badges with icons
ICONS = {
    "linux": (
        "M12.504 0c-.155 0-.315.008-.48.021-4.226.333-3.105 4.807-3.17 6.298-.076 "
        "1.092-.3 1.953-1.05 3.02-.885 1.051-2.127 2.75-2.716 4.521-.278.832-.41 "
        "1.684-.287 2.489a.424.424 0 00-.11.135c-.26.268-.45.6-.663.839-.199.199-"
        ".485.267-.797.4-.313.136-.658.269-.864.68-.09.189-.136.394-.132.602 0 "
        ".199.027.4.055.536.058.399.116.728.04.97-.249.68-.28 1.145-.106 1.484.174."
        "334.535.47.94.601.81.2 1.91.135 2.774.6.926.466 1.866.67 2.616.47.526-.116"
        ".97-.464 1.208-.946.587-.003 1.23-.269 2.26-.334.699-.058 1.574.267 2.577."
        "2.025.134.063.198.114.333l.003.003c.391.778 1.113 1.132 1.884 1.071.771-.06"
        " 1.592-.536 2.257-1.306.631-.765 1.683-1.084 2.378-1.503.348-.199.629-.469"
        ".649-.853.023-.4-.2-.811-.714-1.376v-.097l-.003-.003c-.17-.2-.25-.535-.338"
        "-.926-.085-.401-.182-.786-.492-1.046h-.003c-.059-.054-.123-.067-.188-.135a"
        ".357.357 0 00-.19-.064c.431-1.278.264-2.55-.173-3.694-.533-1.41-1.465-2.638"
        "-2.175-3.483-.796-1.005-1.576-1.957-1.56-3.368.026-2.152.236-6.133-3.544-6"
        ".139z"
    ),
    "archlinux": (
        "M12 0C10.92 2.64 10.27 4.37 9.07 6.93c.73.78 1.64 1.68 3.1 2.71-1.57-.65-"
        "2.65-1.3-3.45-1.98C7.19 10.86 4.78 15.42 0 24c3.79-2.19 6.72-3.54 9.46-4.05"
        "-.12-.5-.18-1.05-.18-1.61l.01-.12c.06-2.42 1.32-4.29 2.81-4.16 1.49.13 2.64"
        " 2.19 2.58 4.61-.01.46-.07.9-.16 1.3 2.71.53 5.61 1.88 9.48 4.03-.74-1.37-"
        "1.41-2.61-2.04-3.79-1-.78-2.04-1.78-4.16-2.87 1.46.38 2.5.82 3.31 1.3C14.74"
        " 6.72 14.23 5.14 12 0z"
    ),
    "docker": (
        "M13.983 11.078h2.119a.186.186 0 00.186-.185V9.006a.186.186 0 00-.186-.186h"
        "-2.119a.185.185 0 00-.185.185v1.888c0 .102.083.185.185.185m-2.954-5.43h2.1"
        "18a.186.186 0 00.186-.186V3.574a.186.186 0 00-.186-.185h-2.118a.185.185 0 "
        "00-.185.185v1.888c0 .102.082.185.185.186m0 2.716h2.118a.187.187 0 00.186-."
        "186V6.29a.186.186 0 00-.186-.185h-2.118a.185.185 0 00-.185.185v1.887c0 .10"
        "2.082.185.185.186m-2.93 0h2.12a.186.186 0 00.184-.186V6.29a.185.185 0 00-."
        "185-.185H8.1a.185.185 0 00-.185.185v1.887c0 .102.083.185.185.186m-2.964 0h"
        "2.119a.186.186 0 00.185-.186V6.29a.185.185 0 00-.185-.185H5.136a.186.186 0"
        " 00-.186.185v1.887c0 .102.084.185.186.186m5.893 2.715h2.118a.186.186 0 00."
        "186-.185V9.006a.186.186 0 00-.186-.186h-2.118a.185.185 0 00-.185.185v1.888"
        "c0 .102.082.185.185.185m-2.93 0h2.12a.185.185 0 00.184-.185V9.006a.185.185"
        " 0 00-.184-.186h-2.12a.185.185 0 00-.184.185v1.888c0 .102.083.185.185.185m"
        "-2.964 0h2.119a.185.185 0 00.185-.185V9.006a.185.185 0 00-.184-.186h-2.12a"
        ".186.186 0 00-.186.186v1.887c0 .102.084.185.186.185m-2.92 0h2.12a.185.185 "
        "0 00.184-.185V9.006a.185.185 0 00-.184-.186h-2.12a.185.185 0 00-.184.185v1"
        ".888c0 .102.082.185.185.185M23.763 9.89c-.065-.051-.672-.51-1.954-.51-.338"
        ".001-.676.03-1.01.087-.248-1.7-1.653-2.53-1.716-2.566l-.344-.199-.226.327c"
        "-.284.438-.49.922-.612 1.43-.23.97-.09 1.882.403 2.661-.595.332-1.55.413-1"
        ".744.42H.751a.751.751 0 00-.75.748 11.376 11.376 0 00.692 4.062c.545 1.428"
        " 1.355 2.48 2.41 3.124 1.18.723 3.1 1.137 5.275 1.137.983.003 1.963-.086 2"
        ".93-.266a12.248 12.248 0 003.823-1.389c.98-.567 1.86-1.288 2.61-2.136 1.25"
        "2-1.418 1.998-2.997 2.553-4.4h.221c1.372 0 2.215-.549 2.68-1.009.309-.293."
        "55-.65.707-1.046l.098-.288Z"
    ),
    "python": (
        "M11.914 0C5.82 0 6.2 2.656 6.2 2.656l.007 2.752h5.814v.826H3.9S0 5.789 0 "
        "11.969c0 6.18 3.403 5.96 3.403 5.96h2.03v-2.867s-.109-3.42 3.35-3.42h5.766"
        "s3.24.052 3.24-3.148V3.202S18.28 0 11.913 0ZM8.708 1.85c.578 0 1.046.47 1."
        "046 1.052 0 .581-.468 1.051-1.046 1.051-.579 0-1.046-.47-1.046-1.051 0-.58"
        "2.467-1.052 1.046-1.052Zm3.378 22.15c6.093 0 5.712-2.656 5.712-2.656l-.007"
        "-2.752h-5.814v-.826h8.123S24 18.211 24 12.031c0-6.18-3.403-5.96-3.403-5.96"
        "h-2.03v2.867s.109 3.42-3.35 3.42H9.451s-3.24-.052-3.24 3.148v5.292S5.72 24"
        " 12.086 24Zm3.206-1.85c-.578 0-1.046-.47-1.046-1.052 0-.581.468-1.051 1.04"
        "6-1.051.579 0 1.046.47 1.046 1.051 0 .582-.467 1.052-1.046 1.052Z"
    ),
    "bash": (
        "M21.406 5.313l-8.156-4.7c-.781-.453-1.719-.453-2.5 0l-8.156 4.7c-.781.453"
        "-1.25 1.281-1.25 2.188v9.406c0 .906.469 1.734 1.25 2.188l8.156 4.7c.391.21"
        "9.828.344 1.25.344s.859-.125 1.25-.344l8.156-4.7c.781-.453 1.25-1.281 1.25"
        "-2.188V7.5c0-.906-.469-1.734-1.25-2.188zM11.5 22.344L3.344 17.64c-.469-.26"
        "6-.75-.766-.75-1.313V7.5c0-.547.281-1.047.75-1.313L11.5 1.484c.156-.094.32"
        "8-.141.5-.141s.344.047.5.141l8.156 4.703c.391.219.656.609.719 1.047l-9.375"
        " 5.406v9.703zm5.25-4.375l-2.25 1.297v-1.25l2.25-1.297v1.25zm.25-3.938c-.14"
        "1.078-.25.25-.25.422v.594c-.563.094-1.047-.016-1.313-.266l.313-1.078c.266."
        "203.656.281 1.078.094.453-.203.75-.641.75-1.078 0-.406-.219-.547-.734-.484"
        "-.719.078-1.203-.188-1.203-.969 0-.75.469-1.516 1.188-1.953v-.656c0-.172.1"
        "09-.359.25-.453.141-.078.25-.016.25.156v.609c.453-.109.781-.031 1.031.125l"
        "-.297 1.047c-.203-.125-.5-.219-.875-.047-.484.219-.656.609-.656.922 0 .344"
        ".203.469.797.438.797-.063 1.156.281 1.156 1.047 0 .75-.469 1.563-1.25 2.01"
        "6v.688c0 .172-.109.359-.25.438-.141.078-.25.016-.25-.156z"
    ),
    "git": (
        "M23.546 10.93L13.067.452c-.604-.603-1.582-.603-2.188 0L8.708 2.627l2.76 2."
        "76c.645-.215 1.379-.07 1.889.441.516.515.658 1.258.438 1.9l2.658 2.66c.645"
        "-.223 1.387-.078 1.9.435.721.72.721 1.884 0 2.604-.719.719-1.881.719-2.6 0"
        "-.539-.541-.674-1.337-.404-1.996L12.86 8.955v6.525c.176.086.342.203.488.34"
        "8.713.721.713 1.883 0 2.6-.719.721-1.889.721-2.609 0-.719-.719-.719-1.879 "
        "0-2.598.182-.18.387-.316.605-.406V8.835c-.217-.091-.424-.222-.6-.401-.545-"
        ".545-.676-1.342-.396-2.009L7.636 3.7.45 10.881c-.6.605-.6 1.584 0 2.189l10"
        ".48 10.477c.604.604 1.582.604 2.186 0l10.43-10.43c.605-.603.605-1.582 0-2."
        "187"
    ),
}

# Shields.io for-the-badge definitions: (label, bg_color, fg_color, icon_key, width)
BADGES = [
    ("LINUX", "#FCC624", "#000000", "linux", 90),
    ("ARCH LINUX", "#1793D1", "#FFFFFF", "archlinux", 130),
    ("DOCKER", "#2496ED", "#FFFFFF", "docker", 102),
    ("C#", "#239120", "#FFFFFF", None, 44),
    ("PYTHON", "#3776AB", "#FFFFFF", "python", 102),
    ("BASH", "#4EAA25", "#FFFFFF", "bash", 84),
    ("GIT", "#F05032", "#FFFFFF", "git", 72),
]


def render_badges(start_x: int = 16, y: int = 14, gap: int = 4, height: int = 28) -> str:
    parts = []
    x = start_x
    for label, bg, fg, icon_key, bw in BADGES:
        icon_svg = ""
        if icon_key:
            scale = 14.0 / 24.0
            icon_svg = (
                f'<g transform="translate(10, {(height - 14) / 2:.1f}) scale({scale:.4f})">'
                f'<path d="{ICONS[icon_key]}" fill="{fg}"/>'
                f"</g>"
            )
            text_x = 10 + 14 + (bw - 24) / 2
        else:
            text_x = bw / 2

        parts.append(
            f'    <g transform="translate({x}, {y})">\n'
            f'      <rect width="{bw}" height="{height}" fill="{bg}"/>\n'
            f"      {icon_svg}\n"
            f'      <text x="{text_x:.1f}" y="{height / 2 + 3.8:.1f}" text-anchor="middle" '
            f'font-family="{FONT_BADGE}" font-size="10.5" font-weight="700" '
            f'letter-spacing="1.6" fill="{fg}">{label}</text>\n'
            f"    </g>"
        )
        x += bw + gap
    return "\n".join(parts)


def prepare_snake_inner(snake_svg_text: str) -> str:
    """Extract inner content of Platane/snk SVG and make empty grid cells semi-transparent."""
    # Extract viewBox from outer <svg>
    vb_match = re.search(r'viewBox="([^"]+)"', snake_svg_text)
    viewbox = vb_match.group(1) if vb_match else "-16 -32 880 192"

    # Strip outer <svg ...> and </svg>
    inner = re.sub(r"^<svg[^>]*>", "", snake_svg_text.strip(), count=1)
    inner = re.sub(r"</svg>\s*$", "", inner)

    # Make empty contribution cells slightly translucent so artwork shows through subtly
    inner = inner.replace("--ce:#161b22", "--ce:rgba(22,27,34,0.68)")
    inner = inner.replace("--c0:#161b22", "--c0:rgba(22,27,34,0.68)")

    return f'<svg x="20" y="232" width="880" height="192" viewBox="{viewbox}">{inner}</svg>'


def compose(bg_image_path: Path, snake_svg_path: Path, out_svg_path: Path) -> None:
    with Image.open(bg_image_path) as im:
        # Cover-crop 1920x1080 into 920x470 cleanly
        target_ratio = W / H
        src_w, src_h = im.size
        src_ratio = src_w / src_h
        if src_ratio > target_ratio:
            new_w = int(src_h * target_ratio)
            left = (src_w - new_w) // 2
            im = im.crop((left, 0, left + new_w, src_h))
        else:
            new_h = int(src_w / target_ratio)
            top = (src_h - new_h) // 2
            im = im.crop((0, top, src_w, top + new_h))

        im = im.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=86, optimize=True)
        b64_img = base64.b64encode(buf.getvalue()).decode("ascii")

    snake_svg_text = snake_svg_path.read_text(encoding="utf-8")
    snake_nested = prepare_snake_inner(snake_svg_text)
    badges_svg = render_badges(start_x=16, y=14, gap=4, height=28)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="YalvacRamazan GitHub Profile">
  <defs>
    <clipPath id="frame-clip">
      <rect width="{W}" height="{H}" rx="10"/>
    </clipPath>
    <linearGradient id="bg-scrim" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0d1117" stop-opacity="0.62"/>
      <stop offset="48%" stop-color="#0d1117" stop-opacity="0.56"/>
      <stop offset="100%" stop-color="#0d1117" stop-opacity="0.48"/>
    </linearGradient>
    <filter id="text-shadow" x="-5%" y="-10%" width="110%" height="130%">
      <feDropShadow dx="0" dy="1" stdDeviation="2" flood-color="#000000" flood-opacity="0.85"/>
    </filter>
  </defs>

  <g clip-path="url(#frame-clip)">
    <!-- Background artwork -->
    <image href="data:image/jpeg;base64,{b64_img}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice"/>

    <!-- Subtle dark wash for crisp readability -->
    <rect width="{W}" height="{H}" fill="url(#bg-scrim)"/>

    <!-- Badges row -->
{badges_svg}

    <!-- Top horizontal divider -->
    <line x1="16" y1="66" x2="{W - 16}" y2="66" stroke="#ffffff" stroke-opacity="0.22" stroke-width="1"/>

    <!-- About Me section -->
    <g filter="url(#text-shadow)">
      <text x="16" y="108" font-family="{FONT_SANS}" font-size="20" font-weight="600" fill="#ffffff">About Me</text>

      <text x="16" y="144" font-family="{FONT_SANS}" font-size="14.5" fill="#f0f6fc">
        <tspan x="16" dy="0">Focused on <tspan font-weight="700" fill="#ffffff">Python</tspan>, <tspan font-weight="700" fill="#ffffff">C#</tspan>, and <tspan font-weight="700" fill="#ffffff">mobile app development</tspan>. Experienced with Linux environments, particularly <tspan font-weight="700" fill="#ffffff">Arch Linux</tspan> systems,</tspan>
        <tspan x="16" dy="24">alongside containerization and scripting workflows.</tspan>
      </text>
    </g>

    <!-- Bottom horizontal divider -->
    <line x1="16" y1="196" x2="{W - 16}" y2="196" stroke="#ffffff" stroke-opacity="0.22" stroke-width="1"/>

    <!-- Contribution snake -->
    {snake_nested}

    <!-- Subtle outer border -->
    <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="none" stroke="#ffffff" stroke-opacity="0.14" stroke-width="1"/>
  </g>
</svg>
'''
    out_svg_path.parent.mkdir(parents=True, exist_ok=True)
    out_svg_path.write_text(svg, encoding="utf-8")
    print(f"Wrote {out_svg_path} ({out_svg_path.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bg", type=Path, required=True)
    parser.add_argument("--snake", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    compose(args.bg, args.snake, args.out)


if __name__ == "__main__":
    main()
