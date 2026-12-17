from django.apps import AppConfig


class AssignmentConfig(AppConfig):
    name = "assignment"

    def ready(self):
        from . import receivers  # noqa: F401  (register signal receivers)
