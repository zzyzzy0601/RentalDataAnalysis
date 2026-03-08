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

        self.directions = {'东': [], '南': [], '西': [], '北': []}

        for item in self.data:
            direction = item["direction"]
            if direction in self.directions:
                self.directions[direction].append(item["price_per_m2"])

    def plot_direction_distribution(self, city_name):
        directions = self.directions.keys()
        average_prices = [np.mean(self.directions[direction]) for direction in directions]
        std_dev_prices = [np.std(self.directions[direction]) for direction in directions]
        counts = [len(self.directions[direction]) for direction in directions]

        fig, ax = plt.subplots(figsize=(10, 6))

        # 绘制条形图
        bars = ax.bar(directions, average_prices, yerr=std_dev_prices, capsize=5,
                      color=['dodgerblue', 'orange', 'green', 'red'])

        ax.set_title(f"{city_name} 不同朝向单位面积租金分布", fontsize=20)
        ax.set_xlabel("朝向", fontsize=18)
        ax.set_ylabel("平均租金/元", fontsize=18)
        ax.tick_params(axis='x', labelsize=12)
        ax.tick_params(axis='y', labelsize=12)
        ax.grid(axis='y', linestyle=':', linewidth=0.5)

        # 移除黑色线条
        for bar in bars:
            bar.set_edgecolor('none')

        # 添加表格
        table_data = {'方向': list(directions), '数量': counts}
        table_df = pd.DataFrame(table_data)
        table = ax.table(cellText=table_df.values, colLabels=table_df.columns, cellLoc='center', loc='left',
                         bbox=[-0.3, 0, 0.2, 1])

        # 设置表格样式
        table.auto_set_font_size(False)
        table.set_fontsize(12)

        # 保存图像为PNG文件
        plt.savefig(f"{city_name}_不同朝向单位面积租金分布.png", bbox_inches='tight')
        plt.close()


def initialize(en_to_cn, file_paths=None):
    n = len(file_paths)

    for i in range(n):
        file_path = file_paths[i]
        city_name = re.search(r"/([^/]+)HouseInfo", file_path).group(1)
        city_name = en_to_cn[city_name]
        analyze = analyze_rental_info(file_path)

        # 输出不同朝向的单位面积租金分布情况
        analyze.plot_direction_distribution(city_name)


if __name__ == "__main__":
    en_to_cn = {"Beijing": "北京", "Shanghai": "上海", "Guangzhou": "广州", "Shenzhen": "深圳", "Zhengzhou": "郑州"}

    paths = ["CleanedData/BeijingHouseInfo.json",
             "CleanedData/ShanghaiHouseInfo.json",
             "CleanedData/GuangzhouHouseInfo.json",
             "CleanedData/ShenzhenHouseInfo.json",
             "CleanedData/ZhengzhouHouseInfo.json"]

    initialize(en_to_cn, paths)