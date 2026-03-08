import json
import os

# 文件夹路径
input_folder = r"OriginalData"
output_folder = r"CleanedData"
os.makedirs(output_folder, exist_ok=True)

# 遍历输入文件夹中的所有json文件
for file_name in os.listdir(input_folder):
    if file_name.endswith(".json"):
        input_file = os.path.join(input_folder, file_name)  # 输入文件路径
        output_file = os.path.join(output_folder, file_name)  # 输出文件路径

        data = set()  # 用于存储去重后的数据
        with open(input_file, 'r', encoding='utf-8') as f:
            # 读取整个文件内容
            content = f.read()
            # 处理新的JSON格式，提取所有的JSON对象
            json_objects = content.split('][')
            for json_chunk in json_objects:
                # 移除多余的方括号
                json_chunk = json_chunk.strip('[]')
                if json_chunk:  # 确保不处理空字符串
                    items = json.loads(f'[{json_chunk}]')  # 加上外层的方括号
                    for item in items:
                        data.add(json.dumps(item))

        # 去重
        data = [json.loads(item) for item in data]

        # 去除异常值
        cleaned_data = []
        for item in data:
            if "无" in item["direction"]:  # 去除未知朝向的数据
                continue
            if item["price_per_m2"] <= 2:  # 去除异常数据
                continue
            cleaned_data.append(item)

        # 保存清洗后的数据到文件
        with open(output_file, 'w', encoding='utf-8') as f:
            for item in cleaned_data:
                f.write(json.dumps(item, ensure_ascii=False) + '\n')
        print(input_file, "清洗后的数据量：", len(cleaned_data))