# 基于DBSCAN的LiDAR树木提取
# 简介
# 从LiDAR点云中提取树木点云，输出树木位置和三维可视化结果。
# 方法
# 高程过滤：取Z轴20%分位数作为地面高度，保留高于地面2m的点
# DBSCAN聚类：基于XY平面聚类（eps=1.0m，min_samples=100），去除噪声
# 树木筛选：保留点数 > 50 的簇，标记为树木
# 技术栈
# Python · laspy · Open3D · scikit-learn(DBSCAN)

import laspy
import numpy as np
import open3d as o3d
import matplotlib.pyplot as plt
from sklearn.neighbors import KDTree
from sklearn.cluster import DBSCAN

# #一、数据读取与基础统计
# #这段是你最初的数据读取和转换：用 laspy 读 .las 文件，把 x、y、z 拼成 (N,3) 的 NumPy 数组，
# #再转成 Open3D 的点云对象以便可视化。后面还有一些基础统计（点总数、坐标范围、强度信息）和一次降采样（voxel_down_sample），
# #作用是让点云变稀疏，防止显示时卡顿。
# las = laspy.read(r"D:\pypractice\tree_cloud.las")
# x = las.x
# y = las.y
# z = las.z
#
# print(f"点云总数：{len(x)}")
# print(f"x范围：{x.min():.3f} ~ {x.max():.3f}")
# print(f"y范围：{y.min():.3f} ~ {y.max():.3f}")
# print(f"z范围：{z.min():.3f} ~ {z.max():.3f}")
#
# #此函数为工具函数，检查前者里是否有后者属性，此处为检查点云数据是否有强度信息
# if hasattr(las,'intensity'):
#     print(f"强度范围：{las.intensity.min()} ~ {las.intensity.max()}")
#
# points = np.vstack((las.x,las.y,las.z)).transpose()
# pcd = o3d.geometry.PointCloud()#创建点云容器
# pcd.points = o3d.utility.Vector3dVector(points)#将NumPy数据"翻译"成Open3D能理解的语言
#
# #可视化
# o3d.visualization.draw_geometries([pcd])
#
# z = las.z
# ground_z = np.percentile(z,2)#计算z中2%位置处的数值，若噪声多可适当增大
# print(f"估计地面高度:{ground_z:.2f}")
#
# # 读取文件（只读头信息，不加载全部点，速度快）
# with laspy.open(r"D:\pypractice\tree_cloud.las") as las_file:
#     header = las_file.header
#     print("=== 文件头信息 ===")
#     print(f"缩放因子 (scale): {header.scales}")
#     print(f"偏移量 (offset): {header.offsets}")
#     print(f"文件头记录的最大 Z (maxs[2]): {header.maxs[2]:.2f}")
#
#     las = laspy.read(r"D:\pypractice\tree_cloud.las")
#     z_real = las.z
#     print(f"\n=== 真实坐标 Z 范围 ===")
#     print(f"最小值: {z_real.min():.6f}")
#     print(f"最大值: {z_real.max():.6f}")
#
# # 2. 创建 Open3D 点云对象并降采样（122万点 -> 约几万点，显示会流畅很多）
# pcd = o3d.geometry.PointCloud()
# pcd.points = o3d.utility.Vector3dVector(points)
# pcd_down = pcd.voxel_down_sample(voxel_size=0.8)  # 体素大小（米）
# print(f"降采样后点数: {len(pcd_down.points)}")
#
# # 3. 可视化
# o3d.visualization.draw_geometries([pcd_down], window_name="Tree Point Cloud")

# #二、第一版树木分割尝试
# #这段的逻辑是：对每个点，在 XY 平面上找半径 3 米内的邻居，计算这些邻居的高程中位数。如果当前点比邻居中位数高 2 米以上，就认为是植被。
# #这个方法的本质是“局部高差判断”，能识别出明显高于地面的点，但问题是会把建筑物的边缘、陡坡上的点也误判为植被。

# #树木分离
# # 假设 pcd 是你的降采样后的点云（约10万点）
# points = np.asarray(pcd_down.points)

