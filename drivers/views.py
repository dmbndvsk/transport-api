import logging
from rest_framework import viewsets
from .models import Driver
from .serializers import DriverSerializer


logger = logging.getLogger("drivers")


class DriverViewSet(viewsets.ModelViewSet):
    """
    CRUD for drivers.
    """
    queryset = Driver.objects.all().order_by("id")
    serializer_class = DriverSerializer

    # Helpers
    def _client_ip(self, request):
        xfwd = request.META.get("HTTP_X_FORWARDED_FOR")
        if xfwd:
            return xfwd.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR")

    def _log_request(self, request, level=logging.INFO, message="", **extra):
        logger.log(
            level,
            "%s %s from %s - %s | extra=%s",
            request.method,
            request.get_full_path(),
            self._client_ip(request),
            message,
            extra if extra else {},
        )

    # CRUD
    def create(self, request, *args, **kwargs):
        self._log_request(request, logging.INFO,
                          "Create driver", payload=request.data)
        return super().create(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        self._log_request(
            request, logging.INFO, f"Update driver #{kwargs.get('pk')}", payload=request.data
        )
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        self._log_request(request, logging.WARNING,
                          f"Delete driver #{kwargs.get('pk')}")
        return super().destroy(request, *args, **kwargs)
