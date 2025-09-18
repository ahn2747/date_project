from svgelements import *
from PyQt5.QtCore import QPointF
import os

super_dir = os.path.dirname(__file__)
image_dir = os.path.join(super_dir, "images")

def populate_map_from_svg(svg_file_path):
    # SVG 파일을 파싱하여 SVG 객체를 생성합니다.
    svg = SVG.parse(svg_file_path)

    # SVG 안의 모든 <path> 요소를 순회합니다.
    for element in svg.elements():
        if isinstance(element, Path):
            # Path 객체를 절대 좌표를 사용하는 Path 객체로 변환합니다.
            # 이 과정에서 모든 상대 좌표(l, c 등)가 절대 좌표(L, C 등)로 바뀝니다.
            abs_path = abs(element)

            points = []
            for segment in abs_path:
                # 각 세그먼트의 끝점(절대 좌표)을 가져옵니다.
                if hasattr(segment, 'end'):
                    points.append(QPointF(segment.end.x, segment.end.y))
                    
        
                    
    return points

print(populate_map_from_svg(os.path.join(image_dir, "busan_map.svg")))