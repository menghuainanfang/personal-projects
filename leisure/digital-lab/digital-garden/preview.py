from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
import webbrowser


class QuartzPreviewHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        target = Path(super().translate_path(path))
        html = target.with_suffix('.html')
        if not target.exists() and not target.suffix and html.is_file():
            return str(html)
        return str(target)


if __name__ == '__main__':
    site = Path(__file__).resolve().parent / 'site'
    if not (site / 'index.html').is_file():
        sys.exit('Run build.cmd before opening a preview.')
    address = ('127.0.0.1', 8795)
    handler = partial(QuartzPreviewHandler, directory=str(site))
    with ThreadingHTTPServer(address, handler) as server:
        url = f'http://{address[0]}:{address[1]}/'
        print(url, flush=True)
        if '--open' in sys.argv:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print('Preview closed.')
