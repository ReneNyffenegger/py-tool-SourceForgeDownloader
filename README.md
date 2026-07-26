# SourceForge File Downloader

A lightweight Python module assisting in locating download URLs in a SourceForge repository and
download the files.

## Installation

```bash
pip install SourceForgeDownloader
```

## Usage

```python
import SourceForgeDownloader

for downloadedFile in SourceForgeDownloader.download(SFREPO, '/path/to/dir'):
    doSmthWith(downloadedFile)
```

## See also
- https://github.com/chkndrp/sourceforge-folder-downloader
- https://github.com/SpiritQuaddicted/sourceforge-file-download/blob/master/sourceforge-file-downloader.sh
- https://github.com/whyun-pages/sf-down
- https://github.com/milahu/sourceforge-scraper
