# 基于CSF的点云地面点滤波
# 项目简介
# 使用
# CSF（Cloth Simulation Filter）算法对LiDAR点云进行地面点与地物点分离。CSF通过模拟布料在点云表面的下落过程，有效滤除非地面点，适用于城市、森林、山地等多种场景。
# 数据
# - 来源：OpenTopography / 树木数据集
# - 格式：LAS/LAZ
# - 场景描述：森林，平均体密度：1.98 点/m³，平均面密度：136 点/m²
# 方法
# 1. 使用laspy读取LAS格式点云
# 2. 设置CSF参数：
#    - 布料分辨率（cloth_resolution）：0.1
#    - 最大迭代次数（max_iterations）：500
#    - 坡度阈值（class_threshold）：0.5
# 3. 运行CSF算法，输出地面点/非地面点分类
# 4. 使用Open3D可视化分类结果

import sys
import CSF
import laspy
import numpy as np
import open3d as o3d
from ctypes import c_int

# 1. 读取点云
#laspy 读取后，las.x 返回的是一个 NumPy 一维数组，里面是所有点的 X 坐标。
#np.vstack((las.x, las.y, las.z)) 做了什么？
#把三个一维数组按行堆叠，变成一个 3×N 的矩阵（3行，N列）。
#.transpose() 又做了什么？
#转置，把它变成 N×3 的矩阵（N行，3列），每一行代表一个点的 (x,y,z)。
#→ 这是点云处理的标准格式，几乎所有库都接受这种形状。
las = laspy.read(r"D:\pypractice\tree_cloud.las")
points = np.vstack((las.x, las.y, las.z)).transpose()
print(f"原始点数: {len(points)}")

# 2. 配置 CSF
csf = CSF.CSF()
csf.params.bSloopSmooth = True
csf.params.cloth_resolution = 0.1
csf.params.class_threshold = 0.5
csf.params.rigidness = 1
csf.params.time_step = 0.65
csf.params.interations = 500

# 3. 设置点云（确保是 float64）
#.astype(np.float64)：把点云数组强制转成双精度浮点数（CSF 底层 C++ 库要求的数据类型）
#.tolist()：把 NumPy 数组转成 Python 的普通列表（因为 CSF 这个库的接口是给 C++ 用的，它不认识 NumPy 数组，只认 Python 列表）。
csf.setPointCloud(points.astype(np.float64).tolist())

# 4. 创建 VecInt 对象
#它是 CSF 这个库里自带的“可生长的整数数组”（类似 C++ 的 vector<int>），记住固定写法就行
ground = CSF.VecInt()
non_ground = CSF.VecInt()

# 5. 执行滤波
csf.do_filtering(ground, non_ground)

# 6. 提取结果
#把 VecInt 转成 NumPy 数组，这样你才能用 points[ground_indices] 这种索引方式。
ground_indices = np.array(ground)
non_ground_indices = np.array(non_ground)

print(f"地面点数: {len(ground_indices)}")
print(f"非地面点数: {len(non_ground_indices)}")

# 7. 分离并可视化
#pcd_ground.points：点云对象的points属性，期待接收特定格式数据
#o3d.utility.Vector3dVector()：Open3D的工具类构造函数
#作用：将NumPy的(N,3)数组转换为Open3D内部使用的Vector3d类型
#为什么需要？Open3D的底层是C++，不能直接处理NumPy数组
#Vector3d表示"三维双精度浮点数向量"
if len(ground_indices) > 0 and len(non_ground_indices) > 0:
    ground_points = points[ground_indices]
    veg_points = points[non_ground_indices]

    pcd_ground = o3d.geometry.PointCloud()
    pcd_ground.points = o3d.utility.Vector3dVector(ground_points)
    pcd_ground.paint_uniform_color([0.5, 0.5, 0.5])

    pcd_veg = o3d.geometry.PointCloud()
    pcd_veg.points = o3d.utility.Vector3dVector(veg_points)
    pcd_veg.paint_uniform_color([0, 1, 0])

    o3d.visualization.draw_geometries([pcd_ground, pcd_veg])
else:
    print("分类失败，请检查参数")




