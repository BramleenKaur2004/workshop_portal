from datetime import datetime
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.urls import reverse

class Workshop(models.Model):
    """
    Core entity for Departmental Workshops, Colloquia, and Seminars.
    """
    STATUS_PROPOSED = 'proposed'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'

    STATUS_CHOICES = [
        (STATUS_PROPOSED, 'Proposed'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_REJECTED, 'Rejected'),
    ]

    title = models.CharField(
        max_length=200,
        help_text="Title of the workshop, colloquium, or seminar."
    )
    speaker_name = models.CharField(
        max_length=150,
        help_text="Full name and title of the guest speaker or scholar."
    )
    speaker_email = models.EmailField(
        help_text="Official email address of the speaker."
    )
    session_date = models.DateField(
        help_text="Date on which the session takes place."
    )
    start_time = models.TimeField(
        help_text="Starting time of the session."
    )
    end_time = models.TimeField(
        help_text="Concluding time of the session."
    )
    venue = models.CharField(
        max_length=200,
        help_text="Departmental lab, auditorium, or seminar room (e.g., Turing Hall Lab 3)."
    )
    seat_limit = models.PositiveIntegerField(
        validators=[
            MinValueValidator(1, message="Seat limit must be at least 1 seat."),
            MaxValueValidator(500, message="Seat limit cannot exceed departmental auditorium capacity (500).")
        ],
        help_text="Total seating capacity (1 - 500)."
    )
    description = models.TextField(
        help_text="Detailed abstract, prerequisites, and learning outcomes."
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='workshops',
        help_text="Department coordinator or scholar who proposed this session."
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PROPOSED,
        help_text="Review status within the department."
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['session_date', 'start_time']
        constraints = [
            models.UniqueConstraint(
                fields=['title', 'speaker_name', 'session_date'],
                name='unique_workshop_title_speaker_date'
            )
        ]

    def __str__(self):
        return f"{self.title} - {self.speaker_name} ({self.session_date})"

    def clean(self):
        super().clean()
        errors = {}

        # 1. Enforce session_date is not in the past
        if self.session_date:
            today = timezone.localdate() if timezone.is_aware(timezone.now()) else timezone.now().date()
            if self.session_date < today:
                errors['session_date'] = "Session date cannot be in the past."

        # 2. Enforce end_time is after start_time & duration between 30 mins and 8 hours
        if self.start_time and self.end_time:
            if self.end_time <= self.start_time:
                errors['end_time'] = "End time must be after start time."
            else:
                dummy_date = datetime(2000, 1, 1)
                start_dt = datetime.combine(dummy_date, self.start_time)
                end_dt = datetime.combine(dummy_date, self.end_time)
                duration_minutes = (end_dt - start_dt).total_seconds() / 60

                if duration_minutes < 30:
                    errors['end_time'] = "Workshop duration must be at least 30 minutes."
                elif duration_minutes > 480:
                    errors['end_time'] = "Workshop duration cannot exceed 8 hours."

        # 3. Enforce uniqueness: same title + speaker + date cannot be saved twice
        if self.title and self.speaker_name and self.session_date:
            dup_query = Workshop.objects.filter(
                title__iexact=self.title.strip(),
                speaker_name__iexact=self.speaker_name.strip(),
                session_date=self.session_date
            )
            if self.pk:
                dup_query = dup_query.exclude(pk=self.pk)
            if dup_query.exists():
                errors['__all__'] = "A workshop with this title, speaker, and session date already exists."

        if errors:
            raise ValidationError(errors)

    def get_absolute_url(self):
        return reverse('workshops:workshop_detail', kwargs={'pk': self.pk})

    @property
    def timing_badge(self):
        """Returns visual status badge based on date."""
        today = timezone.localdate() if timezone.is_aware(timezone.now()) else timezone.now().date()
        if self.session_date > today:
            return {'label': 'Upcoming', 'css': 'badge-upcoming'}
        elif self.session_date == today:
            return {'label': 'Today', 'css': 'badge-today'}
        else:
            return {'label': 'Completed', 'css': 'badge-completed'}

    @property
    def status_badge(self):
        """Returns review badge for proposals."""
        badges = {
            self.STATUS_PROPOSED: {'label': 'Pending Review', 'css': 'badge-proposed'},
            self.STATUS_APPROVED: {'label': 'Approved', 'css': 'badge-approved'},
            self.STATUS_REJECTED: {'label': 'Rejected', 'css': 'badge-rejected'},
        }
        return badges.get(self.status, {'label': self.get_status_display(), 'css': 'badge-secondary'})

    @property
    def seats_badge(self):
        """Returns seat availability badge."""
        if self.seat_limit <= 0:
            return {'label': 'Full', 'css': 'badge-danger'}
        return {'label': f"Seats Left: {self.seat_limit}", 'css': 'badge-info'}
