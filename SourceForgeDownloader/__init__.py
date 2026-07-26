# vim: foldmethod=marker foldmarker={{{,}}}

from urllib.parse import unquote, urljoin

import requests
from bs4 import BeautifulSoup
from pathlib import Path
from urllib.parse import unquote, urlparse

def tree(project, path='/', session=None): # {{{
    created_session = False

    if session is None:
       session = requests.Session()
       session.headers.update({'User-Agent': 'Mozilla/5.0 (compatible; SourceForgeDownloader/1.0)'})
       created_session = True

    try:
       tree_ = _tree(project, path, session)
    finally:
       if created_session:
          session.close()

    return tree_
# }}}

def _tree(project, path, session): # {{{
    url = f'https://sourceforge.net/projects/{project}/files{path}'

    response = session.get(url, timeout=30)
    response.raise_for_status()

    if path == '/':
       folderName = project
    else:
       folderName = path.strip('/').split('/')[-1]

    tree = {
       'name'   : folderName,
       'path'   : path,
       'folders': [],
       'files'  : []
    }

    soup = BeautifulSoup(response.text, 'html.parser')
    rows = soup.find_all('th', headers='files_name_h')
    for row in rows:
        anchor = row.find('a')

        href = anchor['href']
        name = unquote(anchor.get_text(strip=True))

        if href.endswith('/'):
           child_path = href.removeprefix(f'/projects/{project}/files')
           child_tree = _tree(project, child_path, session)
           tree['folders'].append(child_tree)
           continue

        tree['files'].append({
            'name': name,
            'url': urljoin('https://sourceforge.net/', href)
        })

    return tree
# }}}

def iter_downloadable_files(tree): # {{{
    for file_entry in tree['files']:
        yield file_entry

    for child_tree in tree['folders']:
        yield from iter_downloadable_files(child_tree)
# }}}

def get_download_urls(project, path, session): # {{{
    tree_ = tree(project, path, session)
    return [file_entry['url'] for file_entry in iter_downloadable_files(tree_)]
# }}}

def download(project, repo_path, local_root = Path('.').resolve()): # {{{

    with requests.Session() as session:
         urls = get_download_urls(project, repo_path, session) 
         for url in urls:

             parsed = urlparse(url)
             path   = unquote(parsed.path)

             relative_path = path.removeprefix(f'/projects/{project}/files/').removesuffix('/download')
             local_path = Path(local_root) / relative_path
             download_file(session, url, local_path)

             yield local_path

# }}}

def download_file(session, url, target_path): # {{{
    target_path.parent.mkdir(parents=True, exist_ok=True)

    response = session.get(url, timeout=120)
    response.raise_for_status()

    with target_path.open('wb') as file_obj:
         file_obj.write(response.content)

# }}}
