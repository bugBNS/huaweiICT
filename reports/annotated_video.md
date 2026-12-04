# 视频检测回放报告（A-02 / A-03 / C-04）

## 结果

- 输入：SDG Warehouse `run_13` 的 `ceiling_01.rgb.mp4`（1920×1080，30 fps，10 s；原始视频不入库）
- 检测：`runs/detect/.../sdg_yolo11n/weights/best.pt`，YOLO11n 微调权重；CPU，imgsz 640
- 跟踪：IoU 跟踪兜底（不是 ByteTrack）
- 抽帧：stride=3，输出 100 帧；直接画框 + `person#pN` / `forklift#fN` + confidence
- 部署：`/media/zhixun_sample_annotated.mp4`，前端“视频分析”页内嵌播放
- 截图：`evidence/analysis-video-live.png`

## 指标口径

- 该权重在 A-02 单 run smoke 中：mAP50 0.8602、mAP50-95 0.5843；
  同一 run 不同相机，**不是泛化测试集指标**；
- 本视频只验证“真实视频逐帧检测→跟踪→视频上画框”的链路，不宣称真实工厂精度；
- RTMDet 仍是目标后端，但当前 torch/mmcv 兼容性受限，报告明确写 YOLO11n fallback。

## 命令

```bash
python -m ml.detector.annotate_video \
  --model runs/detect/runs/detect/sdg_yolo11n/weights/best.pt \
  --video <sdg_rgb.mp4> \
  --out <annotated.mp4> --json <annotated.json> \
  --stride 3 --max-frames 150 --device cpu --imgsz 640
```

## 边界

- 这是 SDG 合成仓库视频，不是真实工厂拍摄；页面标注“SDG 仓库仿真视频”。
- 任意用户上传视频的在线逐帧推理还没接上；当前是离线生成的样例回放。
- 前端不会用动画伪造检测框；框来自上面的真实推理输出。
