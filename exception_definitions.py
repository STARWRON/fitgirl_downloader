from typing import Literal

class InvalidLink(Exception):
    def __init__(self, level: Literal["Fitgirl", "Download"], message: str = ""):
        """
        :param level: What stage failed (Required)
        :param message: Extra details (Optional)
        """
        if message == "":
            super().__init__(f"{level} failed")
        else:
            super().__init__(f"{level} failed: {message}")

class HtmlError(Exception):
    def __init__(self, message: str = ""):
        """
        :param message: Exception details (Recommended)
        """
        if message == "":
            super().__init__("HTML request failed")
        else:
            super().__init__(f"HTML request failed: {message}")

class InvalidHost(Exception):
    def __init__(self, hoster: str):
        """
        :param hoster: The name of the download host
        """
        super().__init__(f"{hoster} is not a valid hoster for this game")

class DownloadError(Exception):
    def __init__(self, url, error):
        """
        :param url: Download URL
        :param error: Information about the issue
        """
        super().__init__(f"Error downloading {url}: {error}")