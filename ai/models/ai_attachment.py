from typing import TYPE_CHECKING
from django.conf import settings
from django.db import models


GENERATED_PREFIX = "generated-image\n"   # an image made by the generate_image tool starts its `text` with this, followed by the prompt


class AIAttachment(models.Model):
    """A file the user attached to a chat message. Text is extracted by code when it is uploaded (table, PDF, Word, text);
    pictures are kept as bytes and sent to the model as images. Per user, never shared."""

    if TYPE_CHECKING:
        # Django creates these implicitly; the stubs do not expose them to pyright.
        id: int

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ai_attachments")
    message = models.ForeignKey("AIMessage", on_delete=models.CASCADE, null=True, blank=True, related_name="attachments")
    name = models.CharField(max_length=200)
    kind = models.CharField(max_length=10)            # table | text | image
    mime = models.CharField(max_length=100, blank=True, default="")
    size = models.IntegerField(default=0)
    text = models.TextField(blank=True, default="")   # extracted text (and, for tables, the facts the app computed)
    data = models.BinaryField(null=True, blank=True)  # pictures only
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "core_aiattachment"
        ordering = ["id"]

    def to_dict(self):
        return {"id": self.id, "name": self.name, "kind": self.kind, "size": self.size, "generated": (self.text or "").startswith(GENERATED_PREFIX)}
