"""en / ar / fr / de wording for the short messages the AI services show to people (errors, validation).

The ai package never imports core: this table lives here, with the same four languages the rest of the AI uses.
Prompts written for the model are not user-facing and stay out of this catalog.
"""

from __future__ import annotations

_MESSAGES: dict[str, dict[str, str]] = {
    "prompt_name_required": {"en": "Prompt name is required.", "ar": "اسم القالب مطلوب.", "fr": "Le nom du prompt est obligatoire.", "de": "Der Prompt-Name ist erforderlich."},
    "prompt_name_too_long": {"en": "Prompt name must not exceed {max} characters.", "ar": "يجب ألا يتجاوز اسم القالب {max} حرفًا.", "fr": "Le nom du prompt ne doit pas dépasser {max} caractères.", "de": "Der Prompt-Name darf {max} Zeichen nicht überschreiten."},
    "prompt_name_duplicate": {"en": "An active prompt with the name '{name}' already exists.", "ar": "يوجد قالب نشط بالاسم '{name}' بالفعل.", "fr": "Un prompt actif nommé '{name}' existe déjà.", "de": "Ein aktiver Prompt mit dem Namen '{name}' existiert bereits."},
    "prompt_content_required": {"en": "Prompt content is required.", "ar": "محتوى القالب مطلوب.", "fr": "Le contenu du prompt est obligatoire.", "de": "Der Prompt-Inhalt ist erforderlich."},
    "prompt_content_too_long": {"en": "Prompt content must not exceed {max} characters.", "ar": "يجب ألا يتجاوز محتوى القالب {max} حرفًا.", "fr": "Le contenu du prompt ne doit pas dépasser {max} caractères.", "de": "Der Prompt-Inhalt darf {max} Zeichen nicht überschreiten."},
    "prompt_category_required": {"en": "Valid prompt category is required.", "ar": "فئة القالب الصحيحة مطلوبة.", "fr": "Une catégorie de prompt valide est obligatoire.", "de": "Eine gültige Prompt-Kategorie ist erforderlich."},
    "prompt_source_missing": {"en": "Source prompt not found.", "ar": "لم يتم العثور على القالب المصدر.", "fr": "Prompt source introuvable.", "de": "Quell-Prompt nicht gefunden."},
    "image_invalid": {"en": "The provider did not return a valid image.", "ar": "لم يُرجع المزوّد صورة صالحة.", "fr": "Le fournisseur n'a pas renvoyé d'image valide.", "de": "Der Anbieter hat kein gültiges Bild geliefert."},
    "image_unsupported": {"en": "The provider returned an unsupported or oversized image.", "ar": "أرجع المزوّد صورة غير مدعومة أو كبيرة الحجم.", "fr": "Le fournisseur a renvoyé une image non prise en charge ou trop volumineuse.", "de": "Der Anbieter hat ein nicht unterstütztes oder zu großes Bild geliefert."},
    "image_source_missing": {"en": "The image to edit was not found among your images.", "ar": "لم يتم العثور على الصورة المراد تعديلها بين صورك.", "fr": "L'image à modifier est introuvable parmi vos images.", "de": "Das zu bearbeitende Bild wurde unter Ihren Bildern nicht gefunden."},
    "image_no_previous": {"en": "There is no earlier image to edit. Ask the user to attach one.", "ar": "لا توجد صورة سابقة للتعديل. اطلب من المستخدم إرفاق صورة.", "fr": "Il n'y a aucune image précédente à modifier. Demandez à l'utilisateur d'en joindre une.", "de": "Es gibt kein früheres Bild zum Bearbeiten. Bitten Sie den Benutzer, eines anzuhängen."},
    "image_no_provider": {"en": "No image generation provider is selected.", "ar": "لم يتم اختيار مزوّد لتوليد الصور.", "fr": "Aucun fournisseur de génération d'images n'est sélectionné.", "de": "Es ist kein Anbieter für die Bilderzeugung ausgewählt."},
    "image_prompt_required": {"en": "`prompt` is required", "ar": "الحقل `prompt` مطلوب", "fr": "`prompt` est obligatoire", "de": "`prompt` ist erforderlich"},
    "image_edit_unsupported": {"en": "The configured image provider cannot edit images.", "ar": "مزوّد الصور المُعدّ لا يدعم تعديل الصور.", "fr": "Le fournisseur d'images configuré ne peut pas modifier les images.", "de": "Der konfigurierte Bildanbieter kann keine Bilder bearbeiten."},
    "image_failed": {"en": "Image generation failed: {detail}", "ar": "فشل توليد الصورة: {detail}", "fr": "La génération d'image a échoué : {detail}", "de": "Die Bilderzeugung ist fehlgeschlagen: {detail}"},
    "image_unavailable": {"en": "Image generation failed; the image provider is unavailable right now.", "ar": "فشل توليد الصورة؛ مزوّد الصور غير متاح حاليًا.", "fr": "La génération d'image a échoué ; le fournisseur d'images est indisponible pour le moment.", "de": "Die Bilderzeugung ist fehlgeschlagen; der Bildanbieter ist derzeit nicht verfügbar."},
    "speech_http": {"en": "Speech API returned HTTP {code}{suffix}", "ar": "أرجعت واجهة الكلام الرمز HTTP {code}{suffix}", "fr": "L'API vocale a renvoyé HTTP {code}{suffix}", "de": "Die Sprach-API hat HTTP {code}{suffix} geliefert"},
    "speech_connection": {"en": "Speech API connection failed or timed out", "ar": "فشل الاتصال بواجهة الكلام أو انتهت المهلة", "fr": "La connexion à l'API vocale a échoué ou a expiré", "de": "Verbindung zur Sprach-API fehlgeschlagen oder Zeitüberschreitung"},
    "speech_failed": {"en": "Speech API request failed", "ar": "فشل طلب واجهة الكلام", "fr": "La requête vers l'API vocale a échoué", "de": "Die Anfrage an die Sprach-API ist fehlgeschlagen"},
    "speech_no_text": {"en": "There is no speakable text", "ar": "لا يوجد نص قابل للنطق", "fr": "Il n'y a aucun texte à prononcer", "de": "Es gibt keinen sprechbaren Text"},
    "speech_configure_first": {"en": "Configure the endpoint and model first", "ar": "اضبط نقطة الاتصال والنموذج أولًا", "fr": "Configurez d'abord le point d'accès et le modèle", "de": "Konfigurieren Sie zuerst Endpunkt und Modell"},
    "tool_missing_param": {"en": "Missing required parameter '{field}'", "ar": "المعامل المطلوب '{field}' مفقود", "fr": "Paramètre obligatoire manquant : '{field}'", "de": "Pflichtparameter fehlt: '{field}'"},
    "tool_auth_required": {"en": "User authentication required", "ar": "تسجيل دخول المستخدم مطلوب", "fr": "Authentification de l'utilisateur requise", "de": "Benutzeranmeldung erforderlich"},
    "tool_account_inactive": {"en": "User account is inactive", "ar": "حساب المستخدم غير نشط", "fr": "Le compte utilisateur est inactif", "de": "Das Benutzerkonto ist inaktiv"},
    "action_bank_account_required": {"en": "This payment method needs a bank account.", "ar": "طريقة الدفع هذه تحتاج إلى حساب بنكي.", "fr": "Ce mode de paiement nécessite un compte bancaire.", "de": "Für diese Zahlungsart ist ein Bankkonto erforderlich."},
    "action_category_not_found": {"en": "That category does not exist.", "ar": "هذه الفئة غير موجودة.", "fr": "Cette catégorie n'existe pas.", "de": "Diese Kategorie existiert nicht."},
    "action_matching_balance_entry_not_found": {"en": "There is no balance entry to take this payment from.", "ar": "لا يوجد رصيد يمكن خصم هذه الدفعة منه.", "fr": "Il n'y a aucune entrée de solde sur laquelle prélever ce paiement.", "de": "Es gibt keinen Saldoeintrag, von dem diese Zahlung abgebucht werden kann."},
    "action_insufficient_balance": {"en": "The balance is too low for this amount.", "ar": "الرصيد غير كافٍ لهذا المبلغ.", "fr": "Le solde est insuffisant pour ce montant.", "de": "Der Saldo reicht für diesen Betrag nicht aus."},
    "action_readonly_mirrored_expense": {"en": "This expense mirrors a fixed-asset record and cannot be changed here.", "ar": "هذا المصروف يعكس سجل أصل ثابت ولا يمكن تغييره هنا.", "fr": "Cette dépense reflète un enregistrement d'actif fixe et ne peut pas être modifiée ici.", "de": "Diese Ausgabe spiegelt einen Anlagenwert-Eintrag wider und kann hier nicht geändert werden."},
    "action_exchange_rate_missing": {"en": "No exchange rate is available for this currency and date.", "ar": "لا يتوفر سعر صرف لهذه العملة وهذا التاريخ.", "fr": "Aucun taux de change n'est disponible pour cette devise et cette date.", "de": "Für diese Währung und dieses Datum ist kein Wechselkurs verfügbar."},
    "action_expense_not_saved": {"en": "The expense could not be saved.", "ar": "تعذّر حفظ المصروف.", "fr": "La dépense n'a pas pu être enregistrée.", "de": "Die Ausgabe konnte nicht gespeichert werden."},
    "action_expense_gone": {"en": "That expense no longer exists.", "ar": "هذا المصروف لم يعد موجودًا.", "fr": "Cette dépense n'existe plus.", "de": "Diese Ausgabe existiert nicht mehr."},
    "action_salary_gone": {"en": "That salary entry no longer exists.", "ar": "قيد الراتب هذا لم يعد موجودًا.", "fr": "Cette entrée de salaire n'existe plus.", "de": "Dieser Gehaltseintrag existiert nicht mehr."},
    "action_reminder_gone": {"en": "That reminder no longer exists.", "ar": "هذا التذكير لم يعد موجودًا.", "fr": "Ce rappel n'existe plus.", "de": "Diese Erinnerung existiert nicht mehr."},
    "chart_expenses_by_category": {"en": "Expenses by category {when}", "ar": "المصروفات حسب الفئة {when}", "fr": "Dépenses par catégorie {when}", "de": "Ausgaben nach Kategorie {when}"},
    "chart_expenses_by_month": {"en": "Expenses by month {year}", "ar": "المصروفات حسب الشهر {year}", "fr": "Dépenses par mois {year}", "de": "Ausgaben nach Monat {year}"},
    "chart_salary_by_month": {"en": "Salary paid by month {year}", "ar": "الراتب المدفوع حسب الشهر {year}", "fr": "Salaire versé par mois {year}", "de": "Gezahltes Gehalt nach Monat {year}"},
    "chart_series_expenses": {"en": "Expenses", "ar": "المصروفات", "fr": "Dépenses", "de": "Ausgaben"},
    "chart_series_paid": {"en": "Paid", "ar": "المدفوع", "fr": "Payé", "de": "Gezahlt"},
}


def _active_language() -> str:
    from django.utils.translation import get_language

    code = (get_language() or "en").split("-")[0].lower()
    return code if code in ("en", "ar", "fr", "de") else "en"


def message(key: str, lang: str | None = None, **fields) -> str:
    """The wording for `key` in `lang` (default: the active language, else English), with {fields} filled in."""
    table = _MESSAGES[key]
    text = table.get(lang or _active_language(), table["en"])
    return text.format(**fields) if fields else text
