import sys
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLineEdit, QPushButton, QLabel, 
                             QScrollArea, QFrame, QStackedWidget, QMainWindow,
                             QGraphicsView, QGraphicsScene, QGraphicsObject)
from PyQt5.QtGui import (QFont,QPixmap, QPolygonF, QBrush, QColor, QPen, QPainter)
from PyQt5.QtCore import (Qt, pyqtSignal, pyqtSlot, QPointF)
from module import search
from svgelements import *
import os


#이미지 주소 설정
super_dir=os.path.dirname(__file__)
image_dir = os.path.join(super_dir,"images")

# 각 검색 결과를 표시할 커스텀 위젯 (카드 형태)
class ResultCard(QFrame):
    clicked = pyqtSignal()
    def __init__(self, title, content, category, card_height, parent=None):
        super().__init__(parent)
        self.content = content
        self.initUI(title, content, category, card_height)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def initUI(self, title, content, category, card_height):
        # 카드의 높이를 고정하여 3개일 때 꽉 차도록 설정
        self.setFixedHeight(card_height)
        self.setStyleSheet("""
            QFrame {
                background-color: #3e4451;
                border: 1px solid #569cd6;
                border-radius: 8px;
                color: #abb2bf;
            }
        """)

        card_layout = QVBoxLayout(self)
        card_layout.setContentsMargins(15, 10, 15, 10)

        title_label = QLabel(title)
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(12)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #61afef; border: none;")
        
        content_label = QLabel(content)
        content_label.setWordWrap(True)
        content_label.setStyleSheet("border: none;")
        content_label.setAlignment(Qt.AlignTop) # 텍스트를 위쪽에 정렬
        
        category_label = QLabel(category)
        category_label.setWordWrap(True)
        category_label.setStyleSheet("border: none;")
        category_label.setAlignment(Qt.AlignTop) # 텍스트를 위쪽에 정렬

        card_layout.addWidget(title_label)
        card_layout.addWidget(content_label)
        card_layout.addWidget(category_label)
        
    #클릭 감지
    def mousePressEvent(self, event):
        self.clicked.emit()
        super().mousePressEvent(event)
        
