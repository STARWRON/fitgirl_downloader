from backend.backend_base import fetch_download_links, download
from exception_definitions import *
import json, os
from typing import Callable

def load_config():
    """
    Load the config file of all possible hosts
    :return: list of all host configs
    """
    script_directory = os.path.dirname(os.path.abspath(__file__))
    config_path = os.path.join(script_directory, "host_configs.json")
    with open(config_path, "r") as file:
         return json.load(file)

class Backend:
    """
    :param fitgirl_url: URL to Fitgirl game page
    """
    def __init__(self, fitgirl_url: str):
        self.fitgirl_url = fitgirl_url

        self.host_download_urls = {}
        host_list = load_config()

        for host in host_list:
            try:
                links = fetch_download_links(self.fitgirl_url, host['url'])
                self.host_download_urls[host['display_name']] = links
            except InvalidHost:
                continue

    def fetch_available_hosts(self) -> dict:
        """
        :return: All host URLs
        """
        return self.host_download_urls

    def download_from_host(
            self,
            host: str,
            directory: str,
            download_threads: int,
            update_individual_progress: Callable[[str, int, int | None], None],
            update_global_progress: Callable[[int, int, str], None]
    ):
        """
        Download all files from host.
        :param host: Host name
        :param directory: Directory to download files to
        :param download_threads: Amount of downloads at any time
        :param update_individual_progress: Function to update global progress
        :param update_global_progress:
        """
        if not host in self.host_download_urls:
            raise InvalidHost(host)
        if download_threads <= 0:
            raise ValueError("Cannot preform with 0 or less download threads")
        download(
            self.host_download_urls[host],
            directory,
            download_threads,
            update_individual_progress,
            update_global_progress
        )
