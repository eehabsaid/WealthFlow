from django.apps import AppConfig


class AiTrainingConfig(AppConfig):
    name = "ai.training"
    label = "ai_training"
    verbose_name = "AI training"

    def ready(self):
        from django.contrib.auth import get_user_model
        from django.db.models.signals import post_delete

        from ai.training.trace_store.cleanup import delete_user_traces

        post_delete.connect(delete_user_traces, sender=get_user_model(), dispatch_uid="ai_training_delete_user_traces")
