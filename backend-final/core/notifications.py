"""Automated violation-email service (Task 2).

Flow when a violation is created:
    detected plate  ->  VehicleOwner lookup  ->  registered email
                    ->  build professional HTML+text challan email
                    ->  attach evidence image
                    ->  send via SMTP with a retry/backoff loop
                    ->  log success/failure

Design notes
------------
* Provider-agnostic: all SMTP settings come from env vars (see settings.py).
* Reply-to is set to SUPPORT_REPLY_TO so users can reply for support/queries.
* fail-soft: a send failure never breaks the detection request; it is logged
  and the function returns a structured result the caller can inspect.
"""
import logging
import time
from pathlib import Path

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.utils import timezone

logger = logging.getLogger("vlpr.notifications")


def _find_owner(plate_number: str):
    """Return the VehicleOwner registered to this plate, or None."""
    # Imported lazily to avoid import cycles at app-load time.
    from .models import VehicleOwner

    if not plate_number:
        return None
    plate = plate_number.strip().upper()
    return VehicleOwner.objects.filter(plate_number=plate).first()


def _evidence_abs_path(violation) -> Path | None:
    """Resolve the first evidence image to an absolute filesystem path."""
    ev = violation.evidence.first()
    if not ev or not ev.image_path:
        return None
    rel = ev.image_path.lstrip("/")
    # image_path is stored like "/media/violations/xyz.jpg"
    if rel.startswith("media/"):
        rel = rel[len("media/"):]
    candidate = Path(settings.MEDIA_ROOT) / rel
    return candidate if candidate.exists() else None


def _render(violation, owner) -> tuple[str, str]:
    """Return (text_body, html_body) for the challan email."""
    v = violation
    created = timezone.localtime(v.created_at)
    date_str = created.strftime("%Y-%m-%d")
    time_str = created.strftime("%H:%M:%S")
    challan_no = f"VLPR-{v.id:06d}"
    support = getattr(settings, "SUPPORT_REPLY_TO", settings.DEFAULT_FROM_EMAIL)
    vtype = v.get_violation_type_display()
    owner_name = owner.user_name if owner else (v.vehicle.owner_name or "Vehicle Owner")

    text_body = (
        f"Dear {owner_name},\n\n"
        f"A traffic violation has been recorded for your vehicle.\n\n"
        f"Challan No.   : {challan_no}\n"
        f"Plate Number  : {v.vehicle.plate_number}\n"
        f"Violation     : {vtype}\n"
        f"Date          : {date_str}\n"
        f"Time          : {time_str}\n"
        f"Fine Amount   : Rs. {v.fine_amount}\n"
        f"Location      : {v.location or 'N/A'}\n"
        f"Status        : {v.get_status_display()}\n\n"
        f"The evidence image is attached to this email.\n"
        f"For any queries, simply reply to this email ({support}).\n\n"
        f"Regards,\nVLPR-TVD Traffic Intelligence"
    )

    html_body = f"""\
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0"></head>
<body style="margin:0;padding:0;background:#f3f4f6;font-family:Segoe UI,Arial,sans-serif;color:#111827;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f3f4f6;padding:24px 0;">
    <tr><td align="center">
      <table role="presentation" width="100%" cellpadding="0" cellspacing="0"
             style="max-width:560px;background:#ffffff;border-radius:12px;overflow:hidden;
                    box-shadow:0 1px 3px rgba(0,0,0,.1);">
        <tr><td style="background:#1d4ed8;padding:20px 28px;">
          <span style="color:#fff;font-size:20px;font-weight:700;">VLPR-TVD Traffic Intelligence</span><br>
          <span style="color:#bfdbfe;font-size:13px;">Automated Traffic Violation Notice</span>
        </td></tr>
        <tr><td style="padding:28px;">
          <p style="margin:0 0 14px;font-size:15px;">Dear <strong>{owner_name}</strong>,</p>
          <p style="margin:0 0 18px;font-size:14px;color:#374151;">
            A traffic violation has been recorded for your registered vehicle.
            Details of the challan are below.
          </p>
          <table role="presentation" width="100%" cellpadding="0" cellspacing="0"
                 style="border:1px solid #e5e7eb;border-radius:8px;border-collapse:separate;">
            {_row("Challan No.", challan_no)}
            {_row("Plate Number", v.vehicle.plate_number)}
            {_row("Violation Type", vtype)}
            {_row("Date", date_str)}
            {_row("Time", time_str)}
            {_row("Fine Amount", f"Rs. {v.fine_amount}")}
            {_row("Location", v.location or "N/A")}
            {_row("Status", v.get_status_display(), last=True)}
          </table>
          <p style="margin:18px 0 0;font-size:13px;color:#6b7280;">
            The evidence image is attached to this email. Please pay any pending
            fine before the due date.
          </p>
        </td></tr>
        <tr><td style="padding:16px 28px;background:#f9fafb;border-top:1px solid #e5e7eb;">
          <p style="margin:0;font-size:12px;color:#6b7280;">
            For support or queries, simply reply to this email
            (<a href="mailto:{support}" style="color:#1d4ed8;">{support}</a>).
          </p>
        </td></tr>
      </table>
      <p style="margin:14px 0 0;font-size:11px;color:#9ca3af;">
        &copy; VLPR-TVD Traffic Intelligence
      </p>
    </td></tr>
  </table>
</body></html>"""
    return text_body, html_body


