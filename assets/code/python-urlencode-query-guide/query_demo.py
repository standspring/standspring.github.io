"""Build and parse URL query strings locally; no requests are sent."""
from urllib.parse import parse_qs, urlencode, urlsplit

BASE_URL = 'https://example.com/search'
SEARCH_TEXT = 'C++ & Python'


def build_url(search_text):
    return BASE_URL + '?' + urlencode({'q': search_text})


def main():
    raw_url = BASE_URL + '?q=' + SEARCH_TEXT
    raw_values = parse_qs(urlsplit(raw_url).query)
    good_url = build_url(SEARCH_TEXT)
    good_values = parse_qs(urlsplit(good_url).query)
    print('raw q', repr(raw_values['q'][0]))
    print('url', good_url)
    print('decoded q', repr(good_values['q'][0]))
    print('round_trip', good_values['q'][0] == SEARCH_TEXT)
    params = [('q', SEARCH_TEXT), ('tag', 'python'), ('tag', 'web'), ('note', '')]
    query = urlencode(params)
    print('multi query', query)
    print('default parse', parse_qs(query))
    print('keep blanks', parse_qs(query, keep_blank_values=True))
    print('doseq', urlencode({'tag': ['python', 'web']}, doseq=True))


if __name__ == '__main__':
    main()
