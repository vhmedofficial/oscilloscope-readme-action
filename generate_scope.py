#!/usr/bin/env python3
import argparse
import datetime
import html
import math
from pathlib import Path


def build_points(waveform: str, freq: float, duty: float, width: int, mid_y: float, amp: float) -> str:
    pts = []
    for x in range(0, width + 1, 4):
        phase = (x / width) * freq
        frac = phase % 1.0
        if waveform == "pwm":
            y_norm = 1.0 if frac < (duty / 100.0) else -1.0
        elif waveform == "triangle":
            y_norm = 1.0 - 4.0 * abs(frac - 0.5)
        elif waveform == "otdr":
            t = x / width
            spike = math.exp(-((t - 0.62) * 32.0) ** 2) * 1.45
            y_norm = (0.45 - t * 0.65) + spike if t < 0.68 else -0.82
        else:
            y_norm = math.sin(phase * 2.0 * math.pi)
        y = mid_y - y_norm * amp
        pts.append(f"{x},{y:.1f}")
    return " ".join(pts)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--title", default="LAB TELEMETRY // OSCILLOSCOPE")
    p.add_argument("--subtitle", default="ROS 2 • KiCad • ESP32 • MCP")
    p.add_argument("--waveform", default="sine", choices=["sine", "pwm", "triangle", "otdr"])
    p.add_argument("--frequency", type=float, default=3.0)
    p.add_argument("--duty", type=float, default=45.0)
    p.add_argument("--accent", default="#34d399")
    p.add_argument("--output", default="telemetry.svg")
    args = p.parse_args()

    w, h = 840, 210
    grid_lines = []
    for gx in range(40, w, 60):
        grid_lines.append(f'<line x1="{gx}" y1="36" x2="{gx}" y2="174" stroke="#112a22" stroke-width="1"/>')
    for gy in range(48, 174, 30):
        grid_lines.append(f'<line x1="20" y1="{gy}" x2="{w-20}" y2="{gy}" stroke="#112a22" stroke-width="1"/>')

    pts = build_points(args.waveform, max(1.0, min(8.0, args.frequency)), args.duty, w - 40, 105.0, 48.0)
    now_utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    title = html.escape(args.title)
    subtitle = html.escape(args.subtitle)
    accent = html.escape(args.accent)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}">
  <defs>
    <filter id="glow"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <style>
      .m {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12px; }}
      .trace {{ stroke-dasharray: 1200; stroke-dashoffset: 1200; animation: sweep 3.2s linear infinite; }}
      @keyframes sweep {{ 0% {{ stroke-dashoffset: 1200; }} 75% {{ stroke-dashoffset: 0; }} 100% {{ stroke-dashoffset: 0; }} }}
    </style>
  </defs>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="10" fill="#07110d" stroke="#1b3a2e" stroke-width="1.5"/>
  <rect x="20" y="36" width="{w-40}" height="138" rx="6" fill="#040b08" stroke="#16382b"/>
  {''.join(grid_lines)}
  <line x1="20" y1="105" x2="{w-20}" y2="105" stroke="#1e4d3b" stroke-dasharray="5 5"/>
  <g transform="translate(20,0)">
    <polyline points="{pts}" fill="none" stroke="{accent}" stroke-opacity="0.25" stroke-width="2"/>
    <polyline class="trace" points="{pts}" fill="none" stroke="{accent}" stroke-width="2.4" filter="url(#glow)"/>
  </g>
  <circle cx="28" cy="20" r="4.5" fill="{accent}"/>
  <text x="40" y="24" class="m" fill="#e6edf3" font-weight="700">{title}</text>
  <text x="{w-20}" y="24" text-anchor="end" class="m" fill="#38bdf8">{subtitle}</text>
  <text x="20" y="196" class="m" fill="#94a3b8">MODE: {args.waveform.upper()}  |  FREQ: {args.frequency:.1f}x  |  DUTY: {args.duty:.0f}%</text>
  <text x="{w-20}" y="196" text-anchor="end" class="m" fill="#64748b">UPDATED: {now_utc}</text>
</svg>
'''
    Path(args.output).write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
