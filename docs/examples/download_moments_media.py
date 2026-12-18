"""Download a Moments image/video using only values returned by its list API."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from urllib.parse import urlsplit
import requests


def relative_url(base_url, value):
    parsed = urlsplit(value)
    if parsed.scheme or parsed.netloc or not value.startswith('/') or value.startswith('//'):
        raise ValueError('Expected an account-local relative API path')
    return base_url.rstrip('/') + value


def download(base_url, token, username, media_type, variant, output, max_pages=5):
    headers = {'Authorization': 'Bearer ' + token}
    cursor = '0'
    seen = set()
    with requests.Session() as session:
        session.headers.update(headers)
        for _ in range(max_pages):
            response = session.post(base_url.rstrip('/') + '/moments',
                                    json={'username': username, 'max_id': cursor}, timeout=40)
            response.raise_for_status()
            page = response.json()
            rows = page['data']
            selected = next((media for row in rows for media in row['media']
                             if media['media_type'] == media_type and variant in media['variants']), None)
            if selected is not None:
                break
            if not rows or not page['pagination']['has_more']:
                raise RuntimeError('No matching visible media in the returned list')
            cursor = page['pagination']['next_max_id']
            if not isinstance(cursor, str) or cursor in seen or cursor == '0':
                raise RuntimeError('Invalid or repeated pagination cursor')
            seen.add(cursor)
        else:
            raise RuntimeError('No matching media within --max-pages; increase it if needed')

        response = session.post(relative_url(base_url, selected['download_api']),
                                json={'media_id': selected['media_id'], 'variant': variant}, timeout=150)
        response.raise_for_status()
        result = response.json()
        if result['ret'] != 0:
            raise RuntimeError('Media preparation failed: ' + json.dumps(result))
        expected_type = 'video' if media_type == 'video' and variant == 'original' else 'image'
        if result['media_type'] != expected_type:
            raise RuntimeError('Unexpected media type')
        expected_mime = result['content_type']
        if (expected_type == 'video' and expected_mime != 'video/mp4') or (
                expected_type == 'image' and not expected_mime.startswith('image/')):
            raise RuntimeError('Unexpected media content type')

        output = Path(output)
        if output.exists():
            raise FileExistsError(output)
        temporary = output.with_name(output.name + '.part')
        created = False
        digest = hashlib.sha256()
        size = 0
        try:
            with session.get(relative_url(base_url, result['download_url']),
                             stream=True, timeout=60) as response:
                response.raise_for_status()
                if response.headers.get('Content-Type', '').split(';')[0] != expected_mime:
                    raise RuntimeError('Download content type does not match the prepared file')
                with temporary.open('xb') as target:
                    created = True
                    for chunk in response.iter_content(65536):
                        if chunk:
                            target.write(chunk)
                            digest.update(chunk)
                            size += len(chunk)
            if size != result['output_bytes']:
                raise RuntimeError('Incomplete download')
            temporary.rename(output)
        except BaseException:
            if created and temporary.exists():
                temporary.unlink()
            raise
        return {'output': str(output), 'bytes': size, 'sha256': digest.hexdigest(),
                'content_type': expected_mime, 'media_type': result['media_type'],
                'variant': variant, 'list_meta': page.get('meta', {})}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', default=os.environ.get('WXBRIDGE_BASE_URL'))
    parser.add_argument('--token', default=os.environ.get('WXBRIDGE_TOKEN'),
                        help='Prefer WXBRIDGE_TOKEN to keep credentials out of process arguments')
    parser.add_argument('--username', required=True, help='Actual contact username, not nickname/alias')
    parser.add_argument('--type', choices=['image', 'video'], default='video')
    parser.add_argument('--variant', choices=['original', 'thumb'], default='original')
    parser.add_argument('--max-pages', type=int, default=5)
    parser.add_argument('--output', required=True, help='Path on the caller computer; must not already exist')
    args = parser.parse_args()
    if not args.base_url or not args.token or args.max_pages < 1:
        parser.error('Set WXBRIDGE_BASE_URL and WXBRIDGE_TOKEN (or flags); max-pages must be positive')
    print(json.dumps(download(args.base_url, args.token, args.username, args.type,
                              args.variant, args.output, args.max_pages), ensure_ascii=False))


if __name__ == '__main__':
    main()