# # 1. 构建 KDTree 用于快速查找邻域
# tree = KDTree(points[:, :2])  # 只使用 XY 坐标来搜索邻域
#
# # 2. 设置参数
# neighborhood_radius = 3.0  # 半径3米内的点视为邻域（根据树冠大小调整）
# height_threshold = 2.0  # 邻域内高差超过2米，则认为是植被
#
# # 3. 标记每个点是否为“潜在植被”
# is_vegetation = np.zeros(len(points), dtype=bool)
#
# for i in range(len(points)):
#     # 查询半径内的邻域点索引
#     indices = tree.query_radius(points[i:i + 1, :2], r=neighborhood_radius)[0]# shape (1, 2) → [[x, y]]
#     if len(indices) < 5:  # 邻域点太少，跳过（可能是孤立噪声）
#         continue
#
#     # 计算邻域内点的高程中位数，即选出地面点
#     median_z = np.median(points[indices, 2])
#
#     # 如果当前点的高程显著高于邻域中位数，标记为植被
#     if points[i, 2] > median_z + height_threshold:
#         is_vegetation[i] = True
#
# # 4. 提取植被点云
# veg_points = points[is_vegetation]
# pcd_veg = o3d.geometry.PointCloud()
# pcd_veg.points = o3d.utility.Vector3dVector(veg_points)
#
# # 5. 可视化结果
# # 原始点云（灰色）和植被点云（绿色）一起显示
# pcd.paint_uniform_color([0.5, 0.5, 0.5])
# pcd_veg.paint_uniform_color([0, 1, 0])
# o3d.visualization.draw_geometries([pcd, pcd_veg])

# #差值直方图计算
# points_down = np.asarray(pcd_down.points)
# tree = KDTree(points_down[:, :2])
#
# # 随机选几个树木上的点（你可以手动从可视化中点选坐标，或者随机）
# # 这里随机选 100 个点做统计，观察它们和邻域的高差
# sample_indices = np.random.choice(len(points), 100, replace=False)
#
# height_diffs = []
# for idx in sample_indices:
#     neighbors = tree.query_radius(points[idx:idx+1, :2], r=3.0)[0]
#     if len(neighbors) > 10:
#         median_z = np.median(points[neighbors, 2]) #取的是这些邻域点的 Z（高度）
#         diff = points[idx, 2] - median_z #当前点高度 - 邻域高度中位数
#         height_diffs.append(diff)
#
# plt.hist(height_diffs, bins=30)
# plt.axvline(x=2.0, color='r', linestyle='--', label='Current threshold: 2.0')
# plt.xlabel('Elevation difference between point and neighborhood median (m)')
# plt.ylabel('Frequency')
# plt.legend()
# plt.show()
#
# print(f"Median elevation difference: {np.median(height_diffs):.2f} m")
# print(f"Proportion of points with elevation difference > 2m: {np.sum(np.array(height_diffs) > 2.0) / len(height_diffs) * 100:.1f}%")

# #三、找局部最高点 + DBSCAN聚类
# #先找局部最高点（半径 1.5 米内的最高点），再用 DBSCAN 把这些最高点聚类，把同一棵树上的多个峰合并成一个。
# #然后从每个聚类中心向外生长半径 3 米内的点，标记为树冠。
# #这个方法的思路更合理，但有两个问题：参数需要手动调（eps=2.0、半径 3.0），而且“向外生长”只是简单画圆，没有考虑实际的树冠形状。

# #找树干最高点
# # 假设 pcd_down 是你的10万点点云
# points = np.asarray(pcd_down.points)
#
# # 1. 用 KDTree 找局部最高点
# tree = KDTree(points)
# radius = 1.5  # 局部半径（米），小于树冠半径
# is_peak = np.ones(len(points), dtype=bool)
#
# for i in range(len(points)):
#     # 查询半径内的邻居
#     indices = tree.query_radius(points[i:i + 1], r=radius)[0]
#     if len(indices) > 1:
#         # 如果自己不是邻居中最高点，就不是局部峰值
#         if points[i, 2] < np.max(points[indices, 2]):
#             is_peak[i] = False
#
# peak_points = points[is_peak]
# print(f"找到局部最高点数量: {len(peak_points)}")
#
# # 2. 用 DBSCAN 聚类这些最高点（把同一棵树上的多个峰合并）
# clustering = DBSCAN(eps=2.0, min_samples=1).fit(peak_points[:, :2])
# peak_labels = clustering.labels_
# unique_peaks = np.unique(peak_labels)
# print(f"聚类后的树木数量: {len(unique_peaks)}")
#
# # 3. 区域生长：从每个聚类中心向外生长，标记整个树冠
# tree_mask = np.zeros(len(points), dtype=bool)
# for label in unique_peaks:
#     if label == -1:
#         continue
#     # 找到该聚类的所有峰点
#     cluster_peaks = peak_points[peak_labels == label]
#     center_xy = np.mean(cluster_peaks[:, :2], axis=0)
#
#     # 简单生长：标记所有距离聚类中心 XY 平面半径 3 米内的点
#     for i in range(len(points)):
#         if np.linalg.norm(points[i, :2] - center_xy) < 3.0:
#             tree_mask[i] = True
#
# tree_points = points[tree_mask]
# print(f"最终标记的树木点数: {len(tree_points)}")

