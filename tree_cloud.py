import numpy as np
import open3d as o3d
import matplotlib.pyplot as plt
from sklearn.cluster import DBSCAN

# # 1. 生成模拟点云（地面 + 树木 + 噪声）
# np.random.seed(42)#随机种子，保证每次运行代码时生成的随机数相同，便于结果复现和调试
# n_ground = 20000
# ground = np.random.uniform(0, 20, (n_ground, 3))
# ground[:, 2] = np.random.uniform(0, 0.3, n_ground)
#
# n_tree = 15000
# tree_center = np.array([10, 10, 2])
# tree = np.random.normal(tree_center, 0.6, (n_tree, 3))
# tree[:, 2] = np.random.uniform(1.5, 4.5, n_tree)
#
# n_noise = 500
# noise = np.random.uniform(0, 20, (n_noise, 3))
# noise[:, 2] = np.random.uniform(0, 5, n_noise)
#
# points = np.vstack([ground, tree, noise])
# pcd = o3d.geometry.PointCloud()#创建空点云容器
# pcd.points = o3d.utility.Vector3dVector(points)#将数组赋值于点云（转化格式，再赋值）
# #o3d.visualization.draw_geometries([pcd])#显示点云
#
# z = points[:, 2]
#
# # 使用直方图自动估计地面高度
# hist, bins = np.histogram(z, bins=50)# 高度范围分为50个区间
# ground_peak_idx = np.argmax(hist) # 返回数组中最大值的索引（即点数最多区间）
# ground_z = bins[ground_peak_idx]# 找到地面高度
#
# # 动态阈值（基于高度分布的标准差）
# std_z = np.std(z[z < ground_z + 2.0])  # 先筛选出z < ground_z + 2.0的部分，再返回对应的值，再计算标准差
# threshold = ground_z + 2.0 * std_z #自适应阈值公式，平坦，起伏，斜坡地面都可以被适应
#
# mask = z > threshold
# points_above = points[mask]
#
# pcd_above = o3d.geometry.PointCloud()
# pcd_above.points = o3d.utility.Vector3dVector(points_above)
# # o3d.visualization.draw_geometries([pcd_above])
#
# # # 模拟几个点的 xy 坐标
# # coords = np.array([
# #     [0, 0], [1, 0],[1,1],  # 第一坨
# #     [5, 5], [5.2, 5.1],  # 第二坨
# #     [7, 5], [7.2, 5.1],
# #     [10, 10]                        # 孤点
# # ])
# #
# # clustering = DBSCAN(eps=1.0, min_samples=2).fit(coords)
# # print("标签:", clustering.labels_)
# # # 输出: [0 0 0 1 1 -1]
# # # 同一坨的标签相同，孤点是 -1
#
#
# # 假设 points_above 是你已经滤波后的点云（只保留高于地面的点）
# # 注意：DBSCAN 输入只需要 XY 坐标（如果你想在二维平面分割）
# coords_2d = points_above[:, :2]#只用XY坐标（忽略高度，即Z），因为这些点在平面上非常接近，会被聚成一类
#
# # 调整 eps 和 min_samples 来适应你的数据
# # eps：聚类半径（单位与坐标一致，这里是米）
# # min_samples：形成核心点所需的最小点数
# clustering = DBSCAN(eps=1.5, min_samples=1000).fit(coords_2d)
# labels = clustering.labels_
#
# # 打印聚类结果
# print(f"总点数: {len(labels)}")
# print(f"聚类数量（不含噪声）: {len(set(labels)) - (1 if -1 in labels else 0)}")#获取所有不重复的标签，若出现-1，总数量-1；若不出现，就不减
# print(f"噪声点数量: {np.sum(labels == -1)}")
#
# #可视化聚类结果（用不同颜色显示不同类别）
#
# colors = np.zeros((len(points_above), 3))#形状为（N,3),每个点形状由RGB三个值表示，范围为[0,1]
# unique_labels = set(labels)
# for label in unique_labels:
#     if label == -1:
#         colors[labels == -1] = [1, 0, 0]  # 噪声为红色
#     else:
#         # 为每个聚类分配一个随机颜色
#         colors[labels == label] = np.random.rand(3)
#
# pcd_clustered = o3d.geometry.PointCloud()
# pcd_clustered.points = o3d.utility.Vector3dVector(points_above)
# pcd_clustered.colors = o3d.utility.Vector3dVector(colors)
# o3d.visualization.draw_geometries([pcd_clustered])

