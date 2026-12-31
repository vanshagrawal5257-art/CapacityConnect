from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.contrib import messages
from django.contrib.auth.decorators import login_required

from django.views.decorators.http import require_POST

from django.utils.http import url_has_allowed_host_and_scheme

from .models import Notification


@login_required(login_url="login")
def notification_list(request):

    notifications = Notification.objects.filter(
        recipient=request.user
    )

    unread_count = notifications.filter(
        is_read=False
    ).count()

    return render(
        request,
        "notifications/notification_list.html",
        {
            "notifications": notifications,
            "unread_count": unread_count
        }
    )


@login_required(login_url="login")
def open_notification(request, notification_id):

    notification = get_object_or_404(
        Notification,
        id=notification_id,
        recipient=request.user
    )

    if not notification.is_read:

        notification.is_read = True

        notification.save(update_fields=["is_read"])

    target = notification.target_url

    if target and url_has_allowed_host_and_scheme(
        target,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure()
    ):

        return redirect(target)

    return redirect("notification_list")


@login_required(login_url="login")
@require_POST
def mark_all_read(request):

    Notification.objects.filter(
        recipient=request.user,
        is_read=False
    ).update(is_read=True)

    messages.success(
        request,
        "All notifications marked as read."
    )

    return redirect("notification_list")