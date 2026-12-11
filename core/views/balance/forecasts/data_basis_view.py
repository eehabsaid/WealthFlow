import datetime

from django.http import JsonResponse
from django.views import View

from core.services.financial_advisor.shared import build_data_basis
from core.views.balance.forecasts.shared import _api_auth_required


class DataBasisView(View):
    """Expense baseline and liquid assets that every Financial Advisor tab reads."""

    def get(self, request):
        auth_error = _api_auth_required(request)
        if auth_error:
            return auth_error
        return JsonResponse(build_data_basis(request.user, datetime.date.today()))
