from django.http import JsonResponse
from django.views import View
from django.shortcuts import get_object_or_404
from django.db import transaction
from core.validators.json_body import parse_json_body
from core.validators.money_amounts import parse_amount
from core.views.balance.credit_card_payment_views import _balance_error_response
from core.models import CardRenewalFee, Bank
from core.validators import _api_auth_required, _owned_object_or_404


class CardRenewalFeeListView(View):
    def get(self, request):
        auth_error = _api_auth_required(request)
        if auth_error:
            return auth_error
        entries = CardRenewalFee.objects.select_related("bank").filter(owner=request.user)
        return JsonResponse({"card_renewal_fees": [e.to_dict() for e in entries]})

    def post(self, request):
        auth_error = _api_auth_required(request)
        if auth_error:
            return auth_error
        try:
            data = parse_json_body(request)
            fee_date = data["fee_date"]
            bank_id = data["bank_id"]
            get_object_or_404(Bank, pk=bank_id, owner=request.user)
            card_label = data.get("card_label", "")
            amount_base = parse_amount(data.get("amount_base"))
            notes = data.get("notes", "")

            with transaction.atomic():
                entry = CardRenewalFee.objects.create(
                    owner=request.user,
                    fee_date=fee_date,
                    bank_id=bank_id,
                    card_label=card_label,
                    amount_base=amount_base,
                    notes=notes,
                )
                entry.apply_and_mirror()

            return JsonResponse(entry.to_dict(), status=201)
        except ValueError as exc:
            return _balance_error_response(exc)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)


class CardRenewalFeeDetailView(View):
    def put(self, request, pk):
        auth_error = _api_auth_required(request)
        if auth_error:
            return auth_error
        entry = _owned_object_or_404(CardRenewalFee, pk, request)
        try:
            data = parse_json_body(request)
            if "bank_id" in data and data["bank_id"]:
                get_object_or_404(Bank, pk=data["bank_id"], owner=request.user)

            with transaction.atomic():
                # Reverse the old debit + mirror before applying new values,
                # same discipline as CreditCardPayment / BankInterest saves.
                entry.reverse_and_unmirror()

                if "fee_date" in data:
                    entry.fee_date = data["fee_date"]
                if "bank_id" in data:
                    entry.bank_id = data["bank_id"]
                if "card_label" in data:
                    entry.card_label = data["card_label"]
                if "amount_base" in data:
                    entry.amount_base = parse_amount(data["amount_base"])
                if "notes" in data:
                    entry.notes = data["notes"]

                entry.save()
                entry.apply_and_mirror()

            return JsonResponse(entry.to_dict())
        except ValueError as exc:
            return _balance_error_response(exc)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    def delete(self, request, pk):
        auth_error = _api_auth_required(request)
        if auth_error:
            return auth_error
        entry = _owned_object_or_404(CardRenewalFee, pk, request)
        try:
            with transaction.atomic():
                entry.reverse_and_unmirror()
                entry.delete()
            return JsonResponse({"deleted": pk})
        except ValueError as exc:
            return _balance_error_response(exc)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)