# #可视化
# #统计
# total_points = len(pcd_down.points)
# tree_points_count = len(tree_points)
# print(f"总点数: {total_points}")
# print(f"标记为树木的点数: {tree_points_count}")
# print(f"树木点数占比: {tree_points_count / total_points * 100:.2f}%")
#
# # 检查 tree_points 是否为空
# if tree_points_count == 0:
#     print("警告：没有树木点被标记！")
# else:
#     print(f"树木点 Z 范围: {tree_points[:,2].min():.2f} ~ {tree_points[:,2].max():.2f}")

# # 先给整个点云涂成灰色
# pcd_down.paint_uniform_color([0.5, 0.5, 0.5])  # 灰色
#
# # 创建树木点云并涂成红色
# pcd_tree = o3d.geometry.PointCloud()
# pcd_tree.points = o3d.utility.Vector3dVector(tree_points)
# pcd_tree.paint_uniform_color([1, 0, 0])  # 红色
#
# # 同时显示（灰色背景 + 红色树木）
# o3d.visualization.draw_geometries([pcd_down, pcd_tree])



# 读取点云
las = laspy.read(r"D:\2026-pypractice\tree_cloud.las")
x = las.x
y = las.y
z = las.z
points = np.vstack((las.x,las.y,las.z)).transpose()
pcd = o3d.geometry.PointCloud()#创建点云容器
pcd.points = o3d.utility.Vector3dVector(points)#将NumPy数据"翻译"成Open3D能理解的语言


# ========== 1. 高程过滤：去掉明显的地面点 ==========
z = points[:, 2]
# 估计地面高度（取 20% 分位数，避免空洞和低洼影响）
ground_z = np.percentile(z, 20)
min_tree_height = 2.0  # 树木至少高于地面 2 米
mask = z > ground_z + min_tree_height
points_candidate = points[mask]
print(f"原始点数: {len(points)}")
print(f"高程过滤后点数: {len(points_candidate)}")

# ========== 2. 连通性过滤：去掉稀疏噪点 ==========
# 只对候选点做 DBSCAN 聚类（基于 XY 平面，半径 1 米）
if len(points_candidate) > 0:
    clustering = DBSCAN(eps=1.0, min_samples=100).fit(points_candidate[:, :2])
    labels = clustering.labels_

    # 统计每个聚类的点数
    unique, counts = np.unique(labels, return_counts=True)

    # 保留点数 > 50 的聚类（去除小噪点）
    min_cluster_size = 50
    valid_labels = [l for l, c in zip(unique, counts) if l != -1 and c > min_cluster_size]

    # 生成最终树木点云
    tree_mask = np.isin(labels, valid_labels)
    tree_points = points_candidate[tree_mask]
    print(f"连通性过滤后点数: {len(tree_points)}")
    print(f"估计树木数量（粗略）: {len(valid_labels)}")
else:
    tree_points = np.empty((0, 3))
    print("高程过滤后无点，请降低 min_tree_height")

# ========== 3. 可视化：原始点云灰色，树木点云绿色 ==========
pcd_tree = o3d.geometry.PointCloud()
if len(tree_points) > 0:
    pcd_tree.points = o3d.utility.Vector3dVector(tree_points)
    pcd_tree.paint_uniform_color([0, 1, 0])

pcd.paint_uniform_color([0.5, 0.5, 0.5])
o3d.visualization.draw_geometries([pcd, pcd_tree])

