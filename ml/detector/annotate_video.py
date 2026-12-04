"""Render person/forklift boxes and track IDs onto a video (A-02/A-03).

This is the visual evidence path for the demo: a real SDG RGB clip is sampled,
detected with the fine-tuned YOLO11n checkpoint, tracked with the IoU fallback,
and written as an annotated MP4 plus a frame-level JSON sidecar.

Usage:
  python -m ml.detector.annotate_video --model best.pt --video clip.mp4 \
      --out annotated.mp4 --json annotated.json --device cpu --stride 5 --max-frames 150
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2

from ml.detector.config import DEFAULT_CONF, DEFAULT_IMGSZ, DEFAULT_IOU, TARGET_CLASSES
from ml.tracker.iou_tracker import Detection as TrackDetection
from ml.tracker.iou_tracker import IoUTracker

COLORS = {"person": (80, 230, 120), "forklift": (0, 180, 255)}


def run(
    model_path: str,
    video_path: str,
    out_video: str,
    out_json: str,
    stride: int = 5,
    max_frames: int = 150,
    conf: float = DEFAULT_CONF,
    iou: float = DEFAULT_IOU,
    imgsz: int = DEFAULT_IMGSZ,
    device: str = "cpu",
    model_version: str | None = None,
) -> int:
    from ultralytics import YOLO

    model = YOLO(model_path)
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise FileNotFoundError(f"cannot open video: {video_path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    out_fps = max(1.0, fps / stride)
    writer = cv2.VideoWriter(
        out_video, cv2.VideoWriter_fourcc(*"mp4v"), out_fps, (width, height)
    )
    if not writer.isOpened():
        raise RuntimeError("cannot create output video writer")

    tracker = IoUTracker(iou_threshold=0.25, max_age=15)
    frames: list[dict] = []
    frame_idx = 0
    written = 0
    while written < max_frames:
        ok, frame = cap.read()
        if not ok:
            break
        if frame_idx % stride != 0:
            frame_idx += 1
            continue

        result = model.predict(
            source=frame, conf=conf, iou=iou, imgsz=imgsz, device=device, verbose=False
        )[0]
        detections: list[TrackDetection] = []
        if result.boxes is not None:
            for box in result.boxes:
                name = str(model.names.get(int(box.cls.item()), int(box.cls.item())))
                if name not in TARGET_CLASSES:
                    continue
                x1, y1, x2, y2 = [float(v) for v in box.xyxy[0].tolist()]
                detections.append(
                    TrackDetection(name, x1, y1, x2, y2, float(box.conf.item()))
                )

        timestamp_ms = int(round(frame_idx / fps * 1000))
        track_points = tracker.update(detections, timestamp_ms, width, height)
        # Draw current matched detections with the tracker's IDs.  A point is
        # observed=true when the detector saw it in this sampled frame.
        frame_rows = []
        for point in track_points:
            if not point.observed or point.bbox is None:
                continue
            # Find the track id by matching the point's bbox to tracker tracks.
            track_id = "?"
            for track in tracker.tracks():
                if track.points and track.points[-1] is point:
                    track_id = track.track_id
                    break
            cls = "person" if track_id.startswith("p") else "forklift"
            color = COLORS[cls]
            x1, y1, x2, y2 = int(point.bbox.x1), int(point.bbox.y1), int(point.bbox.x2), int(point.bbox.y2)
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
            label = f"{cls}#{track_id} {point.conf or 0:.2f}"
            cv2.putText(frame, label, (x1, max(24, y1 - 8)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2, cv2.LINE_AA)
            frame_rows.append({
                "track_id": track_id,
                "class": cls,
                "conf": round(float(point.conf or 0), 4),
                "bbox": [round(x1, 1), round(y1, 1), round(x2, 1), round(y2, 1)],
            })

        writer.write(frame)
        frames.append({"frame_index": frame_idx, "timestamp_ms": timestamp_ms,
                       "detections": frame_rows})
        written += 1
        frame_idx += 1

    cap.release()
    writer.release()
    Path(out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(out_json).write_text(
        json.dumps({
            "schema_version": "1.0.0",
            "video": Path(video_path).name,
            "fps": round(out_fps, 3),
            "source_fps": round(fps, 3),
            "stride": stride,
            "model_version": model_version or Path(model_path).stem,
            "tracker": "iou-fallback",
            "frames": frames,
        }, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description="生成带检测框/轨迹 ID 的视频")
    parser.add_argument("--model", required=True)
    parser.add_argument("--video", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--json", required=True)
    parser.add_argument("--stride", type=int, default=5)
    parser.add_argument("--max-frames", type=int, default=150)
    parser.add_argument("--conf", type=float, default=DEFAULT_CONF)
    parser.add_argument("--iou", type=float, default=DEFAULT_IOU)
    parser.add_argument("--imgsz", type=int, default=DEFAULT_IMGSZ)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--model-version", default=None)
    args = parser.parse_args()
    n = run(args.model, args.video, args.out, args.json, args.stride, args.max_frames,
            args.conf, args.iou, args.imgsz, args.device, args.model_version)
    print(f"frames={n} -> {args.out}")


if __name__ == "__main__":
    main()
