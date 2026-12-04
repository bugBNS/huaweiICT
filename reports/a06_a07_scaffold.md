# A-06 / A-07 模型脚手架

## 已实现

- `ml/predictor/hetero_gru.py`：类别嵌入 + GRU + K 分支轨迹头 + 每点 log-variance 头；
- `predict_with_uncertainty`：按 mode 权重合成均值轨迹与每点标准差；
- `ml/predictor/train_hetero_gru.py`：合成数据训练 smoke；
- `ml/predictor/uncertainty.py`：不确定性摘要，不使用“事故概率”措辞；
- `tests/unit/test_hetero_gru.py`：形状、权重归一、std > 0。

## 未完成 / 未验证

- **没有训练真实数据，没有 ADE/FDE 指标**；
- 没有和 CV/CA 基线做对比；
- 没有接入 API/前端（当前 API 仍用 CV baseline）；
- 不确定性是模型 log-variance，不是校准概率。

A-06/A-07 是 P1；P0 风险/策略/API 链路优先。不要把本脚手架写成“已训练模型”。
