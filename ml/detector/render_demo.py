"""Render a full project demo video from A-02/A-03/A-04/A-05 artifacts.

The centrepiece is the SDG RGB clip with:
  - YOLO/IoU detection boxes and track IDs (from tracks_run13_ground.json)
  - last 1.8 s historical trail
  - 2.0 s CV predicted trajectory (A-05 baseline)
  - TTC / clearance / scene risk HUD and a projected risk hotspot
  - simulation strategy suggestion (not a real control command)

Then it appends stills of the deployed frontend so the video shows the whole
project, not only the detector.
"""

from __future__ import annotations

import argparse
import json
import math
from bisect import bisect_right
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from sim.risk.geometry import circle_rect_clearance

FONT_PATH = 'C:/Windows/Fonts/msyh.ttc'
W, H = 1280, 720


def font(size: int):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except OSError:
        return ImageFont.load_default()


def g2p(matrix: np.ndarray, x: float, y: float, sx: float, sy: float):
    v = matrix @ np.array([x, y, 1.0])
    if abs(v[2]) < 1e-9:
        return None
    return float(v[0] / v[2] * sx), float(v[1] / v[2] * sy)


def smooth_points(points, window: int = 5):
    if len(points) < 3:
        return points
    out = []
    for i in range(len(points)):
        lo, hi = max(0, i - window // 2), min(len(points), i + window // 2 + 1)
        xs = [p[0] for p in points[lo:hi]]
        ys = [p[1] for p in points[lo:hi]]
        out.append((sum(xs) / len(xs), sum(ys) / len(ys)))
    return out


def fit_curve(points, samples: int = 24):
    """Fit a low-order smooth curve; used only for the visual history trail."""
    if len(points) < 4:
        return points
    arr = np.asarray(points, dtype=float)
    k = np.arange(len(arr), dtype=float)
    try:
        cx = np.polyfit(k, arr[:, 0], 2)
        cy = np.polyfit(k, arr[:, 1], 2)
        grid = np.linspace(0, len(arr) - 1, samples)
        return list(zip(np.polyval(cx, grid), np.polyval(cy, grid)))
    except Exception:
        return points


def arrowhead(draw: ImageDraw.ImageDraw, end, angle: float, fill, size: int = 16):
    x, y = end
    for delta in (-0.42, 0.42):
        draw.line([(x, y), (x - size * math.cos(angle + delta), y - size * math.sin(angle + delta))],
                  fill=fill, width=4)


def dashed(draw: ImageDraw.ImageDraw, points, fill, width=3, dash=12, gap=8):
    if len(points) < 2:
        return
    carry = 0.0
    on = True
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        seg = math.hypot(x2 - x1, y2 - y1)
        if seg <= 0:
            continue
        pos = 0.0
        while pos < seg:
            step = min((dash if on else gap) - carry, seg - pos)
            a = pos / seg
            b = (pos + step) / seg
            if on:
                draw.line([(x1 + (x2 - x1) * a, y1 + (y2 - y1) * a),
                           (x1 + (x2 - x1) * b, y1 + (y2 - y1) * b)], fill=fill, width=width)
            pos += step
            carry += step
            if carry >= (dash if on else gap):
                carry = 0.0
                on = not on


class Track:
    def __init__(self, raw):
        self.track_id = raw['track_id']
        self.cls = raw['class']
        self.points = sorted(raw['points'], key=lambda p: p['timestamp_ms'])
        self.times = [p['timestamp_ms'] for p in self.points]

    def at(self, t: int):
        i = bisect_right(self.times, t) - 1
        if i < 0 or t - self.times[i] > 1200:
            return None
        return self.points[i]

    def history(self, t: int, window_ms: int = 1800):
        return [p for p in self.points if t - window_ms <= p['timestamp_ms'] <= t]

    def velocity(self, t: int):
        i = bisect_right(self.times, t) - 1
        if i < 1:
            return 0.0, 0.0
        a = self.points[max(0, i - 5)]
        b = self.points[i]
        dt = max((b['timestamp_ms'] - a['timestamp_ms']) / 1000.0, 1e-3)
        return (b['x'] - a['x']) / dt, (b['y'] - a['y']) / dt

    def future(self, t: int, horizon_s: float = 2.0, dt_s: float = 0.1):
        p = self.at(t)
        if p is None:
            return []
        vx, vy = self.velocity(t)
        return [(p['x'] + vx * k * dt_s, p['y'] + vy * k * dt_s)
                for k in range(1, int(horizon_s / dt_s) + 1)]

    def pixel_history(self, t: int, window_ms: int = 1800):
        rows = [p for p in self.points if t - window_ms <= p['timestamp_ms'] <= t and p.get('center')]
        # Native 30 fps bbox centres carry detector jitter; sample at 10 fps
        # before drawing the visible trail.
        return [tuple(p['center']) for p in rows[::3]]

    def pixel_velocity(self, t: int):
        rows = [p for p in self.points if t - 1000 <= p['timestamp_ms'] <= t and p.get('center')]
        if len(rows) < 3:
            return 0.0, 0.0
        ts = np.array([p['timestamp_ms'] / 1000.0 for p in rows])
        xs = np.array([p['center'][0] for p in rows])
        ys = np.array([p['center'][1] for p in rows])
        # Least-squares slope is much less sensitive to bbox jitter than a
        # two-point difference.
        vx = float(np.polyfit(ts, xs, 1)[0])
        vy = float(np.polyfit(ts, ys, 1)[0])
        return vx, vy

    def pixel_future(self, t: int, horizon_s: float = 2.0, dt_s: float = 0.1):
        p = self.at(t)
        if p is None or not p.get('center'):
            return []
        vx, vy = self.pixel_velocity(t)
        return [(p['center'][0] + vx * k * dt_s, p['center'][1] + vy * k * dt_s)
                for k in range(1, int(horizon_s / dt_s) + 1)]


def risk_for(tracks: dict[str, Track], t: int):
    forklifts = [tr for tr in tracks.values() if tr.cls == 'forklift' and tr.at(t)]
    persons = [tr for tr in tracks.values() if tr.cls == 'person' and tr.at(t)]
    best = None
    for f in forklifts:
        fp = f.at(t)
        fvx, fvy = f.velocity(t)
        heading = math.atan2(fvy, fvx)
        f_future = f.future(t)
        for p in persons:
            p_future = p.future(t)
            for k, ((fx, fy), (px, py)) in enumerate(zip(f_future, p_future)):
                clearance = circle_rect_clearance(px, py, fx, fy, heading)
                distance = math.hypot(px - fx, py - fy)
                if best is None or clearance < best[0]:
                    speed = math.hypot(fvx, fvy) + 0.05
                    best = (clearance, distance / speed, fx, fy, px, py, (k + 1) * 0.1)
    if best is None:
        return None
    clearance, ttc, fx, fy, px, py, t_ahead = best
    clearance = max(0.0, clearance)
    risk = max(0.0, min(1.0, 0.65 * (1 - clearance / 3.0) + 0.35 * (1 - min(ttc, 4.0) / 4.0)))
    return {
        'clearance': clearance, 'ttc': ttc, 'risk': risk,
        'x': (fx + px) / 2, 'y': (fy + py) / 2, 't_ahead': t_ahead,
    }


def draw_video_frame(frame, t, tracks, H_inv, sx, sy):
    image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).convert('RGBA')
    overlay = Image.new('RGBA', image.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    colors = {'person': (67, 230, 160, 255), 'forklift': (255, 196, 92, 255)}
    for tr in tracks.values():
        p = tr.at(t)
        if p is None:
            continue
        color = colors[tr.cls]
        # Use bbox centres for the visible trail; ground->pixel projections from
        # fragmented tracks were noisy and made the demo look chaotic.
        pts = [(x * sx, y * sy) for x, y in tr.pixel_history(t, 1000)]
        pts = fit_curve(pts, samples=24)
        if len(pts) >= 2:
            d.line(pts, fill=(color[0], color[1], color[2], 75), width=2)
        vx, vy = tr.pixel_velocity(t)
        speed = math.hypot(vx, vy) * max(sx, sy)
        fut = [(x * sx, y * sy) for x, y in tr.pixel_future(t)]
        fut = smooth_points(fut, 3)
        if len(fut) >= 2 and speed >= 18:
            dashed(d, [pts[-1] if pts else fut[0]] + fut, color, width=4)
            arrowhead(d, fut[-1], math.atan2(fut[-1][1] - fut[-2][1], fut[-1][0] - fut[-2][0]), color)
            d.ellipse([fut[-1][0] - 6, fut[-1][1] - 6, fut[-1][0] + 6, fut[-1][1] + 6], fill=color)
            d.text((fut[-1][0] + 8, fut[-1][1] - 26),
                   '预测 2s', fill=color, font=font(18))
        b = p.get('bbox')
        if b:
            x1, y1, x2, y2 = b['x1'] * sx, b['y1'] * sy, b['x2'] * sx, b['y2'] * sy
            d.rectangle([x1, y1, x2, y2], outline=color, width=4)
            conf = p.get('conf')
            label = f"{tr.cls}#{tr.track_id}" + (f" {conf:.2f}" if conf is not None else "")
            d.text((x1 + 2, max(28, y1 - 29)), label, fill=color, font=font(23))

    risk = risk_for(tracks, t)
    if risk:
        f = tracks.get('f1').at(t) if tracks.get('f1') else None
        p = tracks.get('p1').at(t) if tracks.get('p1') else None
        if f and p and f.get('center') and p.get('center'):
            cx = (f['center'][0] + p['center'][0]) / 2 * sx
            cy = (f['center'][1] + p['center'][1]) / 2 * sy
            r = 40 + 90 * risk['risk']
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 70, 90, int(35 + 80 * risk['risk'])))
            d.text((cx - 58, cy - 12), '风险热区（仿真）', fill=(255, 210, 210, 255), font=font(20))

    # HUD top
    d.rectangle([0, 0, W, 54], fill=(5, 13, 24, 205))
    d.text((20, 12), '智巡卫士 2.0  ·  检测 / 跟踪 / 轨迹预测 / 风险', fill=(235, 245, 255, 255), font=font(26))
    d.text((W - 210, 15), f't={t/1000:05.2f}s', fill=(53, 211, 255, 255), font=font(22))

    # HUD bottom
    d.rectangle([0, H - 150, W, H], fill=(5, 13, 24, 218))
    if risk:
        strategy = 'F_STOP / 人工复核' if risk['risk'] > 0.78 else (
            'F_SLOW_50' if risk['risk'] > 0.55 else ('F_SLOW_75' if risk['risk'] > 0.35 else 'KEEP'))
        d.text((20, H - 138), f"TTC {min(risk['ttc'], 9.99):.2f}s   min clearance {risk['clearance']:.2f}m", fill=(53, 211, 255, 255), font=font(24))
        d.text((20, H - 104), f"场景风险指数 {risk['risk']:.2f}   |   仿真建议 {strategy}", fill=(255, 196, 92, 255), font=font(24))
    else:
        d.text((20, H - 122), '当前无有效冲突 / 风险不适用', fill=(143, 168, 196, 255), font=font(24))
    d.text((20, H - 62), '实线=历史轨迹 1.0s  ·  虚线=CV 预测 2s  ·  风险指数不是事故概率  ·  策略不直接控制设备', fill=(143, 168, 196, 255), font=font(18))
    return cv2.cvtColor(np.array(Image.alpha_composite(image, overlay).convert('RGB')), cv2.COLOR_RGB2BGR)


