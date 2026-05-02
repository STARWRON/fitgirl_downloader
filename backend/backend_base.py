from bs4 import BeautifulSoup
import requests, os, threading
from exception_definitions import *
from typing import Callable, List
from urllib.parse import urlparse
import concurrent.futures

# Fetch download links

def report_invalid_rename_link(url: str) -> None:
    """
    Runs a simple check to see if link is a fake or not.
    Note that check is very simple.
    :param url: URL to check
    :return: Raises an InvalidLink exception
    """
    if url.find("fitgirl") or url.find("repacks"):
        raise InvalidLink("Fitgirl", "Link not from official site, probably scam site.\nThe only valid url is 'https://fitgirl-repacks.site'")
    else:
        raise InvalidLink("Fitgirl", "Link not from fitgirl game page")

def fetch_download_links(fitgirl_url: str, host_start_url: str) -> list:
    """
    Fetch all download links for a host
    :param fitgirl_url: URL to fitgirl game page
    :param host_start_url: URL to file host domain
    :return: List of download urls. Raises InvalidLink if fitgirl url is not valid. Raises InvalidHost if host does not have any available download links.
    """

    if not fitgirl_url.startswith("https://fitgirl-repacks.site"):
        report_invalid_rename_link(fitgirl_url)

    try:
        fitgirl_site = requests.get(fitgirl_url)
        fitgirl_site.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise HtmlError(str(e))

    fitgirl_soup = BeautifulSoup(fitgirl_site.text, "html.parser")

    links = []
    for dlinks in fitgirl_soup.find_all("div", class_="dlinks"):
        for a in dlinks.find_all("a", href=True):
            if a["href"].startswith(host_start_url):
                links.append(a["href"])

    if len(links) == 0:
        raise InvalidHost(host_start_url)

    return links


# Download files

def get_filename_from_url(url: str) -> str:
    """
    Fetches the name of a remote file
    :param url: download URL to file
    :return: name of the file at the download URL
    """
    path = urlparse(url).path
    filename = os.path.basename(path)
    return filename

def download_worker(
    url: str,
    target_directory: str,
    progress_callback: Callable[[str, int, int | None], None],
    overall_callback: Callable[[int, int, str], None],
    state: dict
) -> None:
    """
    Download a file to defined path, with support of progress bars.
    :param url: Download URL
    :param target_directory: Path to directory the file is to be saved in
    :param progress_callback: Reports current progress. Max will both be None if max size cannot be found(url, current, max)
    :param overall_callback: Is called when done. (total_completed_downloads, max_downloads, url)
    :param state: State of the overall callback for multi-worker activity
    :return:
    """
    try:
        filename = get_filename_from_url(url)
        save_path = os.path.join(target_directory, filename)

        with requests.get(url, stream=True) as response:
            response.raise_for_status()
            total_length = int(response.headers.get('content-length', 0))
            bytes_downloaded = 0
            chunk_size = 8192

            with open(save_path, 'wb') as file_handle:
                if total_length == 0:
                    for chunk in response.iter_content(chunk_size=chunk_size):
                        file_handle.write(chunk)
                        bytes_downloaded += len(chunk)
                        progress_callback(url, bytes_downloaded, None)
                else:
                    for chunk in response.iter_content(chunk_size=chunk_size):
                        file_handle.write(chunk)
                        bytes_downloaded += len(chunk)
                        progress_callback(url, bytes_downloaded, total_length)
                    progress_callback(url, total_length, total_length)
    except Exception as error:
        print(f"Error downloading {url}: {error}")
    finally:
        with state["counter_lock"]:
            state["completed_downloads_count"] += 1
            overall_callback(state["completed_downloads_count"], state["total_downloads_count"], url)

def download(
        download_urls: List[str],
         download_directory: str,
         download_worker_count: int,
         update_individual_progress: Callable[[str, int, int | None], None],
         update_global_progress: Callable[[int, int, str], None]
         ) -> None:
    """
    Download all files from URLs to specified folder
    :param download_urls: List of download URLs
    :param download_directory: Directory to download files to
    :param download_worker_count: Amount of downloads at any time
    :param update_individual_progress: Function to update global progress
    :param update_global_progress:
    """

    total_count = len(download_urls)
    download_state = {
        "completed_downloads_count": 0,
        "total_downloads_count": total_count,
        "counter_lock": threading.Lock(),  # ensures updates to the counter are thread-safe
    }

    with concurrent.futures.ThreadPoolExecutor(max_workers=download_worker_count) as executor:
        futures = []
        for url in download_urls:
            future = executor.submit(
                download_worker,
                url,
                download_directory,
                update_individual_progress,
                update_global_progress,
                download_state
            )
            futures.append(future)

        # Wait for all downloads to complete before exiting
        concurrent.futures.wait(futures)
