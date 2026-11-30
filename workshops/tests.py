from datetime import date, time, timedelta
from django.test import TestCase
from django.urls import reverse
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


class WorkshopCRUDViewTests(TestCase):
    """
    Test suite for Workshop CRUD views, permissions (owner vs non-owner vs staff),
    and automatic assignment of created_by.
    """
    def setUp(self):
        self.owner = User.objects.create_user(
            username='owner_user',
            email='owner@cs.department.edu',
            password='OwnerPassword123!'
        )
        self.other_user = User.objects.create_user(
            username='other_user',
            email='other@cs.department.edu',
            password='OtherPassword123!'
        )
        self.staff_user = User.objects.create_user(
            username='staff_user',
            email='staff@cs.department.edu',
            password='StaffPassword123!',
            is_staff=True
        )
        self.future_date = timezone.localdate() + timedelta(days=10)
        self.workshop = Workshop.objects.create(
            title="Distributed Consensus in Practice",
            speaker_name="Dr. Leslie Lamport",
            speaker_email="lamport@systems.org",
            session_date=self.future_date,
            start_time=time(14, 0),
            end_time=time(16, 0),
            venue="Seminar Room 303",
            seat_limit=50,
            description="TLA+ and Paxos in real production systems.",
            created_by=self.owner,
            status=Workshop.STATUS_APPROVED
        )

    def test_workshop_list_view_status_and_dashboard_metrics(self):
        response = self.client.get(reverse('workshops:workshop_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Distributed Consensus in Practice")
        self.assertIn('total_workshops_count', response.context)
        self.assertIn('upcoming_workshops_count', response.context)
        self.assertIn('total_seats_capacity', response.context)
        self.assertEqual(response.context['total_workshops_count'], 1)
        self.assertEqual(response.context['upcoming_workshops_count'], 1)
        self.assertEqual(response.context['total_seats_capacity'], 50)

    def test_workshop_detail_view(self):
        response = self.client.get(reverse('workshops:workshop_detail', kwargs={'pk': self.workshop.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Distributed Consensus in Practice")
        self.assertContains(response, "Dr. Leslie Lamport")
        self.assertContains(response, "Seminar Room 303")

    def test_workshop_create_anonymous_redirects_to_login(self):
        response = self.client.get(reverse('workshops:workshop_create'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response.url)

    def test_workshop_create_authenticated_sets_created_by(self):
        self.client.login(username='other_user', password='OtherPassword123!')
        new_date = timezone.localdate() + timedelta(days=15)
        response = self.client.post(reverse('workshops:workshop_create'), {
            'title': 'Applied Differential Privacy',
            'speaker_name': 'Prof. Cynthia Dwork',
            'speaker_email': 'dwork@harvard.edu',
            'session_date': new_date.isoformat(),
            'start_time': '10:00',
            'end_time': '12:00',
            'venue': 'Ada Lovelace Lab',
            'seat_limit': 40,
            'description': 'Theoretical formulations and algorithmic guarantees for privacy-preserving data analysis.'
        })
        self.assertEqual(response.status_code, 302)
        created_workshop = Workshop.objects.get(title='Applied Differential Privacy')
        self.assertEqual(created_workshop.created_by, self.other_user)
        self.assertEqual(created_workshop.status, Workshop.STATUS_PROPOSED)

    def test_workshop_update_owner_allowed(self):
        self.client.login(username='owner_user', password='OwnerPassword123!')
        response = self.client.post(reverse('workshops:workshop_update', kwargs={'pk': self.workshop.pk}), {
            'title': 'Distributed Consensus & TLA+ In Depth',
            'speaker_name': 'Dr. Leslie Lamport',
            'speaker_email': 'lamport@systems.org',
            'session_date': self.future_date.isoformat(),
            'start_time': '14:00',
            'end_time': '16:00',
            'venue': 'Auditorium C',
            'seat_limit': 75,
            'description': 'Updated description with hands-on TLA+ lab sessions.'
        })
        self.assertEqual(response.status_code, 302)
        self.workshop.refresh_from_db()
        self.assertEqual(self.workshop.title, 'Distributed Consensus & TLA+ In Depth')
        self.assertEqual(self.workshop.seat_limit, 75)
        self.assertEqual(self.workshop.venue, 'Auditorium C')

    def test_workshop_update_non_owner_forbidden(self):
        self.client.login(username='other_user', password='OtherPassword123!')
        response = self.client.post(reverse('workshops:workshop_update', kwargs={'pk': self.workshop.pk}), {
            'title': 'Hijacked Title Attempt',
            'speaker_name': 'Dr. Leslie Lamport',
            'speaker_email': 'lamport@systems.org',
            'session_date': self.future_date.isoformat(),
            'start_time': '14:00',
            'end_time': '16:00',
            'venue': 'Seminar Room 303',
            'seat_limit': 50,
            'description': 'Unauthorized modification attempt.'
        })
        self.assertEqual(response.status_code, 302)
        self.workshop.refresh_from_db()
        self.assertNotEqual(self.workshop.title, 'Hijacked Title Attempt')

    def test_workshop_update_staff_allowed(self):
        self.client.login(username='staff_user', password='StaffPassword123!')
        response = self.client.post(reverse('workshops:workshop_update', kwargs={'pk': self.workshop.pk}), {
            'title': 'Distributed Consensus in Practice',
            'speaker_name': 'Dr. Leslie Lamport',
            'speaker_email': 'lamport@systems.org',
            'session_date': self.future_date.isoformat(),
            'start_time': '14:00',
            'end_time': '16:00',
            'venue': 'Seminar Room 303',
            'seat_limit': 50,
            'description': 'TLA+ and Paxos in real production systems.',
            'status': Workshop.STATUS_APPROVED
        })
        self.assertEqual(response.status_code, 302)

    def test_workshop_delete_owner_allowed(self):
        self.client.login(username='owner_user', password='OwnerPassword123!')
        del_url = reverse('workshops:workshop_delete', kwargs={'pk': self.workshop.pk})
        # GET delete confirm page
        get_res = self.client.get(del_url)
        self.assertEqual(get_res.status_code, 200)
        self.assertContains(get_res, "Cancel / Delete Workshop")

        # POST delete
        post_res = self.client.post(del_url)
        self.assertEqual(post_res.status_code, 302)
        self.assertFalse(Workshop.objects.filter(pk=self.workshop.pk).exists())

    def test_workshop_delete_non_owner_forbidden(self):
        self.client.login(username='other_user', password='OtherPassword123!')
        del_url = reverse('workshops:workshop_delete', kwargs={'pk': self.workshop.pk})
        post_res = self.client.post(del_url)
        self.assertEqual(post_res.status_code, 302)
        self.assertTrue(Workshop.objects.filter(pk=self.workshop.pk).exists())



class WorkshopPaginationAndSearchTests(TestCase):
    """
    Test suite verifying:
    - 5 items per page pagination
    - Controls: Prev, Next, current page highlight, Page X of Y
    - Graceful handling of out-of-range and non-numeric page requests (no 404, no 500)
    - Search across title, speaker, venue
    - Status and date filtering
    - Preservation of query parameters across page links
    """
    def setUp(self):
        self.user = User.objects.create_user(
            username='pagination_user',
            email='pag@cs.department.edu',
            password='Password123!'
        )
        today = timezone.localdate()
        # Create 12 distinct workshops for pagination
        self.workshops = []
        for i in range(1, 13):
            w = Workshop.objects.create(
                title=f"Advanced Computing Topic {i:02d}",
                speaker_name=f"Speaker {chr(65 + (i % 5))}",
                speaker_email=f"speaker{i}@university.edu",
                session_date=today + timedelta(days=i),
                start_time=time(10, 0),
                end_time=time(12, 0),
                venue=f"Lab Room {100 + (i % 3)}",
                seat_limit=20 + i,
                description=f"Detailed syllabus for advanced computing topic module {i}.",
                created_by=self.user,
                status=Workshop.STATUS_APPROVED if i % 2 == 0 else Workshop.STATUS_PROPOSED
            )
            self.workshops.append(w)

    def test_pagination_page_1(self):
        response = self.client.get(reverse('workshops:workshop_list'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['workshops']), 5)
        self.assertEqual(response.context['page_obj'].number, 1)
        self.assertTrue(response.context['page_obj'].has_next())
        self.assertContains(response, "Page <span class=\"current-page-num\">1</span> of <span class=\"total-pages-num\">3</span>")

    def test_pagination_last_page(self):
        response = self.client.get(reverse('workshops:workshop_list') + '?page=3')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['workshops']), 2)  # 12 items: 5 + 5 + 2
        self.assertEqual(response.context['page_obj'].number, 3)
        self.assertFalse(response.context['page_obj'].has_next())
        self.assertTrue(response.context['page_obj'].has_previous())

    def test_pagination_out_of_range_handled_gracefully(self):
        # Requesting a page far beyond total pages must deliver the last page, never 404 or 500
        response = self.client.get(reverse('workshops:workshop_list') + '?page=999')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['page_obj'].number, 3)

    def test_pagination_invalid_string_handled_gracefully(self):
        # Non-numeric page parameter must fallback to page 1, never 404 or 500
        response = self.client.get(reverse('workshops:workshop_list') + '?page=invalid_page_num')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['page_obj'].number, 1)

    def test_search_by_title(self):
        response = self.client.get(reverse('workshops:workshop_list') + '?q=Topic 03')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['workshops']), 1)
        self.assertEqual(response.context['workshops'][0].title, "Advanced Computing Topic 03")

    def test_search_by_speaker(self):
        response = self.client.get(reverse('workshops:workshop_list') + '?q=Speaker B')
        self.assertEqual(response.status_code, 200)
        for w in response.context['workshops']:
            self.assertIn("Speaker B", w.speaker_name)

    def test_search_by_venue(self):
        response = self.client.get(reverse('workshops:workshop_list') + '?q=Lab Room 101')
        self.assertEqual(response.status_code, 200)
        for w in response.context['workshops']:
            self.assertEqual(w.venue, "Lab Room 101")

    def test_filter_by_status(self):
        response = self.client.get(reverse('workshops:workshop_list') + '?status=approved')
        self.assertEqual(response.status_code, 200)
        for w in response.context['workshops']:
            self.assertEqual(w.status, Workshop.STATUS_APPROVED)

    def test_pagination_preserves_search_and_filter_parameters(self):
        url = reverse('workshops:workshop_list') + '?q=Advanced&status=approved&time_filter=upcoming&page=1'
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        # Verify pagination links contain preserved parameters
        self.assertContains(response, "q=Advanced")
        self.assertContains(response, "status=approved")
        self.assertContains(response, "time_filter=upcoming")


    def test_workshop_form_clean_handles_errors(self):
        from workshops.forms import WorkshopForm
        form_data = {
            'title': 'Test Form Workshop',
            'speaker_name': 'Test Speaker',
            'speaker_email': 'test@speaker.edu',
            'session_date': (timezone.localdate() - timedelta(days=1)).isoformat(), # past date
            'start_time': '11:00',
            'end_time': '10:00', # end before start
            'venue': 'Room 101',
            'seat_limit': 0, # invalid seat
            'description': 'Short description.'
        }
        form = WorkshopForm(data=form_data, user=self.user)
        self.assertFalse(form.is_valid())
        self.assertIn('session_date', form.errors)
        self.assertIn('end_time', form.errors)
        self.assertIn('seat_limit', form.errors)