class SearchApp(QWidget):
    def __init__(self, switch_to_result, switch_to_map):
        super().__init__()
        self.card_height = 0 # 카드 높이를 저장할 변수
        self.now_content = None
        self.switch_to_result = switch_to_result
        self.switch_to_map = switch_to_map
        self.category = []
        self.regions = []
        self.initUI()

    def initUI(self):
        # 창 설정
        self.setWindowTitle('Gemini Fixed Size Card Search App (PyQt5)')
        WINDOW_WIDTH, WINDOW_HEIGHT = 1080, 720
        self.setGeometry(100, 100, WINDOW_WIDTH, WINDOW_HEIGHT)
        self.setStyleSheet("background-color: #282c34; color: #abb2bf;")

        main_layout = QVBoxLayout()
        MAIN_MARGIN = 20
        main_layout.setContentsMargins(MAIN_MARGIN, MAIN_MARGIN, MAIN_MARGIN, MAIN_MARGIN)
        

        # 1. 검색창 영역
        search_layout = QHBoxLayout()
        SEARCH_INPUT_HEIGHT = 40
        self.search_input = QLineEdit(self)
        self.search_input.setPlaceholderText('검색어를 입력하세요...')
        self.search_input.setFixedHeight(SEARCH_INPUT_HEIGHT)
        self.search_input.setStyleSheet("background-color: #3e4451; border: 1px solid #61afef; border-radius: 5px; padding: 5px 10px; color: #ffffff; font-size: 16px;")
        self.search_input.returnPressed.connect(self.perform_search)
        search_layout.addWidget(self.search_input)

        self.search_button = QPushButton('🔍', self)
        self.search_button.setFixedSize(40, 40)
        self.search_button.setStyleSheet("""
            QPushButton {
                background-color: #61afef;
                border: none;
                border-radius: 5px;
                color: #ffffff;
                font-size: 18px;
            }
            QPushButton:hover {
                background-color: #569cd6;
            }
        """)
        self.search_button.clicked.connect(self.perform_search)
        search_layout.addWidget(self.search_button)

        main_layout.addLayout(search_layout)
        SPACING_AFTER_SEARCH = 20
        main_layout.addSpacing(SPACING_AFTER_SEARCH)
        
        # 2. 카테고리 영역
        self.category_area = QScrollArea(self)
        self.category_area.setWidgetResizable(True)
        self.category_area.setStyleSheet("QScrollArea { border: 1px solid #61afef; border-radius: 5px; }")
        
        self.category_content_widget = QWidget()
        self.category_layout = QHBoxLayout(self.category_content_widget)
        CATEGORY_HEIGHT = 80
        self.category_area.setFixedHeight(CATEGORY_HEIGHT)
        
        # 창 너비보다 길게 버튼들을 추가
        for i in search.category:
            button = QPushButton(f"{i}")
            button.setFixedWidth(100) # 버튼 너비 고정
            button.setCheckable(True)
            button.toggled.connect(self.category_toggled)
            self.category_layout.addWidget(button)

        # 스크롤 영역에 콘텐츠 위젯 등록
        self.category_area.setWidget(self.category_content_widget)

        # 스크롤바 정책 설정 (필요할 때만 보이도록)
        self.category_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.category_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff) # 세로 스크롤은 끔
        
        main_layout.addWidget(self.category_area)
        self.setLayout(main_layout)
        
        # 지역 영역
        self.region_text = QLabel("지역")
        self.region_text.setAlignment(Qt.AlignCenter)
        self.region_text.setFixedHeight(80)
        main_layout.addWidget(self.region_text)

        # 3. 스크롤 가능한 결과창 영역
        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("QScrollArea { border: 1px solid #61afef; border-radius: 5px; }")
        
        self.scroll_content_widget = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_content_widget)
        CARD_SPACING = 10
        self.scroll_layout.setSpacing(CARD_SPACING)
        self.scroll_layout.setAlignment(Qt.AlignTop)

        self.scroll_area.setWidget(self.scroll_content_widget)
        
        main_layout.addWidget(self.scroll_area)
        self.setLayout(main_layout)
        
        # --- 카드 높이 계산 ---
        # 전체 창 높이에서 다른 위젯들이 차지하는 공간을 빼서 스크롤 영역의 높이를 계산
        scroll_area_height = WINDOW_HEIGHT - (MAIN_MARGIN * 2) - SEARCH_INPUT_HEIGHT - SPACING_AFTER_SEARCH
        # 스크롤 영역의 테두리 두께(위아래 1px씩)를 고려
        scroll_viewport_height = scroll_area_height - 2
        # 카드 3개 사이의 간격 (2개)을 뺀 높이를 3으로 나눔
        self.card_height = (scroll_viewport_height - (CARD_SPACING * 2)) // 3
        
        
        # 4. map으로 이동 버튼
        self.map_button = QPushButton("go to map")
        self.map_button.setFixedHeight(80)
        self.map_button.clicked.connect(self.switch_to_map)
        main_layout.addWidget(self.map_button)


    def perform_search(self):
        query = self.search_input.text() or None
        print(query)

        # 기존 결과 삭제
        while self.scroll_layout.count():
            child = self.scroll_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        if query != None:
            if self.category:
                result = search.category_search(search.data, query, self.category)
            else:
                result = search.simple_search(search.data, query)
        elif self.category:
            result = search.only_category_search(search.data, self.category)
        else:
            result = search.simple_search(search.data, query)

        # 예시로 5개의 결과 카드를 추가
        if result:
            for i in result:
                # title = f"'{query}'에 대한 결과 #{i}"
                # content = f"이곳에 {i}번째 검색 결과의 상세 설명이 표시됩니다. 카드의 높이는 고정되어 있으며, 4번째 결과부터는 스크롤을 통해 볼 수 있습니다."
                
                title = f'검색 결과 : {i["name"].tolist()[0]}'
                content = f'내용 : {i["content"].tolist()[0]}'
                category = f'카테고리 : {i["category"].tolist()[0]}'
                
                # 계산된 카드 높이를 전달하여 ResultCard 생성
                result_card = ResultCard(title, content, category, self.card_height)
                result_card.clicked.connect(self.frame_clicked)
                result_card.clicked.connect(self.switch_to_result)
                self.scroll_layout.addWidget(result_card)
        
        else:
            self.scroll_layout.addWidget(QLabel("검색 결과가 없습니다."))

        self.search_input.clear()
        
    #프레임 클릭시 실행될 메서드
    @pyqtSlot()
    def frame_clicked(self):
        sender = self.sender()
        
        if sender:
            print(sender.content)
            self.now_content = sender.content
    
    @pyqtSlot(bool)
    def category_toggled(self, checked):
        sender = self.sender()
        
        if sender and checked:
            self.category.append(sender.text())
            print(self.category)
        else:
            self.category.remove(sender.text())
            print("unchecked")
            