def _row(label: str, value: str, last: bool = False) -> str:
    border = "" if last else "border-bottom:1px solid #e5e7eb;"
    return (
        f'<tr><td style="padding:10px 14px;font-size:13px;color:#6b7280;{border}width:40%;">{label}</td>'
        f'<td style="padding:10px 14px;font-size:13px;font-weight:600;color:#111827;{border}">{value}</td></tr>'
    )


def send_violation_email(violation) -> dict:
    """Send the violation email to the plate's registered owner.

    Returns a dict: {"sent": bool, "reason": str, "to": str, "attempts": int}
    Never raises - failures are logged and reported in the result.
    """
    plate = violation.vehicle.plate_number
    owner = _find_owner(plate)

    if owner is None:
        logger.info("No registered owner for plate %s; skipping email.", plate)
        return {"sent": False, "reason": "no_registered_owner", "to": "", "attempts": 0}

    if owner.status != "active":
        logger.info("Owner %s is %s; skipping email.", owner.email, owner.status)
        return {"sent": False, "reason": f"owner_{owner.status}", "to": owner.email, "attempts": 0}

    to_email = owner.email
    text_body, html_body = _render(violation, owner)
    support = getattr(settings, "SUPPORT_REPLY_TO", settings.DEFAULT_FROM_EMAIL)
    subject = f"Traffic Challan VLPR-{violation.id:06d} - {violation.vehicle.plate_number}"

    max_retries = int(getattr(settings, "EMAIL_MAX_RETRIES", 3))
    retry_delay = float(getattr(settings, "EMAIL_RETRY_DELAY", 2))

    last_error = ""
    for attempt in range(1, max_retries + 1):
        try:
            msg = EmailMultiAlternatives(
                subject=subject,
                body=text_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[to_email],
                reply_to=[support],
            )
            msg.attach_alternative(html_body, "text/html")

            ev_path = _evidence_abs_path(violation)
            if ev_path:
                msg.attach_file(str(ev_path))

            msg.send(fail_silently=False)
            logger.info("Violation email sent to %s (challan VLPR-%06d, attempt %d)",
                        to_email, violation.id, attempt)
            return {"sent": True, "reason": "ok", "to": to_email, "attempts": attempt}
        except Exception as exc:  # noqa: BLE001 - we log and retry on any SMTP error
            last_error = str(exc)
            logger.warning("Email attempt %d/%d to %s failed: %s",
                           attempt, max_retries, to_email, last_error)
            if attempt < max_retries:
                time.sleep(retry_delay * attempt)  # linear backoff

    logger.error("Giving up emailing %s after %d attempts: %s",
                 to_email, max_retries, last_error)
    return {"sent": False, "reason": f"smtp_error: {last_error}",
            "to": to_email, "attempts": max_retries}
