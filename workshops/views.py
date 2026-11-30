from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.db.models import Q, Sum
from django.utils import timezone
from .models import Workshop
from .forms import WorkshopForm

class WorkshopListView(ListView):
    """
    Paginated list view for browsing departmental workshops and proposals.
    Provides search across title, speaker, and venue, as well as status and date filters.
    Computes dashboard counts for total workshops, upcoming workshops, and available seats.
    """
    model = Workshop
    template_name = 'workshops/workshop_list.html'
    context_object_name = 'workshops'
    paginate_by = 5

    def paginate_queryset(self, queryset, page_size):
        """
        Gracefully handles invalid or out-of-range page numbers using get_page(),
        ensuring an invalid page query never raises Http404 or 500 error.
        """
        paginator = self.get_paginator(
            queryset,
            page_size,
            orphans=self.get_paginate_orphans(),
            allow_empty_first_page=self.get_allow_empty(),
        )
        page_kwarg = self.page_kwarg
        page_number = self.request.GET.get(page_kwarg) or 1
        page = paginator.get_page(page_number)
        return (paginator, page, page.object_list, page.has_other_pages())

    def get_queryset(self):
        queryset = Workshop.objects.select_related('created_by', 'created_by__profile')
        
        # Search query (title, speaker_name, venue)
        q = self.request.GET.get('q', '').strip()
        if q:
            queryset = queryset.filter(
                Q(title__icontains=q) |
                Q(speaker_name__icontains=q) |
                Q(venue__icontains=q)
            )

        # Status filter
        status = self.request.GET.get('status', '').strip()
        if status in [Workshop.STATUS_PROPOSED, Workshop.STATUS_APPROVED, Workshop.STATUS_REJECTED]:
            queryset = queryset.filter(status=status)

        # Date / Timing filter
        today = timezone.localdate()
        time_filter = self.request.GET.get('time_filter', '').strip()
        if time_filter == 'upcoming':
            queryset = queryset.filter(session_date__gte=today)
        elif time_filter == 'past':
            queryset = queryset.filter(session_date__lt=today)
        elif time_filter == 'today':
            queryset = queryset.filter(session_date=today)

        return queryset.order_by('session_date', 'start_time')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.localdate()

        # Departmental Dashboard Metrics
        all_workshops = Workshop.objects.all()
        context['total_workshops_count'] = all_workshops.count()
        context['upcoming_workshops_count'] = all_workshops.filter(session_date__gte=today).count()
        context['total_seats_capacity'] = all_workshops.aggregate(total=Sum('seat_limit'))['total'] or 0

        # Current filter params for sticky forms and pagination links
        context['search_query'] = self.request.GET.get('q', '')
        context['status_filter'] = self.request.GET.get('status', '')
        context['time_filter'] = self.request.GET.get('time_filter', '')
        
        # Build query string for pagination preservation (without page param)
        params = self.request.GET.copy()
        if 'page' in params:
            del params['page']
        context['extra_params'] = params.urlencode()

        return context


class WorkshopDetailView(DetailView):
    """
    Detailed view of a workshop session, speaker profile, venue, and attendance criteria.
    """
    model = Workshop
    template_name = 'workshops/workshop_detail.html'
    context_object_name = 'workshop'

    def get_queryset(self):
        return Workshop.objects.select_related('created_by', 'created_by__profile')


class WorkshopCreateView(LoginRequiredMixin, CreateView):
    """
    View for authenticated scholars or faculty to submit workshop proposals.
    Assigns created_by automatically.
    """
    model = Workshop
    form_class = WorkshopForm
    template_name = 'workshops/workshop_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        # By default proposals from non-staff are in 'proposed' status
        if not self.request.user.is_staff:
            form.instance.status = Workshop.STATUS_PROPOSED
        response = super().form_valid(form)
        messages.success(self.request, f"Workshop '{self.object.title}' has been successfully proposed!")
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = "Propose New Departmental Workshop"
        context['action_btn_text'] = "Submit Workshop Proposal"
        return context


class WorkshopUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """
    Allows the proposal owner or department staff/superusers to modify workshop details.
    """
    model = Workshop
    form_class = WorkshopForm
    template_name = 'workshops/workshop_form.html'

    def test_func(self):
        workshop = self.get_object()
        user = self.request.user
        return user.is_staff or user.is_superuser or workshop.created_by == user

    def handle_no_permission(self):
        messages.error(self.request, "You do not have permission to modify this workshop.")
        return redirect('workshops:workshop_detail', pk=self.get_object().pk)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Workshop '{self.object.title}' has been updated.")
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = f"Edit Workshop: {self.object.title}"
        context['action_btn_text'] = "Save Changes"
        context['is_edit'] = True
        return context


class WorkshopDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """
    Allows the proposal owner or department staff/superusers to cancel/delete a workshop.
    Displays a dedicated confirmation dialog.
    """
    model = Workshop
    template_name = 'workshops/workshop_confirm_delete.html'
    success_url = reverse_lazy('workshops:workshop_list')
    context_object_name = 'workshop'

    def test_func(self):
        workshop = self.get_object()
        user = self.request.user
        return user.is_staff or user.is_superuser or workshop.created_by == user

    def handle_no_permission(self):
        messages.error(self.request, "You do not have permission to delete this workshop.")
        return redirect('workshops:workshop_detail', pk=self.get_object().pk)

    def form_valid(self, form):
        title = self.object.title
        response = super().form_valid(form)
        messages.info(self.request, f"Workshop '{title}' has been deleted.")
        return response