class ResultPage(QWidget):
    def __init__(self, switch_to_search):
        super().__init__()
        layout = QVBoxLayout(self)
        
        #텍스트
        self.result_label = QLabel("결과 페이지에 오신 것을 환영합니다!")
        
        #하이퍼링크
        link_label = QLabel('<a href="https://www.google.com"> test link </a>')
        link_label.setTextFormat(Qt.RichText)
        link_label.setOpenExternalLinks(True)
        
        #이미지
        self.image_label = QLabel(self)
        pixmap = QPixmap(os.path.join(image_dir, "test.png"))
        pixmap = pixmap.scaled(400, 400)
        self.image_label.setPixmap(pixmap)
        
        #버튼
        self.logout_button = QPushButton("돌아가기", self)
        
        layout.addWidget(self.result_label)
        layout.addWidget(link_label)
        layout.addWidget(self.image_label)
        layout.addWidget(self.logout_button)

        
        # '돌아가기' 버튼을 누르면 메인 컨트롤러의 화면 전환 함수를 호출
        self.logout_button.clicked.connect(switch_to_search)
        
        
        
    def result_content(self, content):
        self.result_label.setText(content)
        
        

# --- 1. 클릭 가능한 커스텀 지역 아이템 생성 ---
# QGraphicsPolygonItem을 상속받아 마우스 이벤트를 처리하고 시그널을 발생시킵니다.
class ClickableRegionItem(QGraphicsObject):
    clicked = pyqtSignal(str)

    def __init__(self, polygon, name, parent=None):
        super().__init__(parent)
        
        self.if_toggled = False
        self.if_hovering = False
        
        self.polygon = polygon # 다각형 정보를 멤버 변수로 저장
        self.name = name
        
        self.default_brush = QBrush(QColor("#3e4451"))
        self.hover_brush = QBrush(QColor("#61afef"))
        self.toggled_brush = QBrush(QColor("#FF3A14"))
        self.current_brush = self.default_brush
        
        self.setAcceptHoverEvents(True)

    def boundingRect(self):
        return self.polygon.boundingRect()

    def paint(self, painter, option, widget):
        painter.setBrush(self.current_brush)
        painter.setPen(QPen(QColor("white"), 2))
        painter.drawPolygon(self.polygon)

    def hoverEnterEvent(self, event):
        self.if_hovering = not self.if_hovering
        self.current_brush = self.hover_brush
        self.update() # 아이템을 다시 그리도록 요청
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self.if_hovering = not self.if_hovering
        if not self.if_toggled:
            self.current_brush = self.default_brush
        else:
            self.current_brush = self.toggled_brush
        self.update() # 아이템을 다시 그리도록 요청
        super().hoverLeaveEvent(event)

    def mousePressEvent(self, event):
        if self.if_hovering:
            self.clicked.emit(self.name)
            super().mousePressEvent(event)
        
    def toggled(self):
        self.current_brush = self.toggled_brush
        self.update()
        
    def untoggled(self):
        if self.if_hovering:
            self.current_brush = self.hover_brush
        else:
            self.current_brush = self.default_brush
        self.update()

