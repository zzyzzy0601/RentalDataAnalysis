import json
import re
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

matplotlib.rc("font", family="SimHei", weight="bold")  # 设置中文字体
plt.rcParams["axes.unicode_minus"] = False  # 设置正常显示负号

class analyze_rental_info:
    def __init__(self, file_path=None):
        if file_path is None:
            return
        self.data = []

        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                self.data.append(json.loads(line))

        self.prices_per_m2 = np.array([item["price_per_m2"] for item in self.data])

    def calculate_statistics(self):
        return {
            "均价": np.mean(self.prices_per_m2),
            "最高价": np.max(self.prices_per_m2),
            "最低价": np.min(self.prices_per_m2),
            "中位数": np.median(self.prices_per_m2)
        }

    def plot_rent_distribution(self, city_name):
        fig, ax = plt.subplots(figsize=(10, 6))

        # 绘制概率密度图
        ax.hist(self.prices_per_m2, bins=range(0, 301, 10), density=True, alpha=0.7, color='skyblue', edgecolor='black')

        ax.set_title(f"{city_name} 单位面积租金的分布", fontsize=20)
        ax.set_xlabel("租金 (元/平米)", fontsize=18)
        ax.set_ylabel("概率密度", fontsize=18)
        ax.set_xlim(0, 300)  # 横坐标范围设置为 0 到 500
        ax.grid(axis='y', linestyle=':', linewidth=0.5)

        # 计算统计数据并添加表格
        stats = self.calculate_statistics()
        stats = {key: f"{value:.1f}" for key, value in stats.items()}  # 保留一位小数
        table_data = {**stats}
        table_df = pd.DataFrame(table_data.items(), columns=['统计项', '值'])

        # 将表格添加到图像右侧
        table = ax.table(cellText=table_df.values, colLabels=table_df.columns, cellLoc='center', loc='right', bbox=[1.1, 0, 0.3, 0.4])

        # 设置表格样式
        table.auto_set_font_size(False)
        table.set_fontsize(12)

        # 保存图像为PNG文件
        plt.tight_layout()
        plt.savefig(f"{city_name}_租金分布.png", bbox_inches='tight')
        plt.close()

def initialize(en_to_cn, file_paths=None):
    n = len(file_paths)

    for i in range(n):
        file_path = file_paths[i]
        city_name = re.search(r"/([^/]+)HouseInfo", file_path).group(1)
        city_name = en_to_cn[city_name]
        analyze = analyze_rental_info(file_path)

        # 输出租金分布
        analyze.plot_rent_distribution(city_name)

if __name__ == "__main__":
    en_to_cn = {"Beijing": "北京", "Shanghai": "上海", "Guangzhou": "广州", "Shenzhen": "深圳", "Zhengzhou": "郑州"}

    paths = ["CleanedData/BeijingHouseInfo.json",
             "CleanedData/ShanghaiHouseInfo.json",
             "CleanedData/GuangzhouHouseInfo.json",
             "CleanedData/ShenzhenHouseInfo.json",
             "CleanedData/ZhengzhouHouseInfo.json"]

    initialize(en_to_cn, paths)