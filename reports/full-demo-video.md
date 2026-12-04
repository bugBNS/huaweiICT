# 完整演示视频（24 s）

## 文件

- `zhixun_demo_final_h264.mp4`（H.264，1280×720，24 s，无音轨）
- 在线：`http://60.204.175.190/media/zhixun_demo_full.mp4`
- 提交包文件名：`智巡卫士_完整演示_24s.mp4`
- 截图：`evidence/demo-video-live.png`

> 轨迹显示为了可读性只保留主叉车 f1 / 主行人 p1；历史 1.0 s 做曲线拟合，
> 预测 2.0 s 用最近 1 s 检测框中心做线性回归估速并画箭头；速度低于阈值
> （静止/抖动）不画预测线。HUD 的 TTC/间距/风险指数仍取 f1/p1 的地面米制
> 轨迹。视觉轨迹是像素空间演示，不能把它当成标定后的米制预测。

## 章节

1. 标题与链路：SDG 视频 → 检测 → 跟踪 → 标定 → 预测 → 风险 → 策略 → 复核；华为云服务标签。
2. 真实视频段（约 10 s）：
   - YOLO11n 微调权重检测 person/forklift；
   - IoU 跟踪 ID；
   - 黄色实线 = 1.8 s 历史轨迹；
   - 虚线 = 2.0 s CV 预测轨迹；
   - TTC / min clearance / 场景风险指数 HUD；
   - 风险热区和策略建议（KEEP / F_SLOW_75 / F_SLOW_50 / F_STOP）。
3. 前端截图：总览、策略对比、视频分析。
4. 总结：500 合成场景、63 测试、RDS/Redis/OBS/ECS 联调、ModelArts 已部署/联调中；明确仿真边界。

## 命令

```bash
python -m ml.detector.render_demo \
  --video <sdg_rgb.mp4> \
  --tracks reports/tracks_run13_ground.json \
  --calibration reports/calibration_run13_ceiling01.json \
  --out <demo.mp4> --ui <overview.png=标题> <strategy.png=标题>
```

## 边界

- 检测/跟踪来自真实推理，但视频内容是 SDG 合成仓库场景；
- 预测是 CV 基线，不是训练好的 Hetero-GRU；
- 风险指数/策略是仿真结果，不是真实事故率或真实控制指令；
- 视频仅提交 H.264 文件，不把原始 SDG 数据放进仓库。
