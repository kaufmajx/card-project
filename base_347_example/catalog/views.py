from django.shortcuts import render

# Create your views here.
from .models import Card, CardInstance

def index(request):
    """View function for home page of site."""

    # Generate counts of some of the main objects
    num_cards = Card.objects.all().count()
    num_instances = 1

    # Available books (status = 'a')
    num_instances_available = 2

    # The 'all()' is implied by default.

    context = {
        'num_cards': num_cards,
        'num_instances': num_instances,
        'num_instances_available': num_instances_available,
    }

    # Render the HTML template index.html with the data in the context variable
    return render(request, 'index.html', context=context)

from django.views import generic

class CardListView(generic.ListView):
    model = Card
    paginate_by = 10

class CardDetailView(generic.DetailView):
    model = Card




from django.contrib.auth.mixins import LoginRequiredMixin

class CardsByUserListView(LoginRequiredMixin,generic.ListView):
    """Generic class-based view listing books on loan to current user."""
    model = CardInstance
    template_name = 'catalog/cardinstance_list_user.html'
    paginate_by = 10

    def get_queryset(self):
        return (
            CardInstance.objects.filter(card_holder=self.request.user)
            .filter(status__exact='a')
            .order_by('date_opened')
        )
