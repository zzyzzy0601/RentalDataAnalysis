import csv
import random
import time
import pandas as pd
from lxml import etree
import requests
from retry.api import retry_call
import json
#整租

# 异常重试函数，防止网络不稳定导致抓取数据中断等。
def retry_request(crawl_url, req_type='get', retry_times=6):
    while retry_times:
        retry_times -= 1
        try:
            # 请求头 User-Agent
            headers = {
                'referer':'https://xm.lianjia.com/zufang/',
                'host':'xm.lianjia.com',
                'cookie':'lianjia_uuid=9b53d791-a97c-480d-983e-39a629938853; _smt_uid=660bff54.57bdc3a4; lfrc_=94a16b6b-73f3-4c44-bb6a-706be4ca8700; select_city=350200; lianjia_ssid=a6e2e4f6-08b6-43d2-970b-2deeb20fe54e; sensorsdata2015jssdkcross=%7B%22distinct_id%22%3A%2218e9edd61c2e35-091373678b9788-4c657b58-1296000-18e9edd61c332a%22%2C%22%24device_id%22%3A%2218e9edd61c2e35-091373678b9788-4c657b58-1296000-18e9edd61c332a%22%2C%22props%22%3A%7B%22%24latest_traffic_source_type%22%3A%22%E7%9B%B4%E6%8E%A5%E6%B5%81%E9%87%8F%22%2C%22%24latest_referrer%22%3A%22%22%2C%22%24latest_referrer_host%22%3A%22%22%2C%22%24latest_search_keyword%22%3A%22%E6%9C%AA%E5%8F%96%E5%88%B0%E5%80%BC_%E7%9B%B4%E6%8E%A5%E6%89%93%E5%BC%80%22%2C%22%24latest_utm_source%22%3A%22baidu%22%2C%22%24latest_utm_medium%22%3A%22pinzhuan%22%2C%22%24latest_utm_campaign%22%3A%22wyjiangmen%22%2C%22%24latest_utm_content%22%3A%22biaotimiaoxau%22%2C%22%24latest_utm_term%22%3A%22biaoti%22%7D%7D; GUARANTEE_POPUP_SHOW=true; GUARANTEE_BANNER_SHOW=true; login_ucid=2000000411700814; lianjia_token=2.00127a5d82437b3e2003d774b3ca47f051; lianjia_token_secure=2.00127a5d82437b3e2003d774b3ca47f051; security_ticket=RyaOnaAPs1qBnbplZJWhyFNMLBbg7QGPvBjuFjgAEnWhxWZac5skuxoSmGGGjmC2McePvTyEoVnlKSDoJ+ZhjeQEIs2zm7P0eHC8RW1NL2+iDpITZeH3mrY8yhGGn5C8sO1rCek4dnuRMdFWJJLmmftEKLBhB1WmXEA0ap9dL+E=; ftkrc_=d7cb0cb2-9373-4d28-a140-e7363493dffc',
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0"}
            resp = retry_call(getattr(requests, req_type), fargs=[crawl_url],
                              fkwargs={"timeout": 60, "headers": headers}, delay=0, tries=1)
            # print(resp.content)
            # 判断请求状态码以及响应是否为空，为空则继续，反之则返回请求体
            if resp.status_code == 200 and resp.content:
                return resp.text
        except Exception as e:
            print(e)
        # 重试次数用完，则直接返回异常数据
        if not retry_times:
            return '<html></html>'
        # 随机休眠 1-3s
        time.sleep(random.randint(1, 3))


# 抓取翻页数据
def get_pages(url):
    page_html = retry_request(url)
    html_obj = etree.HTML(page_html)
    # print(html_obj)
    # xpath获取每个房屋部分
    ports = html_obj.xpath('//*[@class="content__list--item--main"]')

    lis = []
    for port in ports:
        # 解析标题
        try:
            biaoti = port.xpath('.//p[1]/a[1]/text()')[0].replace('\n', '')
            # print(biaoti)
        except:
            biaoti = ''
        # 解析详情url
        try:
            url = port.xpath('.//p[1]/a[1]/@href')[0]
            url = 'https://xm.lianjia.com/zufang' + url
            print(url)
        except:
            url = ''

        # 解析月租
        try:
            total_price = port.xpath('.//*[@class="content__list--item-price"]//text()')
            total_price = ''.join(total_price).strip().replace('\n', '')
            # print(total_price)
        except:
            total_price = ''
        #  解析area
        try:
            area = port.xpath('.//p[@class="content__list--item--des"]/text()[normalize-space() and contains(., "㎡")]')
            area = ''.join(area).strip().replace('\n', '')
            # print(area)
        except:
            area = ''
        #朝向direction
        try:
            direction = port.xpath('.//p[@class="content__list--item--des"]/text()[contains(., "东") or contains(., "南") or contains(., "西") or contains(., "北")]')
            direction = ''.join(direction).strip().replace('\n', '')
            # print(direction)
        except:
            direction = ' '

        # 地区
        try:
            district = port.xpath(
                './/*[@id="content"]/div[1]/div[1]/div[1]/div/p[2]/a[1]/text()')
            district = ''.join(district).strip().replace('\n', '')
            print(district)
        except:
            district = ' '

        #layout
        try:
            layout = port.xpath('.//p[@class="content__list--item--des"]/text()[contains(., "室") and contains(., "厅")]')
            layout = ''.join(layout).strip().replace('\n', '')
            # print(layout)
        except:
            layout = ''
        # 将当前房屋数据加到house列表里
        list_data = [url, total_price, biaoti, area, direction, layout]
        lis.append(list_data)
    return lis



def main():
    city_name = '郑州市'
    dict = {'erqiqu':'二七区','zhongyuanqu1':'中原区','huijiqu':'惠济区','jinshuiqu':'金水区','zhengdongxinqu':'郑东新区'}

    for p in dict.keys():
        print(p)
        # 翻页
        for page in range(1, 60):
            print(f'正在抓取城市：{city_name}{dict[p]} 的第{page}页')
            page_url = f'https://zz.lianjia.com/zufang/{p}/pg{page}/'
            data_list = get_pages(page_url)
            # 处理数据，将其转换为字典列表
            processed_data = []
            for item in data_list:
                # 提取各个字段
                price_str = item[1].replace(' 元/月', '')
                # 处理价格范围
                if '-' in price_str:
                    total_price = float(price_str.split('-')[0])
                else:
                    total_price = float(price_str)
                name = item[2].strip()
                area_str = item[3].replace('㎡', '')
                if '-' not in area_str:
                    area = float(area_str)
                else:
                    area = float(area_str.split('-')[0])
                direction = item[4] if item[4] else '无'
                layout = item[5]
                price_per_m2 = total_price / area
                price_per_m2 = round(price_per_m2, 2)
                district = dict[p]
                # 构造字典并添加到列表中
                data_dict = {
                    "name": name,
                    "district":district,
                    "total_price": total_price,
                    "area": area,
                    "price_per_m2": price_per_m2,
                    "direction": direction,
                    "layout": layout,

                }
                processed_data.append(data_dict)
                json_file_path = '3.json'

                with open(json_file_path, 'a+', encoding='utf-8') as json_file:
                    json.dump(processed_data, json_file, ensure_ascii=False, indent=4)

                # print(f"数据已写入 {json_file_path}")
            time.sleep(random.randint(2, 5))
main()
