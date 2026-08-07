# 硬件感知联邦学习实验

第一阶段用 Flower + PyTorch 做仿真，不使用复杂芯片级仿真器。

目标：

1. 构造 non-IID 客户端数据。
2. 给客户端分配异构设备画像。
3. 比较 FedAvg/FedProx 和硬件感知客户端选择。
4. 加入轻量模型宽度或量化级别分配。
5. 输出准确率、通信量、估计轮时延、估计能耗、公平性指标。

优先用 `configs/fl_hardware_baseline.yaml` 管实验参数。

