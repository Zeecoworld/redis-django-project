from django.test import TestCase, Client
from django.urls import reverse
from django.core.cache import cache
from unittest.mock import patch, Mock
import requests


class PredictAgeViewTests(TestCase):
    
    def setUp(self):
        self.client = Client()
        self.url = reverse('predict_age')
        cache.clear()
    
    def tearDown(self):
        cache.clear()
    

    def test_get_request_returns_html(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'index.html')
    

    @patch('requests.get')
    def test_post_valid_name_returns_age_prediction(self, mock_get):
        mock_response = Mock()
        mock_response.json.return_value = {
            'name': 'Michael',
            'age': 70,
            'count': 233482
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        response = self.client.post(self.url, {'name': 'Michael'})
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['name'], 'Michael')
        self.assertEqual(data['age'], 70)
        self.assertEqual(data['count'], 233482)
        self.assertFalse(data['cached'])
        
        # Verify API was called correctly
        mock_get.assert_called_once_with(
            'https://api.agify.io',
            params={'name': 'Michael'},
            timeout=5
        )
    
    @patch('requests.get')
    def test_post_caches_result(self, mock_get):
        mock_response = Mock()
        mock_response.json.return_value = {
            'name': 'Sarah',
            'age': 65,
            'count': 180523
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        # First request
        self.client.post(self.url, {'name': 'Sarah'})
        
        # Verify data is in cache
        cache_key = 'age_sarah'
        cached_data = cache.get(cache_key)
        self.assertIsNotNone(cached_data)
        self.assertEqual(cached_data['name'], 'Sarah')
        self.assertEqual(cached_data['age'], 65)
    
    @patch('requests.get')
    def test_post_returns_cached_data_on_second_request(self, mock_get):
        mock_response = Mock()
        mock_response.json.return_value = {
            'name': 'John',
            'age': 75,
            'count': 500000
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        # First request
        response1 = self.client.post(self.url, {'name': 'John'})
        data1 = response1.json()
        self.assertFalse(data1['cached'])
        
        # Reset mock to verify it's not called again
        mock_get.reset_mock()
        
        # Second request
        response2 = self.client.post(self.url, {'name': 'John'})
        data2 = response2.json()
        
        self.assertEqual(response2.status_code, 200)
        self.assertTrue(data2['cached'])
        self.assertEqual(data2['name'], 'John')
        self.assertEqual(data2['age'], 75)
        
        mock_get.assert_not_called()
    
    @patch('requests.get')
    def test_post_case_insensitive_caching(self, mock_get):
        mock_response = Mock()
        mock_response.json.return_value = {
            'name': 'Emma',
            'age': 32,
            'count': 150000
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        # First request with lowercase
        self.client.post(self.url, {'name': 'emma'})
        
        # Reset mock
        mock_get.reset_mock()
        
        # Second request with uppercase
        response = self.client.post(self.url, {'name': 'EMMA'})
        data = response.json()
        
        # Should be cached
        self.assertTrue(data['cached'])
        mock_get.assert_not_called()
    
    @patch('requests.get')
    def test_post_strips_whitespace(self, mock_get):
        mock_response = Mock()
        mock_response.json.return_value = {
            'name': 'David',
            'age': 68,
            'count': 200000
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        response = self.client.post(self.url, {'name': '  David  '})
        
        # Verify API was called with stripped name
        mock_get.assert_called_once_with(
            'https://api.agify.io',
            params={'name': 'David'},
            timeout=5
        )
        self.assertEqual(response.status_code, 200)
    
    def test_post_empty_name_returns_400(self):
        response = self.client.post(self.url, {'name': ''})
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertIn('error', data)
        self.assertEqual(data['error'], 'Name is required')
    
    def test_post_missing_name_returns_400(self):
        response = self.client.post(self.url, {})
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertIn('error', data)
    
    def test_post_whitespace_only_name_returns_400(self):
        response = self.client.post(self.url, {'name': '   '})
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertIn('error', data)
    
    @patch('requests.get')
    def test_post_no_age_available_returns_404(self, mock_get):
        mock_response = Mock()
        mock_response.json.return_value = {
            'name': 'Zzxxyy',
            'age': None,
            'count': 0
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        response = self.client.post(self.url, {'name': 'Zzxxyy'})
        
        self.assertEqual(response.status_code, 404)
        data = response.json()
        self.assertIn('error', data)
        self.assertIn('No age prediction available', data['error'])
    
    @patch('requests.get')
    def test_post_api_request_exception_returns_500(self, mock_get):
        mock_get.side_effect = requests.RequestException('Connection timeout')
        
        response = self.client.post(self.url, {'name': 'Test'})
        
        self.assertEqual(response.status_code, 500)
        data = response.json()
        self.assertIn('error', data)
        self.assertIn('Failed to fetch age prediction', data['error'])
    
    @patch('requests.get')
    def test_post_api_http_error_returns_500(self, mock_get):
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = requests.HTTPError('404 Not Found')
        mock_get.return_value = mock_response
        
        response = self.client.post(self.url, {'name': 'Test'})
        
        self.assertEqual(response.status_code, 500)
        data = response.json()
        self.assertIn('error', data)
    
  
    def test_put_request_not_allowed(self):
        response = self.client.put(self.url)
        self.assertEqual(response.status_code, 405)
    
    def test_delete_request_not_allowed(self):
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, 405)
    
    def test_patch_request_not_allowed(self):
        response = self.client.patch(self.url)
        self.assertEqual(response.status_code, 405)
    

    @patch('requests.get')
    def test_cache_timeout_configuration(self, mock_get):
        mock_response = Mock()
        mock_response.json.return_value = {
            'name': 'Test',
            'age': 50,
            'count': 1000
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        with patch('django.core.cache.cache.set') as mock_cache_set:
            self.client.post(self.url, {'name': 'Test'})
            
            # Verify cache.set was called with 3600 second timeout
            mock_cache_set.assert_called_once()
            args, kwargs = mock_cache_set.call_args
            self.assertEqual(kwargs.get('timeout'), 3600)
    
    @patch('requests.get')
    def test_count_field_defaults_to_zero(self, mock_get):
        mock_response = Mock()
        mock_response.json.return_value = {
            'name': 'Test',
            'age': 45
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        response = self.client.post(self.url, {'name': 'Test'})
        data = response.json()
        
        self.assertEqual(data['count'], 0)