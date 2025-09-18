import xml.etree.ElementTree as ET
import re
import os
from svgelements import *

super_dir = os.path.dirname(os.path.dirname(__file__))
image_dir = os.path.join(super_dir, "images")

def parse_svg_path(path_data):
    """SVG path의 'd' 속성 문자열을 파싱하여 좌표 리스트로 변환하는 함수"""
    # M(시작점), L(선), z(닫기) 등의 명령어를 기준으로 좌표를 찾음
    # 정규표현식을 사용하여 숫자 좌표 쌍을 추출
    points = re.findall(r'[\d\.]+,[\d\.]+', path_data)
    coords = []
    for point in points:
        x, y = point.split(',')
        coords.append((float(x), float(y)))
    return coords

def extract_coords_from_svg(svg_file_path):
    """SVG 파일에서 모든 path 객체의 좌표를 추출하는 함수"""
    
    # SVG 파일(XML) 파싱
    tree = ET.parse(svg_file_path)
    root = tree.getroot()

    # SVG는 네임스페이스를 사용하므로 명시해줘야 함
    namespace = '{http://www.w3.org/2000/svg}'
    
    all_regions = {}
    
    # 모든 <path> 태그를 찾아서 순회
    for i, path in enumerate(root.findall(f'.//{namespace}path')):
        path_data = path.get('d')
        if path_data:
            coordinates = parse_svg_path(path_data)
            # 각 지역에 고유한 이름 부여 (예: region_0, region_1, ...)
            region_name = path.get('id', f'region_{i}') # path에 id가 있다면 사용
            all_regions[region_name] = coordinates
            
    return all_regions


svg_file = os.path.join(image_dir, "busan_map.svg")
regions_data = extract_coords_from_svg(svg_file)

# --- 사용법 ---
if __name__ == '__main__':
    print(regions_data)