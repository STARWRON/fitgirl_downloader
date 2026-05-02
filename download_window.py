from PySide6.QtWidgets import QDialog, QVBoxLayout, QPushButton, QComboBox, QSpinBox, QHBoxLayout, QWidget, QLabel, QProgressBar
from backend.backend_manager import Backend
from typing import Literal, Callable, Dict
from exception_definitions import *

def get_part_string(input_string: str) -> str:
    """
    Extracts the `partxx` from a Fitgirl download link. Link must be to a .rar file
    :param input_string: The download link
    :return: The `partxx`
    """
    rar_suffix = ".rar"
    # 1. Check if the string ends with ".rar"
    if input_string.endswith(rar_suffix):
        # 2. Remove the ".rar" from the end
        trimmed_string = input_string[:-len(rar_suffix)]
    else:
        # If not ending with ".rar", this is an error for your use case
        raise ValueError("Input string does not end with '.rar'")

    # 3. Find the last dot '.'
    last_dot_idx = trimmed_string.rfind('.')

    # 4. Extract everything after the last dot, or the whole string if no dot
    if last_dot_idx == -1:
        result_string = trimmed_string  # No dot found
    else:
        result_string = trimmed_string[last_dot_idx + 1 :]

    return result_string


class DownloadThreadProgressBar(QWidget):
    def __init__(self, url: str) -> None:
        """
        :param url: url to download link (used as identifier and is used to fetch the name)
        """
        super().__init__()

        self.url = url
        layout = QHBoxLayout()

        # A small utility to prettify the URL can be implemented elsewhere
        layout.addWidget(QLabel(f"{get_part_string(self.url)}:"))

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 1) # Sets a 'temporary' empty progressbar on init
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("0 MiB") # Initial label

        self.max_size_label = QLabel("") # Will show total size if known
        layout.addWidget(self.progress_bar)
        layout.addWidget(self.max_size_label)

        self.setLayout(layout)

    def update_values(self, bytes_downloaded: int, bytes_max: int | None) -> None:
        """
        Updates the progress bar with new data, displayed in MiB.
        :param bytes_downloaded: How much data has been downloaded in bytes.
        :param bytes_max: How big the file is in bytes. Put in None if not known.
        """
        # Proper MiB conversion
        downloaded_mib = bytes_downloaded / (1024 * 1024)
        bar_text = f"{downloaded_mib:.2f} MiB"

        if bytes_max is not None and bytes_max > 0:
            self.progress_bar.setMaximum(bytes_max)
            self.progress_bar.setValue(bytes_downloaded)
            max_mib = bytes_max / (1024 * 1024)
            self.max_size_label.setText(f"/ {max_mib:.2f} MiB")
        else:
            self.progress_bar.setMaximum(0) # set indeterminate state
            self.progress_bar.setMinimum(0)
            self.progress_bar.setValue(0)
            self.max_size_label.setText("")
        self.progress_bar.setFormat(bar_text)

    def set_complete(self) -> None:
        """
        Turns the progress bar green.
        """
        self.progress_bar.setStyleSheet("""
                    QProgressBar::chunk {
                        background-color: #46c946;   /* bright green */
                    }
                """)

    def set_issue(self, message: str):
        """
        Turns the progress bar red and displays the error message
        """
        self.progress_bar.setStyleSheet("""
                    QProgressBar::chunk {
                        background-color: #d42b33;   /* (maybe angry) red */
                    }
                """)
        error_notice_text = "<span style='color:#d42b33;'>Download failed: Hover for more details</span>"
        if self.progress_bar.maximum() == 0 and self.progress_bar.minimum() == 0: # Remove indeterminate state
            self.progress_bar.setMaximum(1)
            self.progress_bar.setValue(1) # to make the entire bar red
        self.max_size_label.setToolTip(message)
        self.max_size_label.setText(f"{self.max_size_label.text()} | {error_notice_text}" if not self.max_size_label.text() == "" else error_notice_text)

class DownloadThreadProgressBarManager(QWidget):
    def __init__(self, total_downloads: int = 0) -> None:
        super().__init__()
        self.layout = QVBoxLayout()

        self.progress_bars: Dict[str, DownloadThreadProgressBar] = {}

        self.total_progress_bar = QProgressBar()
        self.total_progress_bar.setRange(0, total_downloads)
        self.total_progress_bar.setValue(0)
        self.total_progress_bar.setFormat(f"%v% / %m%")
        self.layout.addWidget(self.total_progress_bar)

        self.setLayout(self.layout)

    def update_progress_bar(self, url: str, bytes_downloaded: int, bytes_max: int | None) -> None:
        """
        Updates the referenced progress bar, or creates it if said progress bar does not exist.
        :param url: URL to reference the correct progress bar.
        :param bytes_downloaded: How much data has been downloaded in bytes.
        :param bytes_max: How big the file is in bytes. Put in None if not known.
        """
        if not url in self.progress_bars:
            progress_bar = DownloadThreadProgressBar(url)
            self.layout.addWidget(progress_bar)
            self.progress_bars[url] = progress_bar
        self.progress_bars[url].update_values(bytes_downloaded, bytes_max)

    def report_download_complete(self, completed_downloads: int, total_downloads: int, url: str) -> None:
        """
        Updates the total progress bar.
        :param completed_downloads: How many downloads have been completed.
        :param total_downloads: How many downloads there are
        :param url: The URL of the completed download
        """
        self.total_progress_bar.setMaximum(total_downloads)
        self.total_progress_bar.setValue(completed_downloads)
        if url not in self.progress_bars:
            # Optionally, add a new bar with just error display
            bar = DownloadThreadProgressBar(url)
            self.layout.addWidget(bar)
            self.progress_bars[url] = bar
        self.progress_bars[url].set_complete()

    def report_download_error(self, url: str, error: str) -> None:
        """
        Displays the download message on the progress bar representing the one with the download issue
        :param url: The URL of the download that has an issue
        :param error: The message
        """
        if url not in self.progress_bars:
            # Optionally, add a new bar with just error display
            bar = DownloadThreadProgressBar(url)
            self.layout.addWidget(bar)
            self.progress_bars[url] = bar
        self.progress_bars[url].set_issue(error)
        self.progress_bars[url].set_issue(error)

class download_window(QDialog):
    def __init__(self):
        super().__init__()
        

    def trigger_download():
        pass

    def open_download_window(backend: Backend) -> None:
        """
        Open a download window for downloading from queried hosts
        :param backend: Backend object
        """
        window = QDialog()
        window.setWindowTitle("Download")
        main_layout = QVBoxLayout()

        define_layout = QHBoxLayout()


        download_hosts = backend.fetch_available_hosts()
        download_host_names = [key for key, hosts in download_hosts.items()]
        download_host_selector = QComboBox()
        download_host_selector.addItems(download_host_names)

        download_thread_count = QSpinBox()
        download_thread_count.setMinimum(1) # Default max is 99, which is WAY more than anyone should ever use
        download_thread_count.setValue(1)