def slide(title, subtitle, lines, footer=''):
    image = Image.new('RGB', (W, H), (6, 16, 30))
    d = ImageDraw.Draw(image)
    d.rectangle([0, 0, W, 9], fill=(53, 211, 255))
    d.text((70, 120), title, fill=(235, 245, 255), font=font(44))
    d.text((70, 190), subtitle, fill=(53, 211, 255), font=font(25))
    y = 285
    for line in lines:
        d.text((76, y), line, fill=(185, 205, 225), font=font(24))
        y += 48
    if footer:
        d.text((70, H - 72), footer, fill=(143, 168, 196), font=font(20))
    return cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)


def still(path, caption):
    image = Image.open(path).convert('RGB')
    image.thumbnail((W, H - 100))
    canvas = Image.new('RGB', (W, H), (6, 16, 30))
    canvas.paste(image, ((W - image.width) // 2, 80 + (H - 100 - image.height) // 2))
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, W, 62], fill=(5, 13, 24))
    d.text((26, 16), caption, fill=(235, 245, 255), font=font(27))
    return cv2.cvtColor(np.array(canvas), cv2.COLOR_RGB2BGR)


def render(video_path, tracks_path, calibration_path, out_path, ui_paths):
    data = json.loads(Path(tracks_path).read_text(encoding='utf-8'))
    all_tracks = {raw['track_id']: Track(raw) for raw in data['tracks']}
    # Keep the main forklift/pedestrian pair; fragmented short tracks made the
    # video unreadable and were not used by the risk pair anyway.
    tracks = {k: v for k, v in all_tracks.items() if k in {'f1', 'p1'}}
    calib = json.loads(Path(calibration_path).read_text(encoding='utf-8'))
    Hmat = np.array(calib['homography_pixel_to_ground'], dtype=float)
    H_inv = np.linalg.inv(Hmat)
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise FileNotFoundError(video_path)
    src_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    src_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    sx, sy = W / src_w, H / src_h
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    writer = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*'mp4v'), 10.0, (W, H))

    for _ in range(25):
        writer.write(slide('智巡卫士 2.0', '仓储叉车—行人时空风险预测与反事实干预决策',
                           ['真实 SDG 视频 → 检测 → 跟踪 → 地面标定 → 轨迹预测',
                            '→ TTC/间距风险场 → 6 策略反事实推演 → 人工复核',
                            '华为云：CodeArts / RDS / Redis / OBS / ECS / ModelArts'],
                           '仿真数据 · 风险指数不是事故概率 · 策略不直接控制设备'))
    frame_idx = 0
    written = 0
    while written < 100:
        ok, frame = cap.read()
        if not ok:
            break
        if frame_idx % 3 != 0:
            frame_idx += 1
            continue
        frame = cv2.resize(frame, (W, H))
        t = int(round(frame_idx / fps * 1000))
        writer.write(draw_video_frame(frame, t, tracks, H_inv, sx, sy))
        frame_idx += 1
        written += 1
    cap.release()
    # Frontend stills: overview, risk/strategy. Paths are optional.
    for path, caption in ui_paths:
        if Path(path).exists():
            image = still(path, caption)
            for _ in range(30):
                writer.write(image)
    for _ in range(25):
        writer.write(slide('从想法到应用', '检测事实 → 模型预测 → 仿真推演 → 人工复核',
                           ['500 个合成场景批量实验：风险降低均值 0.6656，延误均值 1.45 s',
                            '63 个 pytest 通过；前端 5 个路由实测；RDS/Redis/OBS/ECS 已联调',
                            'ModelArts 自定义推理服务已部署；演示材料明确标注仿真边界'],
                           '智巡卫士 2.0 · BUG避难所 · 桂林电子科技大学'))
    writer.release()
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--video', required=True)
    parser.add_argument('--tracks', default='reports/tracks_run13_ground.json')
    parser.add_argument('--calibration', default='reports/calibration_run13_ceiling01.json')
    parser.add_argument('--out', required=True)
    parser.add_argument('--ui', nargs='*', default=[])
    args = parser.parse_args()
    ui_paths = []
    for item in args.ui:
        if '=' in item:
            path, caption = item.split('=', 1)
            ui_paths.append((path, caption))
    print(render(args.video, args.tracks, args.calibration, args.out, ui_paths))


if __name__ == '__main__':
    main()
