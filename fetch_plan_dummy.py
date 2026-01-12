import re
import os
import requests
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

base_dir = "wstg-tests"
base_url = "https://owasp.org/www-project-web-security-testing-guide/v42"
toc_url = "https://owasp.org/www-project-web-security-testing-guide/v42/"

category_map = {
    "1": "INFO",
    "2": "CONF",
    "3": "IDNT",
    "4": "ATHN",
    "5": "ATHZ",
    "6": "SESS",
    "7": "INPV",
    "8": "ERRH",
    "9": "CRYP",
    "10": "BUSL",
    "11": "CLNT",
    "12": "API",
}


def get_toc():
    print(f"Fetching TOC from {toc_url}...")
    try:
        response = requests.get(toc_url)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"Error fetching TOC: {e}")
        return None


def fetch_and_save_test(url, filepath, wstg_id, title):
    if os.path.exists(filepath):
        # Optional: check if file is just a skeleton and needs update
        # For now, we skip if it exists to avoid overwriting CONF-01 or others we might have manually edited
        # But user asked for "everything with full content", so maybe we should check size?
        # Let's overwrite to ensure full content as requested.
        pass

    print(f"Fetching {wstg_id}...")
    try:
        response = requests.get(url)
        response.raise_for_status()
        content = response.text

        # Simple parsing to extract main content
        # We look for the start of the content, usually after the front matter or header
        # This is a bit rough, but standard markdown structure helps.

        # We want to keep the content but strip the Jekyll frontmatter if present
        # and maybe adjust headers.

        # Since we are fetching the rendered HTML or raw markdown?
        # The URL provided is the web page (HTML). We need to parse the HTML to get the main content text
        # OR better, try to fetch the raw markdown from GitHub if we can map it, but parsing HTML is safer for the website URL.
        # Wait, the user wants "full content".

        # Let's try to extract the main article content from the HTML.
        # OWASP site structure: <section id="main-content" ...> or <article ...>
        # We don't have bs4 installed by default in this environment usually?
        # I should check. If not, I'll use simple regex or string finding.

        # Actually, simpler approach: The bash tool allows running python.
        # I will assume standard library. I will use regex to find the article body.

        body_start = content.find('<article class="post-content">')
        if body_start == -1:
            body_start = content.find('<div class="container" role="main">')  # Fallback

        if body_start != -1:
            # simple cleanup of HTML to Markdown is hard without libs.
            # Maybe just saving the formatted text or key sections?
            # The previous tool used `webfetch` which returns Markdown.
            # I should probably use `webfetch` for all of them?
            # But I cannot call `webfetch` from inside a python script easily unless I wrap it.
            # I am writing a python script to run LOCALLY.

            # Re-evaluating plan:
            # 1. Parse TOC to get list of URLs.
            # 2. For each URL, I need the content.
            #    I can't use `requests` to get markdown from the HTML page easily without conversion libraries (html2text).
            #    The `webfetch` tool does this automatically.

            # Alternative: Construct the GitHub Raw URLs?
            # Web URL: https://owasp.org/www-project-web-security-testing-guide/v42/4-Web_Application_Security_Testing/01-Information_Gathering/02-Fingerprint_Web_Server
            # GitHub: https://raw.githubusercontent.com/OWASP/wstg/master/document/4-Web_Application_Security_Testing/01-Information_Gathering/02-Fingerprint_Web_Server.md
            # The v4.2 tag might be needed.

            # Let's try to fetch the Raw Markdown from GitHub. It's much cleaner.
            # URL Pattern: https://raw.githubusercontent.com/OWASP/wstg/v4.2/document/4-Web_Application_Security_Testing/{category_dir}/{test_file}.md

            # I need to extract the path from the TOC link.
            pass
        else:
            print(f"Could not find content for {wstg_id}")
            return

    except Exception as e:
        print(f"Failed to fetch {wstg_id}: {e}")


# The user wants "everything". I should probably write a script that generates a LIST of tasks
# and then I can process them. Or a script that does it all.
# Using `webfetch` inside the python script isn't possible directly.
# But I can use `requests` to fetch the raw markdown.


def parse_and_download():
    # 1. Get TOC to map structure
    toc_content = get_toc()
    if not toc_content:
        return

    lines = toc_content.split("\n")

    tasks = []  # (url, filepath, id, title)

    # regex to find links in the TOC
    # Matches: ### 4.1 [Category]...
    #          #### 4.1.1 [Test]...

    # Actually, the TOC on the webpage might be different than the raw markdown structure.
    # Let's use the regex from my previous script which worked on the TOC markdown.
    # But wait, I don't have the TOC markdown anymore (I discarded it).
    # I need to fetch it again or use the website HTML.

    # Let's fetch the README.md or Summary.md from the repo directly?
    # https://raw.githubusercontent.com/OWASP/wstg/v4.2/document/README.md usually has the TOC.
    # Or 'index.md'.

    # Better yet, I will write a script that:
    # 1. Fetches the GitHub file list or a known index file.
    # 2. Iterates and downloads the raw md files.

    pass


# Simplified plan:
# 1. Fetch the master structure/TOC from GitHub raw.
# 2. Parse it to get all test paths.
# 3. Download each raw MD file and save it to the correct local path.
