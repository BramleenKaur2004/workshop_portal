from datetime import date, time, timedelta
from django.test import TestCase
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db.utils import IntegrityError
from django.utils import timezone
from workshops.models import Workshop

class WorkshopModelValidationTests(TestCase):
    """
    Test suite for Workshop model business logic, clean() validations, and unique constraints.
    """
    def setUp(self):
        self.user = User.objects.create_user(
            username='prof_hopper',
            email='hopper@cs.department.edu',
            password='TestPassword123!'
        )
        self.future_date = timezone.localdate() + timedelta(days=7)

    def test_valid_workshop_creation(self):
        workshop = Workshop(
            title="Advanced Graph Neural Networks",
            speaker_name="Dr. Ada Lovelace",
            speaker_email="ada@comp.ac.uk",
            session_date=self.future_date,
            start_time=time(10, 0),
            end_time=time(12, 0),
            venue="Turing Seminar Room A",
            seat_limit=45,
            description="Deep dive into GNN architectures for drug discovery.",
            created_by=self.user,
            status=Workshop.STATUS_APPROVED
        )
        workshop.full_clean()
        workshop.save()
        self.assertIsNotNone(workshop.pk)
        self.assertEqual(workshop.timing_badge['label'], 'Upcoming')

    def test_past_date_validation_error(self):
        past_date = timezone.localdate() - timedelta(days=2)
        workshop = Workshop(
            title="Past Architecture Review",
            speaker_name="Dr. John von Neumann",
            speaker_email="john@ias.edu",
            session_date=past_date,
            start_time=time(14, 0),
            end_time=time(16, 0),
            venue="Main Auditorium",
            seat_limit=100,
            description="Review of computer architecture history.",
            created_by=self.user
        )
        with self.assertRaises(ValidationError) as ctx:
            workshop.full_clean()
        self.assertIn('session_date', ctx.exception.message_dict)
        self.assertIn("Session date cannot be in the past", str(ctx.exception))

    def test_end_time_before_start_time_error(self):
        workshop = Workshop(
            title="Temporal Computing Paradigms",
            speaker_name="Dr. Grace Hopper",
            speaker_email="grace@navy.mil",
            session_date=self.future_date,
            start_time=time(14, 0),
            end_time=time(13, 0), # invalid
            venue="Lab 401",
            seat_limit=30,
            description="Nanoseconds and compiler design.",
            created_by=self.user
        )
        with self.assertRaises(ValidationError) as ctx:
            workshop.full_clean()
        self.assertIn('end_time', ctx.exception.message_dict)
        self.assertIn("End time must be after start time", str(ctx.exception))

    def test_duration_too_short_error(self):
        workshop = Workshop(
            title="Lightning Talk",
            speaker_name="Dr. Claude Shannon",
            speaker_email="shannon@mit.edu",
            session_date=self.future_date,
            start_time=time(10, 0),
            end_time=time(10, 15), # 15 mins < 30 mins
            venue="Seminar Room 2",
            seat_limit=25,
            description="A very brief primer.",
            created_by=self.user
        )
        with self.assertRaises(ValidationError) as ctx:
            workshop.full_clean()
        self.assertIn('end_time', ctx.exception.message_dict)
        self.assertIn("at least 30 minutes", str(ctx.exception))

    def test_duration_too_long_error(self):
        workshop = Workshop(
            title="Marathon Coding Colloquium",
            speaker_name="Linus Torvalds",
            speaker_email="linus@kernel.org",
            session_date=self.future_date,
            start_time=time(8, 0),
            end_time=time(18, 0), # 10 hours > 8 hours
            venue="Grand Hall",
            seat_limit=150,
            description="All-day kernel internals session.",
            created_by=self.user
        )
        with self.assertRaises(ValidationError) as ctx:
            workshop.full_clean()
        self.assertIn('end_time', ctx.exception.message_dict)
        self.assertIn("cannot exceed 8 hours", str(ctx.exception))

    def test_seat_limit_positive_and_upper_bound(self):
        # 0 seats
        w_zero = Workshop(
            title="Zero Seats Workshop",
            speaker_name="Speaker A",
            speaker_email="a@cs.edu",
            session_date=self.future_date,
            start_time=time(10, 0),
            end_time=time(12, 0),
            venue="Lab 1",
            seat_limit=0,
            description="Testing 0 seats limit.",
            created_by=self.user
        )
        with self.assertRaises(ValidationError) as ctx:
            w_zero.full_clean()
        self.assertIn('seat_limit', ctx.exception.message_dict)

        # > 500 seats
        w_huge = Workshop(
            title="Huge Auditorium Workshop",
            speaker_name="Speaker B",
            speaker_email="b@cs.edu",
            session_date=self.future_date,
            start_time=time(10, 0),
            end_time=time(12, 0),
            venue="Stadium",
            seat_limit=999,
            description="Testing upper bound limit.",
            created_by=self.user
        )
        with self.assertRaises(ValidationError) as ctx:
            w_huge.full_clean()
        self.assertIn('seat_limit', ctx.exception.message_dict)

    def test_duplicate_workshop_prevention(self):
        w1 = Workshop(
            title="Quantum Cryptography Protocols",
            speaker_name="Prof. Peter Shor",
            speaker_email="shor@mit.edu",
            session_date=self.future_date,
            start_time=time(14, 0),
            end_time=time(16, 0),
            venue="Quantum Computing Lab",
            seat_limit=50,
            description="Factoring algorithms and post-quantum defenses.",
            created_by=self.user
        )
        w1.full_clean()
        w1.save()

        # Duplicate attempt with identical title, speaker, date
        w2 = Workshop(
            title="Quantum Cryptography Protocols",
            speaker_name="Prof. Peter Shor",
            speaker_email="shor@mit.edu",
            session_date=self.future_date,
            start_time=time(15, 0),
            end_time=time(17, 0),
            venue="Different Room",
            seat_limit=60,
            description="Duplicate attempt.",
            created_by=self.user
        )
        with self.assertRaises(ValidationError) as ctx:
            w2.full_clean()
        self.assertIn("already exists", str(ctx.exception))

    def test_badges_evaluation(self):
        today = timezone.localdate()
        w_today = Workshop.objects.create(
            title="Today Workshop",
            speaker_name="Speaker T",
            speaker_email="t@cs.edu",
            session_date=today,
            start_time=time(10, 0),
            end_time=time(11, 30),
            venue="Room 101",
            seat_limit=20,
            description="Today test session.",
            created_by=self.user,
            status=Workshop.STATUS_PROPOSED
        )
        self.assertEqual(w_today.timing_badge['label'], 'Today')
        self.assertEqual(w_today.status_badge['label'], 'Pending Review')
        self.assertEqual(w_today.seats_badge['label'], 'Seats Left: 20')
