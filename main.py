"""
Cloud Function لخدمة API محرك التوصيات
"""

from api_server import app
import functions_framework


@functions_framework.http
def percepta_ai(request):
    """
    نقطة الدخول لـ Cloud Function
    """
    with app.request_context(request.environ):
        return app.full_dispatch_request()