# --- 2. 메인 윈도우 생성 ---
class MapWindow(QWidget):
    def __init__(self, switch_to_search):
        super().__init__()
        
        self.if_toggled = False
        self.regions = []
        
        # QWidget은 setWindowTitle 이나 setGeometry를 직접 사용하지 않음
        # 크기와 위치는 QStackedWidget이 관리해 줌
        
        self.switch_to_search = switch_to_search

        # QWidget에 자식 위젯들을 배치하기 위한 레이아웃 생성
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0) # 여백을 없애 꽉 채움

        # --- Graphics View Framework 3요소 생성 ---
        # 1. 도화지 (Scene)
        self.scene = QGraphicsScene()
        
        # 2. 관점 (View)
        self.view = QGraphicsView(self.scene) # parent를 self로 지정할 필요 없음
        self.view.setRenderHint(QPainter.Antialiasing)
        self.view.setBackgroundBrush(QBrush(QColor("#282c34")))
        
        # 레이아웃에 view를 추가
        layout.addWidget(self.view)

        # --- 3. 객체 (Items) 생성 및 Scene에 추가 ---
        self.populate_map_from_svg(os.path.join(image_dir, "busan_map.svg"))
        
        # 돌아가기 버튼
        self.return_button = QPushButton("돌아가기")
        self.return_button.setFixedHeight(80)
        self.return_button.clicked.connect(switch_to_search)
        layout.addWidget(self.return_button)
        
    def populate_map_from_svg(self, svg_file_path):
        # SVG 파일을 파싱하여 SVG 객체를 생성합니다.
        svg = SVG.parse(svg_file_path)
        all_regions = {}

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
                        
                all_regions[element.id] = points

        # QGraphicsObject 생성
        for name, points in all_regions.items():
            polygon = QPolygonF(points)
            region = ClickableRegionItem(polygon, name)
            region.clicked.connect(self.on_region_clicked)
            self.scene.addItem(region)
    

    # 지역이 클릭되었을 때 호출될 슬롯
    def on_region_clicked(self, region_name):
        if not region_name in self.regions:
            self.regions.append(region_name)
        else:
            self.regions.remove(region_name)
        sender = self.sender()
        sender.if_toggled = not sender.if_toggled
        if sender.if_toggled:
            sender.toggled()
        else:
            sender.untoggled()
        print(self.regions)
        
            
            
class MainController(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("whagong_1.2")
        
        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)
        
        self.search_page = SearchApp(self.switch_to_result, self.switch_to_map)
        self.result_page = ResultPage(self.switch_to_search)
        self.map_page = MapWindow(self.switch_to_search)
        
        self.stacked_widget.addWidget(self.search_page)
        self.stacked_widget.addWidget(self.result_page)
        self.stacked_widget.addWidget(self.map_page)
        
        self.resize(1080, 720)
        self.show()
        
    #화면 전환 함수
    def switch_to_result(self):
        self.result_page.result_content(self.search_page.now_content)
        self.stacked_widget.setCurrentIndex(1)
    
    def switch_to_search(self):
        self.stacked_widget.setCurrentIndex(0)
        self.search_page.region_text.setText(','.join(self.map_page.regions))
        
    def switch_to_map(self):
        self.stacked_widget.setCurrentIndex(2)
        

    

if __name__ == '__main__':
    app = QApplication(sys.argv)
    controller = MainController()
    sys.exit(app.exec_())
    