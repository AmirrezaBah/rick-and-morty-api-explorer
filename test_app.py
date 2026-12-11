import unittest
from unittest.mock import Mock, patch

import requests
from main import app


class ApiExplorerTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        self.client = app.test_client()
        self.patcher = patch('main.requests.get')
        self.http = self.patcher.start()
        self.addCleanup(self.patcher.stop)
        self.addCleanup(app.config.update, WTF_CSRF_ENABLED=True, TESTING=False)

    def upstream(self, payload, status=200):
        response = Mock(status_code=status)
        response.json.return_value = payload
        self.http.return_value = response
        return response

    def test_html_pages(self):
        for path in ('/', '/characters', '/episodes', '/locations',
                     '/find-characters', '/find-episode', '/find-locations',
                     '/filter-search/char', '/filter-search/episode', '/filter-search/loc'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)
        self.http.assert_not_called()

    def test_pagination(self):
        self.upstream({'info': {'pages': 3}, 'results': []})
        for path, resource in (('characters', 'character'), ('episodes', 'episode'), ('locations', 'location')):
            with self.subTest(path=path):
                response = self.client.get(f'/get-all-{path}?page=2')
                self.assertEqual(response.status_code, 200)
                self.http.assert_called_with(
                    f'https://rickandmortyapi.com/api/{resource}', params={'page': 2}, timeout=10)

    def test_invalid_page(self):
        for page in ('0', '-1', 'abc'):
            self.assertEqual(self.client.get(f'/get-all-characters?page={page}').status_code, 400)
        self.http.assert_not_called()

    def test_id_lookup(self):
        self.upstream({'id': 42})
        for path, field, resource in (('/find-characters', 'character_id', 'character'),
                                       ('/find-episode', 'episode_num', 'episode'),
                                       ('/find-locations', 'location_id', 'location')):
            with self.subTest(path=path):
                response = self.client.post(path, data={field: '42'})
                self.assertEqual(response.get_json(), {'id': 42})
                self.http.assert_called_with(
                    f'https://rickandmortyapi.com/api/{resource}/42', params=None, timeout=10)

    def test_invalid_id(self):
        for value in ('0', '-1', 'abc', ''):
            response = self.client.post('/find-characters', data={'character_id': value})
            self.assertEqual(response.status_code, 200)
        self.http.assert_not_called()

    def test_optional_character_filters(self):
        self.upstream({'results': []})
        response = self.client.post('/filter-search/char', data={
            'name': '  Rick  ', 'species': '', 'gender': '', 'status': ''})
        self.assertEqual(response.status_code, 200)
        self.http.assert_called_once_with(
            'https://rickandmortyapi.com/api/character', params={'name': 'Rick'}, timeout=10)

    def test_location_and_episode_filters(self):
        self.upstream({'results': []})
        self.client.post('/filter-search/loc', data={'name': '', 'dimension': '  C-137 '})
        self.http.assert_called_with(
            'https://rickandmortyapi.com/api/location', params={'dimension': 'C-137'}, timeout=10)
        self.client.post('/filter-search/episode', data={'name': ' Pilot '})
        self.http.assert_called_with(
            'https://rickandmortyapi.com/api/episode', params={'name': 'Pilot'}, timeout=10)

    def test_empty_location_filter_and_unknown_route(self):
        self.assertEqual(self.client.post('/filter-search/loc', data={'name': ' ', 'dimension': ''}).status_code, 302)
        self.assertEqual(self.client.get('/filter-search/invalid').status_code, 404)
        self.http.assert_not_called()

    def test_upstream_http_errors(self):
        for upstream, expected in ((404, 404), (429, 503), (500, 502)):
            self.upstream({'error': 'Not available'}, upstream)
            self.assertEqual(self.client.get('/get-all-characters').status_code, expected)

    def test_network_failures(self):
        for error, expected in ((requests.Timeout(), 504), (requests.ConnectionError(), 502)):
            self.http.side_effect = error
            self.assertEqual(self.client.get('/get-all-characters').status_code, expected)

    def test_invalid_json_and_unexpected_shape(self):
        response = self.upstream({})
        response.json.side_effect = ValueError('invalid JSON')
        self.assertEqual(self.client.get('/get-all-characters').status_code, 502)
        self.upstream([])
        self.assertEqual(self.client.get('/get-all-characters').status_code, 502)

    def test_csrf_required_for_post(self):
        app.config['WTF_CSRF_ENABLED'] = True
        self.upstream({'id': 1})
        response = self.client.post('/find-characters', data={'character_id': '1'})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'CSRF', response.data)
        self.http.assert_not_called()


if __name__ == '__main__':
    unittest.main()
