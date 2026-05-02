# Copyright 2026 STARWRON
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.

import os
import sys
from PySide6.QtWidgets import QApplication, QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QDialog
from PySide6.QtSvgWidgets import QSvgWidget
from typing_extensions import Literal
from backend.backend_manager import load_config, Backend
from exception_definitions import *

#icons
from icons.error_widget import ErrorWidget
from icons.checkmark_widget import CheckmarkWidget
from icons.crossmark_widget import CrossmarkWidget


class PopupSystem:
    @staticmethod
    def _popup_message(message, icon: Literal["Error", "Complete", "Cancel"]):
        popup_window = QDialog()
        popup_window.setWindowTitle(icon)
        layout = QVBoxLayout()
        match icon:
            case "Error":
                icon_widget = ErrorWidget(duration=1000)
            case "Complete":
                icon_widget = CheckmarkWidget()
            case "Cancel":
                icon_widget = CrossmarkWidget()
            case _:
                raise ValueError(f"Unknown icon name: {icon}")

        icon_widget.setFixedSize(100, 100)
        layout.addWidget(icon_widget)
        layout.addWidget(QLabel(message))

        ok_button = QPushButton("Ok")
        ok_button.clicked.connect(popup_window.accept)
        layout.addWidget(ok_button)

        icon_widget.start()

        popup_window.setLayout(layout)
        popup_window.exec()

    @staticmethod
    def raise_display_error(message: str) -> None:
        """
        Displays a message in a popup, with 'error' styling
        :param message: The message to display
        """
        PopupSystem._popup_message(message, "Error")


    @staticmethod
    def raise_display_complete(message: str) -> None:
        """
        Displays a message in a popup, with 'complete' styling
        :param message: The message to display
        """
        PopupSystem._popup_message(message, "Complete")


    @staticmethod
    def raise_display_cancel(message: str) -> None:
        """
        Displays a message in a popup, with 'cancel' styling
        :param message: The message to display
        """
        PopupSystem._popup_message(message, "Cancel")


class MainAPP:
    def __init__(self) -> None:
        self.app = QApplication(sys.argv)
        self.window = None
        self.download_links = None
        self.select_layout = None
        self.hosts = None
        self.host_display_states = {}
        self.url = ""
        self.update_hosts()
        self.init_ui()
        sys.exit(self.app.exec())

    def update_hosts(self) -> None:
        """
        Fetches what hosts are configured
        """
        raw_hosts = load_config()
        self.hosts = [host["display_name"] for host in raw_hosts]

    def query_hosts(self) -> None:
        """
        Queries all configured hosts and their download links. Updates the UI to display said hosts and links.
        """
        self.clear_layout(self.select_layout)
        self.url = self.url_entry.text()
        if self.url == "":
            PopupSystem.raise_display_error("No URL entered")
            return
        self.host_display_states = {}
        try:
            backend = Backend(self.url)
            available_hosts = backend.fetch_available_hosts()
        except InvalidLink as e:
            PopupSystem.raise_display_error(str(e))
            return

        for host_name, download_links in available_hosts.items():
            segment = QVBoxLayout()
            top_display = QHBoxLayout()
            download_link_display = QVBoxLayout()

            download_link_display_container_widget = QWidget()
            download_link_display_container_widget.setLayout(download_link_display)

            segment.addLayout(top_display)
            segment.addWidget(download_link_display_container_widget)
            download_link_display_container_widget.hide()

            dropdown_button = QPushButton("Expand")
            top_display.addWidget(dropdown_button)
            top_display.addWidget(QLabel(host_name))

            for link in download_links:
                download_link_display.addWidget(QLabel(link))

            def toggle(widget=download_link_display_container_widget, button=dropdown_button):
                if widget.isVisible():
                    button.setText("Expand")
                    widget.hide()
                else:
                    button.setText("Collapse")
                    widget.show()

            dropdown_button.clicked.connect(lambda checked=False: toggle())

            self.select_layout.addLayout(segment)

    def clear_layout(self, layout) -> None:
        """
        Clears a layout of all contents in it
        :param layout: Layout to empty
        """
        while layout.count():
            child = layout.takeAt(0)
            if child.widget():
                child.widget().setParent(None)  # Removes the widget from the UI
            elif child.layout():
                self.clear_layout(child.layout())  # Recursively clear any nested layouts

    def init_ui(self) -> None:
        # The main window (could be a more complex QMainWindow, but QWidget is easy for small apps)
        self.window = QWidget()
        self.window.setWindowTitle("Downloader")
        self.window.setGeometry(100, 100, 400, 200)  # x, y, width, height

        # Make a vertical layout for widgets
        main_layout = QVBoxLayout()

        # Add all primary sections
        menu_layout = QHBoxLayout()
        self.select_layout = QVBoxLayout()
        download_layout = QHBoxLayout()
        main_layout.addLayout(menu_layout)
        main_layout.addLayout(self.select_layout)
        main_layout.addLayout(download_layout)

        # Define menu layout
        self.url_entry = QLineEdit()
        download_link_query_button = QPushButton("Query")
        settings_button = QPushButton("Settings")
        logs_button = QPushButton("Logs")
        menu_layout.addWidget(self.url_entry)
        menu_layout.addWidget(download_link_query_button)
        menu_layout.addWidget(settings_button)
        menu_layout.addWidget(logs_button)
        download_link_query_button.clicked.connect(self.query_hosts)

        # Define download layout
        download_button = QPushButton("Download")
        download_layout.addWidget(download_button)

        # Start the Qt event loop (app keeps running until the user closes it)
        self.window.setLayout(main_layout)
        self.window.show()

if __name__ == '__main__':
    program = MainAPP()