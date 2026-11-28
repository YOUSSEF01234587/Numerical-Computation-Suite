
APP_STYLE = """
/* =========================================
   GLOBAL
========================================= */

* {
    font-family: "Segoe UI";
    font-size: 13px;
}

QMainWindow,
QWidget#centralWidget {
    background-color: #F4F7FB;
    color: #172B4D;
}

/* =========================================
   SIDEBAR
========================================= */

QFrame#sidebar {
    background-color: #172B4D;
    border-right: 1px solid #243B5A;
}

QLabel#brand {
    color: #FFFFFF;
    font-size: 23px;
    font-weight: 900;
}

QLabel#brandAccent {
    color: #60A5FA;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2px;
}

QLabel#sectionLabel {
    color: #9AABC3;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.4px;
}

/* Navigation */

QPushButton#navButton {
    background-color: transparent;
    color: #D5DFEC;
    border: none;
    border-radius: 9px;
    padding: 12px 14px;
    text-align: left;
    font-size: 13px;
    font-weight: 600;
}

QPushButton#navButton:hover {
    background-color: #263D5D;
    color: #FFFFFF;
}

QPushButton#navButton:checked {
    background-color: #294A70;
    color: #FFFFFF;
    border-left: 3px solid #60A5FA;
    font-weight: 800;
}

/* Team */

QFrame#teamPanel {
    background-color: #203755;
    border: 1px solid #355477;
    border-radius: 11px;
}

QLabel#teamName {
    color: #FFFFFF;
    font-size: 12px;
    font-weight: 700;
}

QLabel#teamRole {
    color: #AFC4DE;
    font-size: 10px;
    font-weight: 600;
}

QLabel#sidebarFooter {
    color: #91A6C0;
    font-size: 9px;
    font-weight: 600;
    padding-top: 8px;
}

/* =========================================
   MAIN PAGE
========================================= */

QScrollArea#pageScroll {
    border: none;
    background-color: #F4F7FB;
}

QWidget#pageContent {
    background-color: #F4F7FB;
}

/* Top bar */

QFrame#topbar {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 13px;
}

QLabel#pageTitle {
    color: #172B4D;
    font-size: 23px;
    font-weight: 800;
}

QLabel#subtitle {
    color: #52637A;
    font-size: 12px;
}

QLabel#systemStatus {
    color: #15803D;
    font-size: 10px;
    font-weight: 800;
}

/* Welcome */

QLabel#welcomeTitle {
    color: #172B4D;
    font-size: 26px;
    font-weight: 900;
}

QLabel#welcomeDescription {
    color: #52637A;
    font-size: 13px;
}

/* Section headings */

QLabel#contentSectionTitle {
    color: #172B4D;
    font-size: 20px;
    font-weight: 800;
}

/* =========================================
   STAT CARDS
========================================= */

QFrame#statCard {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 13px;
}

QFrame#statCard:hover {
    border: 1px solid #93C5FD;
    background-color: #FBFDFF;
}

QLabel#statTitle {
    color: #64748B;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 0.5px;
}

QLabel#statValue {
    color: #172B4D;
    font-size: 27px;
    font-weight: 900;
}

QLabel#statNote {
    color: #52637A;
    font-size: 11px;
}

/* =========================================
   METHOD CARDS
========================================= */

QFrame#methodCard {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
}

QFrame#methodCard:hover {
    border: 1px solid #60A5FA;
    background-color: #FDFEFF;
}

QPushButton#methodButton {
    background-color: transparent;
    color: #172B4D;
    border: none;
    border-radius: 13px;
    text-align: left;
    padding: 0;
}

QPushButton#methodButton:hover {
    background-color: #F8FBFF;
}

QLabel#methodSymbol {
    background-color: #E8F1FF;
    color: #1D4ED8;
    border: 1px solid #D5E5FF;
    border-radius: 10px;
    font-size: 14px;
    font-weight: 900;
}

QLabel#badge {
    background-color: #EAF2FF;
    color: #1D4ED8;
    border: 1px solid #D6E5FF;
    border-radius: 6px;
    padding: 5px 9px;
    font-size: 9px;
    font-weight: 800;
}

QLabel#methodName {
    color: #172B4D;
    font-size: 18px;
    font-weight: 800;
}

QLabel#methodDescription {
    color: #52637A;
    font-size: 12px;
}

QLabel#openMethodLabel {
    color: #2563EB;
    font-size: 10px;
    font-weight: 900;
}

/* =========================================
   PANELS
========================================= */

QFrame#placeholderPanel {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
}

QLabel#panelTitle {
    color: #172B4D;
    font-size: 22px;
    font-weight: 800;
}

/* =========================================
   BUTTONS
========================================= */

QPushButton#primaryButton {
    background-color: #2563EB;
    color: #FFFFFF;
    border: none;
    border-radius: 9px;
    padding: 11px 20px;
    font-weight: 700;
}

QPushButton#primaryButton:hover {
    background-color: #1D4ED8;
}

QPushButton#secondaryButton {
    background-color: #EFF4FA;
    color: #172B4D;
    border: 1px solid #D7E0EC;
    border-radius: 9px;
    padding: 10px 18px;
    font-weight: 600;
}

QPushButton#secondaryButton:hover {
    background-color: #E2ECF8;
    border: 1px solid #B8CCE5;
}

/* =========================================
   FOOTER
========================================= */

QLabel#contentFooter {
    color: #718096;
    font-size: 10px;
    padding: 12px;
}

/* =========================================
   SCROLLBAR
========================================= */

QScrollBar:vertical {
    background-color: #EDF2F7;
    width: 9px;
    margin: 2px;
    border-radius: 4px;
}

QScrollBar::handle:vertical {
    background-color: #B8C7D9;
    border-radius: 4px;
    min-height: 35px;
}

QScrollBar::handle:vertical:hover {
    background-color: #6B91C0;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0;
    border: none;
}

QScrollBar:horizontal {
    background-color: #EDF2F7;
    height: 8px;
    border-radius: 4px;
}

QScrollBar::handle:horizontal {
    background-color: #B8C7D9;
    border-radius: 4px;
    min-width: 30px;
}

QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {
    width: 0;
    border: none;
}
"""
