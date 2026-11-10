from inventory.models import StoreSettings

def store_settings(request):
    settings = None
    try:
        settings = StoreSettings.objects.first()
    except:
        pass
    
    return {
        'store_settings': settings,
    }