from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QStackedWidget,
    QScrollArea,
    QSizePolicy,
    QMessageBox,
)

from app.styles import APP_STYLE
from app.pages.method_dialog import MethodDialog


METHODS = [
    {
        "name": "Doolittle",
        "category": "LINEAR SYSTEMS",
        "description": "LU decomposition using lower and upper triangular matrices.",
        "symbol": "LU",
    },
    {
        "name": "Jacobi",
        "category": "LINEAR SYSTEMS",
        "description": "Solve linear systems using simultaneous iterative updates.",
        "symbol": "J",
    },
    {
        "name": "Gauss-Seidel",
        "category": "LINEAR SYSTEMS",
        "description": "Iterative solution using the latest available values.",
        "symbol": "GS",
    },
    {
        "name": "Bisection",
        "category": "ROOT FINDING",
        "description": "Find roots by repeatedly halving a valid interval.",
        "symbol": "BI",
    },
    {
        "name": "Newton-Raphson",
        "category": "ROOT FINDING",
        "description": "Find roots using function values and derivatives.",
        "symbol": "NR",
    },
    {
        "name": "Fixed Point",
        "category": "ROOT FINDING",
        "description": "Approximate roots through successive iterations.",
        "symbol": "FP",
    },
    {
        "name": "False Position",
        "category": "ROOT FINDING",
        "description": "Estimate roots using linear interpolation.",
        "symbol": "RF",
    },
]


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Numerical Methods Studio")

        icon_path = (
            Path(__file__).resolve().parent.parent
            / "assets" / "icons" / "app_icon.ico"
        )
        self.setWindowIcon(QIcon(str(icon_path)))

        self.resize(1440, 900)
        self.setMinimumSize(1050, 700)
        self.setStyleSheet(APP_STYLE)

        self.current_dialog = None

        self.central = QWidget()
        self.central.setObjectName("centralWidget")
        self.setCentralWidget(self.central)

        self.main_layout = QHBoxLayout(self.central)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        self.stack = QStackedWidget()

        self.build_sidebar()
        self.build_pages()

        self.main_layout.addWidget(self.sidebar)
        self.main_layout.addWidget(self.stack, 1)

        self.show_dashboard()

    def build_sidebar(self):

        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(265)

        layout = QVBoxLayout(self.sidebar)
        layout.setContentsMargins(17, 25, 17, 20)
        layout.setSpacing(10)

        brand = QLabel("NUMERICAL")
        brand.setObjectName("brand")

        accent = QLabel("METHODS STUDIO")
        accent.setObjectName("brandAccent")

        layout.addWidget(brand)
        layout.addWidget(accent)
        layout.addSpacing(35)

        self.nav_buttons = []

        self.add_nav_label(layout, "WORKSPACE")

        self.dashboard_btn = self.create_nav_button(
            "⌂   Dashboard", layout, self.show_dashboard
        )

        self.methods_btn = self.create_nav_button(
            "▦   All Methods", layout, self.show_methods
        )

        layout.addSpacing(25)

        self.add_nav_label(layout, "LIBRARY")

        self.history_btn = self.create_nav_button(
            "◷   Calculation History", layout, self.show_history
        )

        layout.addStretch()

        team = QFrame()
        team.setObjectName("teamPanel")

        team_layout = QVBoxLayout(team)
        team_layout.setContentsMargins(13, 14, 13, 14)
        team_layout.setSpacing(6)

        title = QLabel("PROJECT TEAM")
        title.setObjectName("sectionLabel")

        names = [
            ("Youssef Mohamed Elsayed Talaat", "TEAM LEADER • 4241151"),
            ("Ibrahim Waleed Hosny Alnady", "TEAM MEMBER • 4241130"),
        ]

        team_layout.addWidget(title)

        for name, role in names:
            name_label = QLabel(name)
            name_label.setObjectName("teamName")
            name_label.setWordWrap(True)

            role_label = QLabel(role)
            role_label.setObjectName("teamRole")

            team_layout.addWidget(name_label)
            team_layout.addWidget(role_label)

        layout.addWidget(team)

        footer = QLabel("NUMERICAL METHODS STUDIO • 2026")
        footer.setObjectName("sidebarFooter")
        footer.setAlignment(Qt.AlignCenter)
        footer.setWordWrap(True)

        layout.addWidget(footer)

    def add_nav_label(self, layout, text):

        label = QLabel(text)
        label.setObjectName("sectionLabel")
        layout.addWidget(label)

    def create_nav_button(self, text, layout, callback):

        button = QPushButton(text)
        button.setObjectName("navButton")
        button.setCheckable(True)
        button.setCursor(Qt.PointingHandCursor)
        button.setMinimumHeight(44)

        button.clicked.connect(callback)

        layout.addWidget(button)
        self.nav_buttons.append(button)

        return button

    def set_active_nav(self, active):

        for button in self.nav_buttons:
            button.setChecked(button is active)

    def build_pages(self):

        self.dashboard_page = self.create_scroll_page()
        self.methods_page = self.create_scroll_page()
        self.history_page = self.create_scroll_page()

        self.stack.addWidget(self.dashboard_page)
        self.stack.addWidget(self.methods_page)
        self.stack.addWidget(self.history_page)

        self.populate_dashboard()
        self.populate_methods()
        self.populate_history()

    def create_scroll_page(self):

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )
        scroll.setObjectName("pageScroll")

        content = QWidget()
        content.setObjectName("pageContent")
        content.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Minimum
        )

        layout = QVBoxLayout(content)
        layout.setContentsMargins(34, 28, 34, 32)
        layout.setSpacing(22)

        scroll.setWidget(content)
        scroll.content_layout = layout

        return scroll

    def create_topbar(self, title, subtitle):

        frame = QFrame()
        frame.setObjectName("topbar")
        frame.setMinimumHeight(88)

        layout = QHBoxLayout(frame)
        layout.setContentsMargins(21, 15, 21, 15)

        text_layout = QVBoxLayout()

        heading = QLabel(title)
        heading.setObjectName("pageTitle")

        description = QLabel(subtitle)
        description.setObjectName("subtitle")
        description.setWordWrap(True)

        text_layout.addWidget(heading)
        text_layout.addWidget(description)

        layout.addLayout(text_layout, 1)

        status = QLabel("●  SYSTEM READY")
        status.setObjectName("systemStatus")
        layout.addWidget(status)

        return frame

    def create_section_title(self, title, subtitle=None):

        container = QWidget()

        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        heading = QLabel(title)
        heading.setObjectName("contentSectionTitle")
        layout.addWidget(heading)

        if subtitle:
            description = QLabel(subtitle)
            description.setObjectName("subtitle")
            description.setWordWrap(True)
            layout.addWidget(description)

        return container

    def create_stat_card(self, title, value, note):

        card = QFrame()
        card.setObjectName("statCard")
        card.setMinimumHeight(132)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 15)
        layout.setSpacing(7)

        title_label = QLabel(title)
        title_label.setObjectName("statTitle")

        value_label = QLabel(value)
        value_label.setObjectName("statValue")

        note_label = QLabel(note)
        note_label.setObjectName("statNote")
        note_label.setWordWrap(True)

        layout.addWidget(title_label)
        layout.addWidget(value_label)
        layout.addWidget(note_label)
        layout.addStretch()

        return card

    def create_method_card(self, method):

        card = QFrame()
        card.setObjectName("methodCard")
        card.setMinimumHeight(205)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 0)

        button = QPushButton()
        button.setObjectName("methodButton")
        button.setCursor(Qt.PointingHandCursor)
        button.setMinimumHeight(205)

        button_layout = QVBoxLayout(button)
        button_layout.setContentsMargins(18, 17, 18, 16)
        button_layout.setSpacing(11)

        top = QHBoxLayout()

        symbol = QLabel(method["symbol"])
        symbol.setObjectName("methodSymbol")
        symbol.setFixedSize(43, 43)
        symbol.setAlignment(Qt.AlignCenter)

        category = QLabel(method["category"])
        category.setObjectName("badge")
        category.setAlignment(Qt.AlignCenter)

        top.addWidget(symbol)
        top.addStretch()
        top.addWidget(category)

        name = QLabel(method["name"])
        name.setObjectName("methodName")
        name.setWordWrap(True)

        description = QLabel(method["description"])
        description.setObjectName("methodDescription")
        description.setWordWrap(True)

        open_label = QLabel("OPEN METHOD  →")
        open_label.setObjectName("openMethodLabel")

        button_layout.addLayout(top)
        button_layout.addWidget(name)
        button_layout.addWidget(description)
        button_layout.addStretch()
        button_layout.addWidget(open_label)

        layout.addWidget(button)

        button.clicked.connect(
            lambda checked=False, item=method:
            self.open_method(item)
        )

        return card

    def add_method_grid(self, layout, methods):

        grid = QGridLayout()
        grid.setHorizontalSpacing(18)
        grid.setVerticalSpacing(18)

        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)

        for index, method in enumerate(methods):
            grid.addWidget(
                self.create_method_card(method),
                index // 2,
                index % 2
            )

        layout.addLayout(grid)

    def create_footer(self):

        footer = QLabel(
            "NUMERICAL METHODS STUDIO | "
            "Youssef Talaat & Ibrahim Alnady | 2026"
        )

        footer.setObjectName("contentFooter")
        footer.setAlignment(Qt.AlignCenter)
        footer.setWordWrap(True)

        return footer

    def populate_dashboard(self):

        layout = self.dashboard_page.content_layout

        layout.addWidget(
            self.create_topbar(
                "Dashboard",
                "Your workspace for numerical computation and analysis."
            )
        )

        welcome = QLabel(
            "Welcome to Numerical Methods Studio"
        )
        welcome.setObjectName("welcomeTitle")
        welcome.setWordWrap(True)

        description = QLabel(
            "Explore numerical algorithms, solve mathematical "
            "problems, and inspect detailed computation results."
        )
        description.setObjectName("welcomeDescription")
        description.setWordWrap(True)

        layout.addWidget(welcome)
        layout.addWidget(description)

        stats = QGridLayout()
        stats.setHorizontalSpacing(14)

        cards = [
            ("AVAILABLE METHODS", "7", "Numerical algorithms"),
            ("METHOD CATEGORIES", "2", "Linear systems & root finding"),
            ("PROJECT MEMBERS", "2", "University project team"),
            ("CALCULATION ENGINE", "READY", "Seven methods implemented"),
        ]

        for i, (title, value, note) in enumerate(cards):
            stats.addWidget(
                self.create_stat_card(title, value, note),
                0, i
            )

        layout.addLayout(stats)

        for category, title, subtitle in [
            (
                "LINEAR SYSTEMS",
                "Linear Systems",
                "Methods for solving systems of linear equations."
            ),
            (
                "ROOT FINDING",
                "Root Finding",
                "Methods for approximating nonlinear equation roots."
            ),
        ]:
            layout.addWidget(
                self.create_section_title(title, subtitle)
            )

            self.add_method_grid(
                layout,
                [
                    method for method in METHODS
                    if method["category"] == category
                ]
            )

        layout.addWidget(self.create_footer())

    def populate_methods(self):

        layout = self.methods_page.content_layout

        layout.addWidget(
            self.create_topbar(
                "All Numerical Methods",
                "Choose an algorithm to start a calculation."
            )
        )

        for category, title in [
            ("LINEAR SYSTEMS", "Linear Systems"),
            ("ROOT FINDING", "Root Finding"),
        ]:
            layout.addWidget(self.create_section_title(title))

            self.add_method_grid(
                layout,
                [
                    method for method in METHODS
                    if method["category"] == category
                ]
            )

        layout.addWidget(self.create_footer())

    def populate_history(self):

        layout = self.history_page.content_layout

        layout.addWidget(
            self.create_topbar(
                "Calculation History",
                "Review your previously saved calculations."
            )
        )

        panel = QFrame()
        panel.setObjectName("placeholderPanel")

        panel_layout = QVBoxLayout(panel)

        title = QLabel("Your calculation history")
        title.setObjectName("panelTitle")

        description = QLabel(
            "Saved calculations will appear here."
        )
        description.setObjectName("subtitle")
        description.setWordWrap(True)

        panel_layout.addWidget(title)
        panel_layout.addWidget(description)

        layout.addWidget(panel)
        layout.addWidget(self.create_footer())

    def open_method(self, method):

        self.set_active_nav(self.methods_btn)

        try:
            dialog = MethodDialog(method["name"], self)
            self.current_dialog = dialog
            dialog.exec()
            self.current_dialog = None

        except Exception as error:
            self.current_dialog = None

            QMessageBox.critical(
                self,
                "Method Error",
                f"Could not open {method['name']}:\n\n{error}"
            )

    def show_dashboard(self):

        self.set_active_nav(self.dashboard_btn)
        self.stack.setCurrentWidget(self.dashboard_page)

    def show_methods(self):

        self.set_active_nav(self.methods_btn)
        self.stack.setCurrentWidget(self.methods_page)

    def show_history(self):

        self.set_active_nav(self.history_btn)
        self.stack.setCurrentWidget(self.history_page)
