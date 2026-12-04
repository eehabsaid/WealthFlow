from django.http import JsonResponse
from django.views import View
from django.shortcuts import get_object_or_404
from django.db import transaction
from core.validators.json_body import parse_json_body
from core.validators.money_amounts import parse_amount
from core.models import BalanceEntry, BankInterest, Bank
from core.validators import _api_auth_required, _owned_object_or_404


class BankInterestListView(View):
    def get(self, request):
        auth_error = _api_auth_required(request)
        if auth_error:
            return auth_error
        entries = BankInterest.objects.select_related("bank", "currency").filter(owner=request.user)
        return JsonResponse({"bank_interests": [e.to_dict() for e in entries]})

    def post(self, request):
        auth_error = _api_auth_required(request)
        if auth_error:
            return auth_error
        try:
            data = parse_json_body(request)
            interest_date = data["interest_date"]
            bank_id = data.get("bank_id")
            if bank_id:
                get_object_or_404(Bank, pk=bank_id, owner=request.user)
            currency_id = data["currency_id"]
            amount = parse_amount(data.get("amount"))
            notes = data.get("notes", "")

            with transaction.atomic():
                entry = BankInterest.objects.create(
                    owner=request.user,
                    interest_date=interest_date,
                    bank_id=bank_id,
                    currency_id=currency_id,
                    amount=amount,
                    notes=notes,
                )
                entry.apply_interest()

            return JsonResponse(entry.to_dict(), status=201)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)


class BankInterestDetailView(View):
    def put(self, request, pk):
        auth_error = _api_auth_required(request)
        if auth_error:
            return auth_error
        try:
            entry = _owned_object_or_404(BankInterest, pk, request)
            data = parse_json_body(request)
            if data.get("bank_id"):
                get_object_or_404(Bank, pk=data["bank_id"], owner=request.user)

            with transaction.atomic():
                # Reverse the old interest credit; the final state is checked below
                old_id = entry.touched_entry_id()
                was_negative = BalanceEntry.objects.filter(pk=old_id, amount__lt=0).exists()
                entry.reverse_interest(check=False)

                if "interest_date" in data:
                    entry.interest_date = data["interest_date"]
                if "bank_id" in data:
                    entry.bank_id = data["bank_id"] if data["bank_id"] else None
                if "currency_id" in data:
                    entry.currency_id = data["currency_id"]
                if "amount" in data:
                    entry.amount = parse_amount(data["amount"])
                if "notes" in data:
                    entry.notes = data["notes"]

                entry.save()

                # Re-apply with the updated values
                entry.apply_interest()
                now_negative = set(
                    BalanceEntry.objects.filter(pk__in={old_id, entry.touched_entry_id()}, amount__lt=0)
                    .values_list("pk", flat=True)
                )
                if now_negative - ({old_id} if was_negative else set()):
                    raise ValueError("insufficient_balance")

            return JsonResponse(entry.to_dict())
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    def delete(self, request, pk):
        auth_error = _api_auth_required(request)
        if auth_error:
            return auth_error
        try:
            entry = _owned_object_or_404(BankInterest, pk, request)
            with transaction.atomic():
                entry.reverse_interest()
                entry.delete()
            return JsonResponse({"deleted": pk})
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)
