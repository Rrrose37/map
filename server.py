import http.server
import socketserver
import urllib.parse
import urllib.request
import urllib.error
import json

class ProxyHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == '/api/geocode':
            query_params = urllib.parse.parse_qs(parsed.query)
            query = query_params.get('q', [''])[0]
            if not query:
                self.send_json(400, {'error': 'q 파라미터가 필요합니다.'})
                return

            try:
                body = self.fetch_nominatim(query)
            except Exception as primary_exc:
                try:
                    body = self.fetch_photon(query)
                except Exception as fallback_exc:
                    self.send_json(502, {
                        'error': '지오코딩 요청에 실패했습니다.',
                        'details': f'Nominatim: {primary_exc}; Photon: {fallback_exc}'
                    })
                    return

            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(body)
            return

        super().do_GET()

    def fetch_nominatim(self, query):
        params = {
            'q': query,
            'format': 'json',
            'addressdetails': '1',
            'limit': '1',
            'email': 'local@example.com'
        }
        url = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode(params)
        headers = {
            'User-Agent': 'DistanceApp/1.0 (local test)',
            'Accept': 'application/json'
        }
        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                return response.read()
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f'Nominatim HTTP {exc.code}: {exc.reason}')
        except Exception as exc:
            raise RuntimeError(f'Nominatim 요청 실패: {exc}')

    def fetch_photon(self, query):
        params = {
            'q': query,
            'limit': 1
        }
        url = 'https://photon.komoot.io/api/?' + urllib.parse.urlencode(params)
        headers = {
            'User-Agent': 'DistanceApp/1.0 (local test)',
            'Accept': 'application/json'
        }
        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                feature_collection = json.loads(response.read().decode('utf-8'))
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f'Photon HTTP {exc.code}: {exc.reason}')
        except Exception as exc:
            raise RuntimeError(f'Photon 요청 실패: {exc}')

        features = feature_collection.get('features')
        if not features:
            raise RuntimeError('Photon에서 결과를 찾지 못했습니다.')

        feature = features[0]
        geometry = feature.get('geometry', {})
        props = feature.get('properties', {})
        coordinates = geometry.get('coordinates', [])
        if len(coordinates) < 2:
            raise RuntimeError('Photon 응답에 좌표 정보가 없습니다.')

        lat, lon = coordinates[1], coordinates[0]
        name = props.get('name') or props.get('street') or query
        display_name = props.get('osm_key') and props.get('osm_value')
        if props.get('name'):
            display_name = props.get('name')
        elif props.get('osm_key') and props.get('osm_value'):
            display_name = f"{props.get('osm_key')}={props.get('osm_value')}"
        else:
            display_name = query

        return json.dumps([{
            'lat': str(lat),
            'lon': str(lon),
            'display_name': display_name
        }]).encode('utf-8')

    def send_json(self, code, payload):
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode('utf-8'))

if __name__ == '__main__':
    port = 8000
    with socketserver.TCPServer(('', port), ProxyHandler) as httpd:
        print(f'Serving on http://127.0.0.1:{port}')
        httpd.serve_forever()
