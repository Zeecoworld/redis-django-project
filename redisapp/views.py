import requests
from django.shortcuts import render
from django.http import JsonResponse
from django.core.cache import cache
from django.views.decorators.http import require_http_methods

@require_http_methods(["GET", "POST"])
def predict_age(request):
    if request.method == 'GET':
        return render(request, 'index.html')
    
    name = request.POST.get('name', '').strip()
    
    if not name:
        return JsonResponse({'error': 'Name is required'}, status=400)
    
    # Create cache key
    cache_key = f'age_{name.lower()}'
    
    # Try to get from cache
    cached_data = cache.get(cache_key)
    
    if cached_data:
        return JsonResponse({
            'name': cached_data['name'],
            'age': cached_data['age'],
            'count': cached_data['count'],
            'cached': True
        })
    
    try:
        response = requests.get(
            f'https://api.agify.io',
            params={'name': name},
            timeout=5
        )
        response.raise_for_status()
        data = response.json()
        
        if data.get('age') is None:
            return JsonResponse({
                'error': f'No age prediction available for name: {name}'
            }, status=404)
        
        # Cache the result
        cache_data = {
            'name': data['name'],
            'age': data['age'],
            'count': data.get('count', 0)
        }
        cache.set(cache_key, cache_data, timeout=3600)  
        
        return JsonResponse({
            'name': cache_data['name'],
            'age': cache_data['age'],
            'count': cache_data['count'],
            'cached': False
        })
        
    except requests.RequestException as e:
        return JsonResponse({
            'error': f'Failed to fetch age prediction: {str(e)}'
        }, status=500)