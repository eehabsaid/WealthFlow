import logging

from django.http import JsonResponse
from django.views import View
from django.shortcuts import get_object_or_404
from django.db import transaction
from core.validators.json_body import parse_json_body
from core.validators.money_amounts import parse_amount
from core.models import BalanceEntry, BalanceTransfer, Bank
from core.validators import _api_auth_required, _owned_object_or_404

logger = logging.getLogger(__name__)

# i18n keys the UI already knows how to show; anything else is logged and reported generically.
TRANSFER_ERROR_KEYS = {
    "amount_must_be_positive",
    "fee_cannot_be_negative",
    "transfer_same_account",
    "insufficient_balance",
}


def _transfer_error(exc):
    key = str(exc)
    if isinstance(exc, ValueError) and key in TRANSFER_ERROR_KEYS:
        return JsonResponse({"error": key}, status=400)
    logger.exception("Balance transfer request failed")
    return JsonResponse({"error": "error_failed_to_save"}, status=400)

class BalanceTransferListView(View):
    def get(self, request):
        auth_error = _api_auth_required(request)
        if auth_error:
            return auth_error
        transfers = BalanceTransfer.objects.select_related(
            'from_bank', 'to_bank', 'currency'
        ).filter(owner=request.user)
        return JsonResponse({"transfers": [t.to_dict() for t in transfers]})

    def post(self, request):
        auth_error = _api_auth_required(request)
        if auth_error:
            return auth_error
        try:
            data = parse_json_body(request)
            transfer_date = data["transfer_date"]
            transfer_type = data["transfer_type"]
            from_bank_id = data.get("from_bank_id")
            to_bank_id = data.get("to_bank_id")
            for bid in (from_bank_id, to_bank_id):
                if bid:
                    get_object_or_404(Bank, pk=bid, owner=request.user)
            currency_id = data["currency_id"]
            amount = parse_amount(data.get("amount"))
            fee = parse_amount(data.get("fee"), positive=False, error_key="fee_cannot_be_negative")
            notes = data.get("notes", "")

            with transaction.atomic():
                transfer = BalanceTransfer.objects.create(
                    owner=request.user,
                    transfer_date=transfer_date,
                    transfer_type=transfer_type,
                    from_bank_id=from_bank_id if transfer_type in [BalanceTransfer.TransferType.BANK_TO_BANK, BalanceTransfer.TransferType.BANK_TO_CASH] else None,
                    to_bank_id=to_bank_id if transfer_type in [BalanceTransfer.TransferType.BANK_TO_BANK, BalanceTransfer.TransferType.CASH_TO_BANK] else None,
                    currency_id=currency_id,
                    amount=amount,
                    fee=fee,
                    notes=notes
                )
                transfer.apply_transfer()
                
            return JsonResponse(transfer.to_dict(), status=201)
        except Exception as e:
            return _transfer_error(e)

class BalanceTransferDetailView(View):
    def put(self, request, pk):
        auth_error = _api_auth_required(request)
        if auth_error:
            return auth_error
        try:
            transfer = _owned_object_or_404(BalanceTransfer, pk, request)
            data = parse_json_body(request)
            for key in ("from_bank_id", "to_bank_id"):
                if data.get(key):
                    get_object_or_404(Bank, pk=data[key], owner=request.user)

            with transaction.atomic():
                # Reverse the old transfer (the final state is checked below, so an edit that only changes notes
                # still works when the destination already spent the money)
                old_ids = transfer.touched_entry_ids()
                already_negative = set(
                    BalanceEntry.objects.filter(pk__in=old_ids, amount__lt=0).values_list("pk", flat=True)
                )
                transfer.reverse_transfer(check=False)

                # Update fields
                if "transfer_date" in data:
                    transfer.transfer_date = data["transfer_date"]
                if "transfer_type" in data:
                    transfer.transfer_type = data["transfer_type"]
                    # Reset irrelevant bank fields based on new type
                    if transfer.transfer_type == BalanceTransfer.TransferType.BANK_TO_CASH:
                        transfer.to_bank_id = None
                    elif transfer.transfer_type == BalanceTransfer.TransferType.CASH_TO_BANK:
                        transfer.from_bank_id = None
                        
                if "from_bank_id" in data:
                    transfer.from_bank_id = data["from_bank_id"] if data["from_bank_id"] else None
                if "to_bank_id" in data:
                    transfer.to_bank_id = data["to_bank_id"] if data["to_bank_id"] else None
                if "currency_id" in data:
                    transfer.currency_id = data["currency_id"]
                if "amount" in data:
                    transfer.amount = parse_amount(data["amount"])
                if "fee" in data:
                    transfer.fee = parse_amount(data["fee"], positive=False, error_key="fee_cannot_be_negative")
                if "notes" in data:
                    transfer.notes = data["notes"]

                transfer.save()
                
                # Apply the new transfer
                transfer.apply_transfer()
                touched = set(old_ids) | set(transfer.touched_entry_ids())
                went_negative = set(
                    BalanceEntry.objects.filter(pk__in=touched, amount__lt=0).values_list("pk", flat=True)
                ) - already_negative
                if went_negative:
                    raise ValueError("insufficient_balance")

            return JsonResponse(transfer.to_dict())
        except Exception as e:
            return _transfer_error(e)

    def delete(self, request, pk):
        auth_error = _api_auth_required(request)
        if auth_error:
            return auth_error
        try:
            transfer = _owned_object_or_404(BalanceTransfer, pk, request)
            with transaction.atomic():
                transfer.reverse_transfer()
                transfer.delete()
            return JsonResponse({"deleted": pk})
        except Exception as e:
            return _transfer_error(e)
