"""Same number of documents and photos as the source, with generated placeholder content."""

import hashlib
from io import BytesIO

from django.contrib.contenttypes.models import ContentType
from PIL import Image, ImageDraw
from reportlab.pdfgen import canvas

from core.models import AssetPhoto, Bank, BankCertificate, FixedAsset
from core.models.documents import Document

PARENTS = (FixedAsset, BankCertificate, Bank)


def _pdf(title: str) -> bytes:
    buffer = BytesIO()
    page = canvas.Canvas(buffer, invariant=1)
    page.drawString(72, 770, title)
    page.drawString(72, 745, "SAMPLE - demonstration data only, not a real document.")
    page.save()
    return buffer.getvalue()


def _photo(number: int) -> bytes:
    image = Image.new("RGB", (960, 640), (40 + number * 23 % 120, 90, 140))
    draw = ImageDraw.Draw(image)
    draw.rectangle((40, 40, 920, 600), outline="white", width=4)
    draw.text((300, 300), f"DEMO PHOTO {number}", fill="white", font_size=40)
    buffer = BytesIO()
    image.save(buffer, "PNG")
    return buffer.getvalue()


def copy_files(cloner) -> None:
    for model in PARENTS:
        kind = ContentType.objects.get_for_model(model)
        rows = Document.objects.filter(content_type=kind, object_id__in=list(cloner.ids.get(model, {})))

        def document(old, values, model=model):
            content = _pdf(f"{old.document_category} sample {old.pk}")
            values.update(object_id=cloner.ids[model][old.object_id], file_content=content,
                          file_size=len(content), file_hash=hashlib.sha256(content).hexdigest(),
                          mime_type="application/pdf", original_file_name=f"sample {old.pk}.pdf",
                          notes="Demo sample", uploaded_by_id=cloner.target.pk)

        cloner.copy(Document, rows, "Documents", document)

    def photo(old, values):
        number = cloner.counts["Asset photos"] = cloner.counts["Asset photos"] + 1
        values.update(image_data=_photo(number), mime_type="image/png",
                      filename=f"demo {number}.png", title=f"Demo photo {number}")

    before = cloner.counts["Asset photos"]
    created = cloner.copy(AssetPhoto, AssetPhoto.objects.filter(asset__owner=cloner.source), "Asset photos", photo)
    cloner.counts["Asset photos"] = before + len(created)
