#!/usr/bin/env python3
"""Generate shields.io-style static SVG badges for Home Assistant custom integrations."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from xml.sax.saxutils import escape

ICONS: dict[str, tuple[str, str]] = {
    "github": (
        "0 0 24 24",
        (
            "M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385"
            ".6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61"
            "-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729"
            ".084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 "
            "3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 "
            "0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 "
            "3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 "
            "3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 "
            "1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 "
            "1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 "
            "17.592 24 12.297c0-6.627-5.373-12-12-12"
        ),
    ),
    "home-assistant": (
        "0 0 24 24",
        (
            "M22.939 10.627 13.061.749a1.505 1.505 0 0 0-2.121 0l-9.879 9.878"
            "C.478 11.21 0 12.363 0 13.187v9c0 .826.675 1.5 1.5 1.5h9.227"
            "l-4.063-4.062a2.034 2.034 0 0 1-.664.113c-1.13 0-2.05-.92-2.05-2.05"
            "s.92-2.05 2.05-2.05 2.05.92 2.05 2.05c0 .233-.041.456-.113.665"
            "l3.163 3.163V9.928a2.05 2.05 0 0 1-1.15-1.84c0-1.13.92-2.05 2.05-2.05"
            "s2.05.92 2.05 2.05a2.05 2.05 0 0 1-1.15 1.84v8.127l3.146-3.146"
            "A2.051 2.051 0 0 1 18 12.239c1.13 0 2.05.92 2.05 2.05s-.92 2.05-2.05 2.05"
            "c-.25 0-.488-.047-.709-.13L12.9 20.602v3.088h9.6c.825 0 1.5-.675 "
            "1.5-1.5v-9c0-.825-.477-1.977-1.061-2.561z"
        ),
    ),
}

NARROW_CHARS = set("iljtfrI1.,:;!'|()[]{}")
WIDE_CHARS = set("mwMWGOQD@#%&")


def _estimate_text_width(text: str) -> int:
    """Estimate Verdana 11px width in pixels cleanly without font metric deps."""
    width = 0.0
    for ch in text:
        if ch in NARROW_CHARS:
            width += 4.3
        elif ch in WIDE_CHARS:
            width += 9.4
        elif ch.isupper() or ch.isdigit():
            width += 7.2
        elif ch == " ":
            width += 4.0
        else:
            width += 6.4
    return max(12, round(width))


def render_badge_svg(
    label: str,
    message: str,
    color: str,
    *,
    label_color: str = "#555",
    icon: str | None = None,
) -> str:
    """Render a compact shields.io-compatible flat 20px SVG badge."""
    safe_label = escape(label)
    safe_msg = escape(message)
    safe_title = escape(f"{label}: {message}")
    safe_color = escape(color)
    safe_label_color = escape(label_color)

    icon_slot = 18 if icon and icon in ICONS else 0
    label_text_w = _estimate_text_width(label)
    msg_text_w = _estimate_text_width(message)

    left_w = label_text_w + 12 + icon_slot
    right_w = msg_text_w + 12
    total_w = left_w + right_w

    label_x10 = round((5 + icon_slot + (label_text_w / 2.0)) * 10)
    msg_x10 = round((left_w + (right_w / 2.0)) * 10)
    label_w10 = label_text_w * 10
    msg_w10 = msg_text_w * 10

    icon_svg = ""
    if icon and icon in ICONS:
        view_box, path_d = ICONS[icon]
        icon_svg = (
            f'  <svg x="5" y="3" width="14" height="14" viewBox="{escape(view_box)}" '
            'fill="#fff" aria-hidden="true">\n'
            f'    <path d="{escape(path_d)}"/>\n'
            "  </svg>\n"
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="20" '
        f'role="img" aria-label="{safe_title}">\n'
        f"  <title>{safe_title}</title>\n"
        '  <linearGradient id="s" x2="0" y2="100%">\n'
        '    <stop offset="0" stop-color="#bbb" stop-opacity=".1"/>\n'
        '    <stop offset="1" stop-opacity=".1"/>\n'
        "  </linearGradient>\n"
        '  <clipPath id="r">\n'
        f'    <rect width="{total_w}" height="20" rx="3" fill="#fff"/>\n'
        "  </clipPath>\n"
        '  <g clip-path="url(#r)">\n'
        f'    <rect width="{left_w}" height="20" fill="{safe_label_color}"/>\n'
        f'    <rect x="{left_w}" width="{right_w}" height="20" fill="{safe_color}"/>\n'
        f'    <rect width="{total_w}" height="20" fill="url(#s)"/>\n'
        "  </g>\n"
        f"{icon_svg}"
        '  <g fill="#fff" text-anchor="middle" '
        'font-family="Verdana,Geneva,DejaVu Sans,sans-serif" '
        'text-rendering="geometricPrecision" font-size="110">\n'
        f'    <text aria-hidden="true" x="{label_x10}" y="150" fill="#010101" '
        f'fill-opacity=".3" transform="scale(.1)" textLength="{label_w10}">{safe_label}</text>\n'
        f'    <text x="{label_x10}" y="140" transform="scale(.1)" '
        f'fill="#fff" textLength="{label_w10}">{safe_label}</text>\n'
        f'    <text aria-hidden="true" x="{msg_x10}" y="150" fill="#010101" '
        f'fill-opacity=".3" transform="scale(.1)" textLength="{msg_w10}">{safe_msg}</text>\n'
        f'    <text x="{msg_x10}" y="140" transform="scale(.1)" '
        f'fill="#fff" textLength="{msg_w10}">{safe_msg}</text>\n'
        "  </g>\n"
        "</svg>\n"
    )


def render_social_badge_svg(
    label: str,
    count: str,
    *,
    left_w: int | None = None,
    label_w10: int | None = None,
    label_x10: int | None = None,
) -> str:
    """Render a shields.io social-style GitHub SVG badge (Stars / Followers)."""
    safe_label = escape(label)
    safe_count = escape(count)
    safe_title = escape(f"{label}: {count}")
    _, github_path = ICONS["github"]

    if label_w10 is None:
        label_w10 = _estimate_text_width(label) * 10
    if left_w is None:
        left_w = round(label_w10 / 10) + 27
    if label_x10 is None:
        label_x10 = round((22 + (label_w10 / 20.0)) * 10)

    right_w = max(21, _estimate_text_width(count) + 10)
    gap = 6
    right_x = left_w + gap
    total_w = right_x + right_w + 1
    msg_x10 = round((right_x + (right_w / 2.0)) * 10)
    msg_w10 = max(10, _estimate_text_width(count)) * 10

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="20" '
        f'role="img" aria-label="{safe_title}">\n'
        f"  <title>{safe_title}</title>\n"
        '  <linearGradient id="a" x2="0" y2="100%">\n'
        '    <stop offset="0" stop-color="#fcfcfc" stop-opacity="0"/>\n'
        '    <stop offset="1" stop-opacity=".1"/>\n'
        "  </linearGradient>\n"
        '  <g stroke="#d5d5d5">\n'
        f'    <rect stroke="#d5d5d5" fill="#fcfcfc" x=".5" y=".5" width="{left_w}" height="19" rx="2"/>\n'
        f'    <rect stroke="none" fill="url(#a)" x=".5" y=".5" width="{left_w}" height="19" rx="2"/>\n'
        f'    <rect x="{right_x + 0.5}" y=".5" width="{right_w}" height="19" rx="2" fill="#fafafa"/>\n'
        f'    <rect x="{right_x}" y="7.5" width=".5" height="5" stroke="#fafafa"/>\n'
        f'    <path d="M{right_x + 0.5} 6.5 l-3 3v1 l3 3" fill="#fafafa"/>\n'
        "  </g>\n"
        '  <svg x="5" y="3" width="14" height="14" viewBox="0 0 24 24" fill="#181717" aria-hidden="true">\n'
        f'    <path d="{escape(github_path)}"/>\n'
        "  </svg>\n"
        '  <g fill="#333" text-anchor="middle" '
        'font-family="Helvetica Neue,Helvetica,Arial,sans-serif" '
        'text-rendering="geometricPrecision" font-weight="700" font-size="110">\n'
        f'    <text aria-hidden="true" x="{label_x10}" y="150" fill="#fff" transform="scale(.1)" textLength="{label_w10}">{safe_label}</text>\n'
        f'    <text x="{label_x10}" y="140" transform="scale(.1)" textLength="{label_w10}">{safe_label}</text>\n'
        f'    <text aria-hidden="true" x="{msg_x10}" y="150" fill="#fff" transform="scale(.1)" textLength="{msg_w10}">{safe_count}</text>\n'
        f'    <text x="{msg_x10}" y="140" transform="scale(.1)" textLength="{msg_w10}">{safe_count}</text>\n'
        "  </g>\n"
        "</svg>\n"
    )


def render_flat_square_star_svg(count: str) -> str:
    """Render a shields.io flat-square ⭐ | <count> SVG badge."""
    safe_count = escape(count)
    safe_title = escape(f"⭐: {count}")
    left_w = 21
    msg_w = max(7, _estimate_text_width(count))
    right_w = msg_w + 10
    total_w = left_w + right_w
    msg_x10 = round((left_w + (right_w / 2.0)) * 10)
    msg_w10 = msg_w * 10

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="20" '
        f'role="img" aria-label="{safe_title}">\n'
        f"  <title>{safe_title}</title>\n"
        '  <g shape-rendering="crispEdges">\n'
        f'    <rect width="{left_w}" height="20" fill="#555"/>\n'
        f'    <rect x="{left_w}" width="{right_w}" height="20" fill="#007ec6"/>\n'
        "  </g>\n"
        '  <g fill="#fff" text-anchor="middle" '
        'font-family="Verdana,Geneva,DejaVu Sans,sans-serif" '
        'text-rendering="geometricPrecision" font-size="110">\n'
        '    <text x="115" y="140" textLength="110" transform="scale(.1)">⭐</text>\n'
        f'    <text x="{msg_x10}" y="140" textLength="{msg_w10}" transform="scale(.1)">{safe_count}</text>\n'
        "  </g>\n"
        "</svg>\n"
    )


def generate_badges(
    out_dir: Path,
    *,
    version: str | None = None,
    installs: str | None = None,
    stars: str | None = None,
    followers: str | None = None,
    repo_stars: dict[str, int] | None = None,
    hacs_default: bool = True,
    profile_mode: bool = False,
    extra: str | None = None,
) -> list[Path]:
    """Generate static SVG badge files in `out_dir`."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    if profile_mode:
        gist_target = out_dir / "gist.svg"
        gist_target.write_text(render_badge_svg("Github", "Gist", "#007ec6", icon="github"), encoding="utf-8")
        written.append(gist_target)
        if followers is not None:
            fol_target = out_dir / "followers.svg"
            fol_target.write_text(
                render_social_badge_svg("Followers", followers, left_w=78, label_w10=510, label_x10=475),
                encoding="utf-8",
            )
            written.append(fol_target)
        if repo_stars:
            for repo_name, count in sorted(repo_stars.items()):
                star_target = out_dir / f"stars-{repo_name}.svg"
                star_target.write_text(render_flat_square_star_svg(str(count)), encoding="utf-8")
                written.append(star_target)
        return written

    specs = [
        ("hacs-integration.svg", "Marketplace", "Integration", "#41BDF5", None),
        ("belanja-coffee.svg", "Belanja", "Coffee", "#ca8a04", None),
    ]
    if hacs_default:
        specs.append(("hacs-default.svg", "Marketplace", "Default", "#41BDF5", None))
    if version:
        specs.append(("release.svg", "GitHub Release", version, "#007ec6", "github"))
    if installs:
        specs.append(("installs.svg", "Download Count", f"{installs} installs", "#41BDF5", "home-assistant"))
    if extra:
        parts = [p.strip() for p in extra.split("|")]
        if len(parts) == 4:
            specs.append((parts[0], parts[1], parts[2], parts[3], None))

    for filename, label, msg, color, icon in specs:
        target = out_dir / filename
        target.write_text(render_badge_svg(label, msg, color, icon=icon), encoding="utf-8")
        written.append(target)

    if stars is not None:
        stars_target = out_dir / "stars.svg"
        stars_target.write_text(
            render_social_badge_svg("Stars", stars, left_w=54, label_w10=270, label_x10=355),
            encoding="utf-8",
        )
        written.append(stars_target)

    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate static SVG badges for HA integrations.")
    parser.add_argument("--out-dir", required=True, help="Output directory for generated .svg badges.")
    parser.add_argument("--version", default="", help="Latest release tag (e.g. v0.4.10).")
    parser.add_argument("--installs", default="0", help="Active install count from HA Analytics.")
    parser.add_argument("--stars", default="0", help="GitHub repository star count.")
    parser.add_argument("--followers", default="", help="GitHub user follower count (profile mode).")
    parser.add_argument("--repo-stars-json", default="", help="JSON file mapping repo name to star count.")
    parser.add_argument("--profile", action="store_true", help="Generate profile badges (followers, gist).")
    parser.add_argument("--no-hacs-default", action="store_true", help="Omit hacs-default.svg.")
    parser.add_argument("--extra", default="", help="Optional extra badge 'filename|label|msg|color'.")
    args = parser.parse_args(argv)

    repo_stars = None
    if args.repo_stars_json.strip():
        repo_stars = json.loads(Path(args.repo_stars_json).read_text(encoding="utf-8"))

    written = generate_badges(
        Path(args.out_dir),
        version=args.version.strip() or None,
        installs=args.installs.strip() or "0",
        stars=args.stars.strip() or "0",
        followers=args.followers.strip() or "0",
        repo_stars=repo_stars,
        hacs_default=not args.no_hacs_default,
        profile_mode=args.profile,
        extra=args.extra.strip() or None,
    )
    for path in written:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
