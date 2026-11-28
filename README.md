# LiDAR 点云处理：地面滤波与树木提取

对机载 LiDAR 点云做两个最基础的点云任务：用 **CSF** 分离地面点与非地面点，用 **DBSCAN** 从非地面点里提取树木，并用 **Open3D** 做三维可视化。

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Open3D](https://img.shields.io/badge/Open3D-3D%20Visualization-1F9CF0)
![scikit-learn](https://img.shields.io/badge/scikit--learn-DBSCAN-F7931E?logo=scikitlearn&logoColor=white)
![CSF](https://img.shields.io/badge/CSF-Cloth%20Simulation%20Filter-6B8E23)
![Type](https://img.shields.io/badge/Type-Learning%20Project-lightgrey)

## 项目简介

一条从“原始 LAS”到“树木点云”的处理链：

```text
LAS 点云
  ├─ CSF 布料模拟滤波 ──→ 地面点 / 非地面点（灰 / 绿）
  └─ 高程分位过滤 + DBSCAN ──→ 树木点云 + 粗略株数（灰 / 绿）
```

- **`CSF_pc_class.py`**：完整的地面滤波流程，输出点数统计并弹出 Open3D 窗口。
- **`DBSCAN_pc_class.py`**：先按高程去掉地面，再在 XY 平面聚类，保留成规模的簇作为树木。
- **`tree_cloud.py`**：早期实验代码（合成点云、直方图估地面、DBSCAN 聚类），保留为注释，方便对照思路演进。

## 数据

| 项目 | 说明 |
| --- | --- |
| 文件 | `tree_cloud.las` |
| 来源 | OpenTopography 公开林地 LiDAR 点云 |
| 场景 | 森林 |
| 密度 | 平均体密度约 1.98 点/m³，平均面密度约 136 点/m² |
| 格式 | LAS（`laspy` 读取） |

点云文件较大，**不入库**；CSF 运行产生的中间文件 `cloth_nodes.txt`（约 34 MB）同样被 `.gitignore` 排除。

## 快速开始

```bash
git clone https://github.com/mmmhhc/lidar-pointcloud.git
cd lidar-pointcloud
pip install -r requirements.txt
```

> CSF 的 Python 绑定包名是 `cloth-simulation-filter`，安装后 `import CSF`。它在 Windows 上依赖 C++ 构建工具，如果安装失败，先装 Visual Studio 的「C++ 桌面开发」工作负载。

**地面滤波**

```bash
python CSF_pc_class.py
```

终端打印原始点数、地面点数、非地面点数，并弹出 Open3D 窗口：灰色为地面，绿色为地物。

**树木提取**

```bash
python DBSCAN_pc_class.py
```

终端打印高程过滤后点数、连通性过滤后点数、粗略树木数量，并弹出灰色原始点云 + 绿色树木点云。

两个脚本里的 `.las` 路径都是作者本机的绝对路径，运行前需要改成自己的路径。

## 方法说明

### CSF 地面滤波

CSF（Cloth Simulation Filter）把地面想象成一块布，从点云上方倒扣下来：布料落到地面后，贴近布面的点判为地面，明显高于布面的点判为地物。

| 参数 | 取值 | 含义 |
| --- | --- | --- |
| `bSloopSmooth` | `True` | 开启布料平滑，适合起伏平缓的地形 |
| `cloth_resolution` | `0.1` | 布料网格边长（米），越小越能保留细节，计算量越大 |
| `class_threshold` | `0.5` | 点到布料表面的距离阈值，超过判为非地面 |
| `rigidness` | `1` | 布料刚性，1 适合平坦地形，2–3 适合陡坡 |
| `time_step` | `0.65` | 模拟时间步长，官方推荐 0.4–0.8 |
| `interations` | `500` | 最大迭代次数（库中属性名即为 `interations`） |

每个参数的物理意义、调大调小分别会发生什么，见 [`notes/CSF参数解释.txt`](notes/CSF参数解释.txt)。

### DBSCAN 树木提取

```text
1. 取 Z 的 20% 分位数作为地面高度 ground_z
2. 保留 z > ground_z + 2 m 的点作为候选
3. 对候选点的 XY 坐标做 DBSCAN（eps = 1.0 m，min_samples = 100）
4. 丢弃噪声点（label = -1），保留点数 > 50 的簇
5. 每个簇视为一棵树，输出点数与株数
```

为什么在 XY 平面聚类：同一棵树的冠层在水平方向连续、在垂直方向跨度很大，用三维距离容易把一棵树拆成多簇；投影到平面后，树与树之间的间隔反而更容易分开。

## 目录结构

```text
lidar-pointcloud/
├── README.md
├── requirements.txt
├── .gitignore
├── CSF_pc_class.py       # CSF 地面点滤波
├── DBSCAN_pc_class.py    # 高程过滤 + DBSCAN 树木提取
├── tree_cloud.py         # 早期实验（合成点云 / 直方图 / 聚类）
└── notes/                # 学习过程中的原始笔记
    ├── CSF参数解释.txt
    ├── CSF学习经验教训.txt
    ├── 点云学习笔记.txt
    ├── PCL安装.txt
    ├── c++.txt
    ├── 零碎注意事项.txt
    ├── PyCharm迁移备忘.txt
    └── 快速索引.txt
```

## 笔记

`notes/` 是学习时随手记的原始文本，不是正式文档，但保留了当时的思考过程：

- **CSF参数解释**：逐个参数讲清物理意义、取值影响与调参方向。
- **CSF学习经验教训**：参数试错过程中踩过的坑。
- **点云学习笔记**：体素降采样原理、PCD/LAS 格式转换等。
- **PCL安装**：PCL 1.12 + VS2017 的包含目录、库目录、附加依赖项配置。
- **零碎注意事项**：CSF 安装（`pip install cloth-simulation-filter`）、Conda 环境、镜像源等。

## 已知限制

- 路径硬编码，没有命令行参数，换数据要改源码。
- CSF 参数按这一片林地调过；换地形（陡坡、城市）需要重新试 `cloth_resolution` 与 `rigidness`。
- DBSCAN 的 `eps` / `min_samples` 只对当前数据有效；树冠重叠时会把两棵树并成一棵，稀疏小树又容易被当成噪声。
- 两条流程是独立的：DBSCAN 脚本用高程分位估地面，没有复用 CSF 的地面点结果。
- 没有输出分类后的 LAS，结果只能在 Open3D 窗口里看。

## 后续计划

- [ ] 把 CSF 的地面点插值成 DTM，再用「点高 − 地面高」得到 CHM
- [ ] 用分水岭或区域生长做单木分割，替代「一簇一棵树」的粗略计数
- [ ] 将分类结果写回 LAS 的 `classification` 字段，方便在 CloudCompare 中检查
- [ ] 用 `argparse` 暴露参数，支持批量处理
- [ ] 尝试 `open3d` 的体素降采样与法线估计，改善大规模点云的显示性能

## 说明

- 数据来源：OpenTopography 公开 LiDAR 点云。
- 本项目为个人学习记录，未指定开源协议；转载请注明出处。
