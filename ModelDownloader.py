import requests
from bs4 import BeautifulSoup
import os
import time
from urllib.parse import urljoin, urlparse
import re


class NASA3DDownloader:
    def __init__(self, download_dir=r"Input your download path here"):
        self.base_url = "https://nasa3d.arc.nasa.gov"
        self.search_url = "https://nasa3d.arc.nasa.gov/search/satellite/model"
        self.download_dir = download_dir
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })

        # Create download directory
        if not os.path.exists(self.download_dir):
            os.makedirs(self.download_dir)

    def get_page_content(self, url):
        """Get page content with error handling"""
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"Error fetching {url}: {e}")
            return None

    def extract_model_links(self, html_content):
        """Extract individual model page links from search results"""
        soup = BeautifulSoup(html_content, 'html.parser')
        model_links = []

        # Look for links to individual model pages
        # These typically have patterns like /detail/... or contain model info
        links = soup.find_all('a', href=True)

        for link in links:
            href = link['href']
            # Filter for model detail pages
            if '/detail/' in href or '/model/' in href:
                full_url = urljoin(self.base_url, href)
                if full_url not in model_links:
                    model_links.append(full_url)

        return model_links

    def find_all_download_links(self, model_page_url):
        """Find all download links (any URL containing 'download') on a model's detail page"""
        print(f"Checking model page: {model_page_url}")

        html_content = self.get_page_content(model_page_url)
        if not html_content:
            return []

        soup = BeautifulSoup(html_content, 'html.parser')

        download_candidates = []

        # Method 1: Look for any links containing 'download' in the URL
        for link in soup.find_all('a', href=True):
            href = link['href']
            full_url = urljoin(self.base_url, href)

            # Check if URL contains 'download'
            if 'download' in href.lower() or 'download' in full_url.lower():
                link_text = link.get_text(strip=True)
                download_candidates.append((full_url, 'download', f"Download link: {link_text[:50]}"))

        # Method 2: Look for buttons with 'download' in onclick or data attributes
        try:
            for button in soup.find_all(['button', 'a']):
                # Check onclick attribute
                onclick = button.get('onclick', '')
                if onclick and 'download' in onclick.lower():
                    # Extract URLs from onclick
                    url_matches = re.findall(r'["\']([^"\']*download[^"\']*)["\']', onclick, re.I)
                    for url_match in url_matches:
                        full_url = urljoin(self.base_url, url_match)
                        button_text = button.get_text(strip=True)
                        download_candidates.append((full_url, 'download', f"Button onclick: {button_text[:50]}"))

                # Check data attributes
                for attr_name, attr_value in button.attrs.items():
                    if isinstance(attr_value, str) and 'download' in attr_value.lower():
                        full_url = urljoin(self.base_url, attr_value)
                        button_text = button.get_text(strip=True)
                        download_candidates.append((full_url, 'download', f"Button {attr_name}: {button_text[:50]}"))
        except Exception as e:
            print(f"Warning: Error in Method 2: {e}")

        # Method 3: Look in script tags for download URLs
        try:
            scripts = soup.find_all('script')
            for script in scripts:
                if script.string:
                    # Look for URLs containing 'download'
                    download_matches = re.findall(r'["\']([^"\']*download[^"\']*)["\']', script.string, re.I)
                    for match in download_matches:
                        # Skip if it's just a word 'download' without URL structure
                        if '/' in match or '.' in match:
                            full_url = urljoin(self.base_url, match)
                            download_candidates.append((full_url, 'download', "JavaScript URL"))
        except Exception as e:
            print(f"Warning: Error in Method 3: {e}")

        # Method 4: Look for form actions with 'download'
        try:
            forms = soup.find_all('form')
            for form in forms:
                action = form.get('action', '')
                if 'download' in action.lower():
                    form_url = urljoin(self.base_url, action)
                    download_candidates.append((form_url, 'download', f"Form action: {action}"))
        except Exception as e:
            print(f"Warning: Error in Method 4: {e}")

        # Method 5: Look for specific NASA download URL patterns
        try:
            # Look for patterns like /download/528/859
            download_pattern_matches = re.findall(r'/download/\d+/\d+', html_content, re.I)
            for match in download_pattern_matches:
                full_url = urljoin(self.base_url, match)
                download_candidates.append((full_url, 'download', f"NASA download pattern: {match}"))
        except Exception as e:
            print(f"Warning: Error in Method 5: {e}")

        # Remove duplicates
        unique_downloads = []
        seen_urls = set()
        for url, file_type, source in download_candidates:
            if url not in seen_urls:
                unique_downloads.append((url, file_type, source))
                seen_urls.add(url)

        return unique_downloads

    def check_download_url(self, url):
        """Check what type of file a download URL serves"""
        try:
            print(f"    Checking download URL: {url}")

            # Make a HEAD request to check content type and headers
            response = self.session.head(url, timeout=15, allow_redirects=True)

            if response.status_code == 200:
                # Check Content-Type header
                content_type = response.headers.get('content-type', '').lower()
                content_length = response.headers.get('content-length', 'unknown')

                print(f"    Content-Type: {content_type}, Size: {content_length} bytes")

                # Try to get filename from Content-Disposition header
                content_disp = response.headers.get('content-disposition', '')
                filename = None
                file_ext = 'bin'  # default extension

                if 'filename=' in content_disp:
                    filename_match = re.search(r'filename[^;=\n]*=(([\'"]).*?\2|[^;\n]*)', content_disp)
                    if filename_match:
                        filename = filename_match.group(1).strip('"\'')
                        if '.' in filename:
                            file_ext = filename.split('.')[-1].lower()

                # If no filename in headers, try to determine from content-type
                if not filename:
                    if 'zip' in content_type:
                        file_ext = 'zip'
                    elif 'octet-stream' in content_type or 'binary' in content_type:
                        file_ext = 'bin'
                    elif 'json' in content_type:
                        file_ext = 'json'
                    elif 'text' in content_type:
                        file_ext = 'txt'
                    elif 'model' in content_type:
                        file_ext = 'model'

                return response.url, file_ext, filename
            else:
                print(f"    HTTP {response.status_code}")
                return None, None, None

        except Exception as e:
            print(f"    Error checking URL: {e}")
            return None, None, None

    def download_file(self, url, filename):
        """Download a file with progress indication"""
        try:
            print(f"Downloading: {filename}")
            response = self.session.get(url, stream=True, timeout=60)
            response.raise_for_status()

            file_path = os.path.join(self.download_dir, filename)

            # Get file size for progress tracking
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0

            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)

                        if total_size > 0:
                            percent = (downloaded / total_size) * 100
                            print(f"\rProgress: {percent:.1f}%", end='', flush=True)

            print(f"\n✓ Downloaded: {filename} ({downloaded} bytes)")
            return True

        except Exception as e:
            print(f"\n✗ Failed to download {filename}: {e}")
            return False

    def get_filename_from_url(self, url, file_ext, suggested_filename=None, model_name="model", index=1):
        """Extract or generate filename from URL"""
        try:
            # Use suggested filename if provided
            if suggested_filename:
                filename = suggested_filename
                # If we have multiple files, add index to avoid conflicts
                if index > 1:
                    name, ext = os.path.splitext(filename)
                    filename = f"{name}_{index}{ext}"
            else:
                # Try to extract from URL
                parsed = urlparse(url)
                filename = os.path.basename(parsed.path)

                if not filename or '.' not in filename:
                    # Generate filename if not available
                    if index > 1:
                        filename = f"{model_name}_{index}.{file_ext}"
                    else:
                        filename = f"{model_name}.{file_ext}"
                else:
                    # If we have multiple files, add index to avoid conflicts
                    if index > 1:
                        name, ext = os.path.splitext(filename)
                        filename = f"{name}_{index}{ext}"

            # Clean filename
            filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
            return filename
        except Exception as e:
            print(f"Error generating filename: {e}")
            suffix = f"_{index}" if index > 1 else ""
            return f"{model_name}{suffix}.{file_ext}"

    def run(self):
        """Main execution function"""
        print("Starting NASA 3D Models Download URL Scanner")
        print("Looking for ANY URL containing 'download' (e.g., /download/528/859)")
        print(f"Target URL: {self.search_url}")
        print(f"Download directory: {self.download_dir}")
        print("-" * 50)

        # Get search results page
        print("Fetching search results...")
        search_content = self.get_page_content(self.search_url)
        if not search_content:
            print("Failed to fetch search results page")
            return

        # Extract model links
        model_links = self.extract_model_links(search_content)
        print(f"Found {len(model_links)} model pages to check")

        if not model_links:
            print("No model links found. The website structure might have changed.")
            print("Manual inspection of the website may be required.")
            return

        downloaded_count = 0
        failed_count = 0

        # Process each model
        for i, model_url in enumerate(model_links, 1):
            print(f"\n[{i}/{len(model_links)}] Processing model...")

            try:
                # Find all download links for this model
                downloads = self.find_all_download_links(model_url)

                if downloads:
                    print(f"Found {len(downloads)} download URL(s)")

                    model_name = f"nasa_model_{i:03d}"
                    model_downloaded = 0

                    # Check and download each URL found
                    for j, (download_url, file_type, source) in enumerate(downloads, 1):
                        print(f"  Download {j}: from {source}")

                        # Check what this download URL actually serves
                        actual_url, file_ext, suggested_filename = self.check_download_url(download_url)

                        if actual_url and file_ext:
                            # Generate filename
                            filename = self.get_filename_from_url(
                                actual_url, file_ext, suggested_filename, model_name, j
                            )

                            # Skip if already exists
                            file_path = os.path.join(self.download_dir, filename)
                            if os.path.exists(file_path):
                                print(f"    File already exists: {filename}")
                                continue

                            print(f"    Downloading: {filename} ({file_ext.upper()})")

                            # Download file
                            if self.download_file(actual_url, filename):
                                downloaded_count += 1
                                model_downloaded += 1
                            else:
                                failed_count += 1
                        else:
                            print(f"    Could not determine file type or URL is invalid")
                            failed_count += 1

                        # Small delay between downloads from same model
                        if j < len(downloads):
                            time.sleep(0.5)

                    if model_downloaded == 0:
                        print("  No new files downloaded (all existed or failed)")
                else:
                    print("No download URLs found")
                    failed_count += 1

            except Exception as e:
                print(f"Error processing model {i}: {e}")
                failed_count += 1

            # Be respectful to the server
            time.sleep(2)

        # Summary
        print("\n" + "=" * 50)
        print("Download Summary:")
        print(f"Successfully downloaded: {downloaded_count} files")
        print(f"Failed downloads: {failed_count}")
        print(f"Files saved to: {os.path.abspath(self.download_dir)}")


def main():
    """Main function to run the downloader"""
    downloader = NASA3DDownloader()

    try:
        downloader.run()
    except KeyboardInterrupt:
        print("\n\nDownload interrupted by user")
    except Exception as e:
        print(f"\nUnexpected error: {e}")


if __name__ == "__main__":
    # Install required packages if not available
    try:
        import requests
        from bs4 import BeautifulSoup
    except ImportError:
        print("Required packages not found. Please install them using:")
        print("pip install requests beautifulsoup4")
        exit(1)

    main()