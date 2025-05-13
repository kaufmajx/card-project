from django.shortcuts import redirect, render, render, get_list_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse, reverse_lazy
from .models import Card, CardInstance
from django.views import generic
from django.db.models import Sum, Q
from django.contrib.auth.decorators import login_required
from .forms import CardInstanceForm
from datetime import date, timedelta
from collections import defaultdict
from django.views.generic.edit import DeleteView,UpdateView

def base(request):
    return render(request, 'base.html')


@login_required
def create_card_instance(request):
    if request.method == 'POST':
        form = CardInstanceForm(request.POST)
        if form.is_valid():
            card_instance = form.save(commit=False)
            card_instance.card_holder = request.user  # Link the card to the user
            card_instance.save()
            return redirect('/card/mycards', pk=card_instance.pk)  # or any page you want
    else:
        form = CardInstanceForm()
    
    return render(request, 'card/cardinstance_form.html', {'form': form})

class CardListView(generic.ListView):
    model = Card
    paginate_by = 10
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        num_cards = Card.objects.count()
        # Get distinct issuers
        issuers = Card.objects.values_list('issuer', flat=True).distinct().order_by('issuer')

        # Create a list of tuples with issuer and associated cards
        cards_by_issuer = [(issuer, Card.objects.filter(issuer=issuer)) for issuer in issuers]

        context = {
            'cards_by_issuer': cards_by_issuer,
            'num_cards': num_cards, 
            } 
        return context


class CardDetailView(generic.DetailView):
    model = Card

def credit_metrics(request):
    if not request.user.is_authenticated:
        return redirect('/accounts/login')
    
    user_cards = CardInstance.objects.filter(card_holder=request.user)
    point_counts = defaultdict(int)
    bonuses = {}
    num_bonuses = 0
    for card_inst in user_cards:
        program = card_inst.card.transferable_point_program
        if program and card_inst.bonus_status == 'Earned':
            point_counts[program] += card_inst.bonus_amount
        
        if card_inst.bonus_status == "Not Earned" and card_inst.bonus_spending != None:
            if card_inst.date_opened and card_inst.bonus_length_days:
                days_remaining = card_inst.bonus_length_days - (date.today() - card_inst.date_opened).days
            else:
                days_remaining = "N/A"
            num_bonuses += 1
            bonuses[card_inst] = [
                card_inst.bonus_amount,
                card_inst.bonus_spending,
                card_inst.date_opened,
                card_inst.bonus_length_days,
                days_remaining
            ]

    point_counts = dict(sorted(point_counts.items()))    
    bonuses = dict(sorted(bonuses.items(), key=lambda x: x[1][4]))
    
    
    today = date.today()
    # Define time frames
    three_months_ago = today - timedelta(days=90)
    six_months_ago = today - timedelta(days=180)
    one_year_ago = today - timedelta(days=365)
    two_years_ago = today - timedelta(days=730)

    # Total Personal Credit Limit (Excludes Business Cards)
    personal_credit_limit = user_cards.filter(card__type__startswith='p').aggregate(total=Sum('credit_limit'))['total'] or 0
    business_credit_limit = user_cards.filter(card__type__startswith='b').aggregate(total=Sum('credit_limit'))['total'] or 0
    # Chase 5/24 Rule - Count of new accounts in last 24 months
    chase_5_24_count = user_cards.filter(date_opened__gte=two_years_ago).count()

    # Average Age of Credit (in years)
    age_list = user_cards.exclude(date_opened__isnull=True).exclude(status__startswith='c').values_list('date_opened', flat=True)
    age_of_credit = sum([(today - d).days / 365 for d in age_list]) / len(age_list) if age_list else 0

    # Issuer-Specific Rules
    amex_2_90 = user_cards.filter(card__issuer='American Express', date_opened__gte=three_months_ago).count()
    amex_5_card_limit = user_cards.filter(Q(card__issuer='American Express') & Q(card__type='p') | Q(card__type='b')).count()
    
    bofa_2_2 = user_cards.filter(card__issuer='Bank Of America', date_opened__gte=today - timedelta(days=60)).count()
    bofa_3_12 = user_cards.filter(card__issuer='Bank Of America', date_opened__gte=one_year_ago).count()
    bofa_4_24 = user_cards.filter(card__issuer='Bank Of America', date_opened__gte=two_years_ago).count()

    capone_1_6 = user_cards.filter(card__issuer='Capital One', date_opened__gte=six_months_ago).count()
    chase_2_30 = user_cards.filter(card__issuer='Chase', date_opened__gte=today - timedelta(days=30)).count()
    
    citi_2_65 = user_cards.filter(card__issuer='Citi', date_opened__gte=today - timedelta(days=65)).count()

    chase_total_credit_limit = user_cards.filter(card__issuer='Chase').aggregate(total=Sum('credit_limit'))['total'] or 0
    amex_total_credit_limit = user_cards.filter(card__issuer='American Express').aggregate(total=Sum('credit_limit'))['total'] or 0
    citi_total_credit_limit = user_cards.filter(card__issuer='Citi').aggregate(total=Sum('credit_limit'))['total'] or 0
    bofa_total_credit_limit = user_cards.filter(card__issuer='Bank Of America').aggregate(total=Sum('credit_limit'))['total'] or 0
    capone_total_credit_limit = user_cards.filter(card__issuer='Capital One').aggregate(total=Sum('credit_limit'))['total'] or 0

    # Hard Pulls (assuming status='p' means pending application)
    hard_pulls_3mo = user_cards.filter(status='p', date_opened__gte=three_months_ago).count()
    hard_pulls_6mo = user_cards.filter(status='p', date_opened__gte=six_months_ago).count()
    hard_pulls_1yr = user_cards.filter(status='p', date_opened__gte=one_year_ago).count()
    hard_pulls_2yr = user_cards.filter(status='p', date_opened__gte=two_years_ago).count()

    # New Personal Accounts (Excludes Business Cards)
    new_personal_accounts_3mo = user_cards.filter(card__type__startswith='p', date_opened__gte=three_months_ago).count()
    new_personal_accounts_6mo = user_cards.filter(card__type__startswith='p', date_opened__gte=six_months_ago).count()
    new_personal_accounts_1yr = user_cards.filter(card__type__startswith='p', date_opened__gte=one_year_ago).count()
    new_personal_accounts_2yr = user_cards.filter(card__type__startswith='p', date_opened__gte=two_years_ago).count()
    issuers = [
        "American Express", "Bank Of America", "Capital One",
        "Chase", "Citi"
    ]
    #  "Barclaycard", "Discover", "USBank", "Wells Fargo"
    context = {
        'personal_credit_limit': personal_credit_limit,
        'business_credit_limit': business_credit_limit, 
        'chase_5_24_count': chase_5_24_count,
        'average_age_of_credit': round(age_of_credit, 2),

        'amex_2_90': amex_2_90,
        'amex_5_card_limit': amex_5_card_limit,

        'bofa_2_2': bofa_2_2,
        'bofa_3_12': bofa_3_12,
        'bofa_4_24': bofa_4_24,

        'capone_1_6': capone_1_6,
        'chase_2_30': chase_2_30,
        'citi_2_65': citi_2_65,

        'chase_total_credit_limit': chase_total_credit_limit,
        'amex_total_credit_limit': amex_total_credit_limit,
        'citi_total_credit_limit': citi_total_credit_limit,
        'capone_total_credit_limit': capone_total_credit_limit,
        'bofa_total_credit_limit': bofa_total_credit_limit,
        
        'hard_pulls_3mo': hard_pulls_3mo,
        'hard_pulls_6mo': hard_pulls_6mo,
        'hard_pulls_1yr': hard_pulls_1yr,
        'hard_pulls_2yr': hard_pulls_2yr,

        'new_personal_accounts_3mo': new_personal_accounts_3mo,
        'new_personal_accounts_6mo': new_personal_accounts_6mo,
        'new_personal_accounts_1yr': new_personal_accounts_1yr,
        'new_personal_accounts_2yr': new_personal_accounts_2yr,
        'point_counts': dict(point_counts),
        'bonuses': dict(bonuses),
        'issuers': issuers,
        'num_bonuses': num_bonuses,
    }
    
    return render(request, 'card/metrics.html', context)





class CardInstanceUpdateView(UpdateView):
    model = CardInstance
    fields = [
        'status', 'card_last_four', 'date_opened', 'date_closed',
        'credit_limit', 'bonus_status', 'date_bonus_earned', 'bonus_spending', 'bonus_length_days', 'bonus_amount',
        'user_notes', 'best_way_to_redeem_rewards', 'recommended_use_case',
        'keep_card_after_1_year',
    ]
    template_name = 'card/cardinstance_form.html'

    def get_queryset(self):
        # Only allow the card holder to edit
        return CardInstance.objects.filter(card_holder=self.request.user)

    def get_success_url(self):
        return reverse('cardinstance-detail', kwargs={'pk': self.object.pk})
    
    

class CardInstanceDeleteView(DeleteView):
    model = CardInstance
    template_name = 'card/cardinstance_confirm_delete.html'
    success_url = reverse_lazy('my-cards')  # or wherever you want to redirect after deletion

    def get_queryset(self):
        return CardInstance.objects.filter(card_holder=self.request.user)
    
    
class CardInstanceView(generic.DetailView):
    model = CardInstance
    template_name = 'card/cardinstance_detail.html'
    context_object_name = 'cardinstance' 
    


    

class CardsByUserListView(LoginRequiredMixin,generic.ListView):
    """Generic class-based view listing books on loan to current user."""
    model = CardInstance
    template_name = 'card/cardinstance_list_user.html'
    paginate_by = 10

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Get distinct issuers
        issuers = Card.objects.values_list('issuer', flat=True).distinct().order_by('issuer')
        num_cards = CardInstance.objects.filter(status='a').count()
        # Create a list of tuples with issuer and associated cards
        cards_by_issuer = [(issuer, CardInstance.objects.filter(card__issuer=issuer)) for issuer in issuers]

        context = {
            'cards_by_issuer':cards_by_issuer,
            'num_cards': num_cards,
                   }
        return context
    
      



def compare_cards(request):
    card_ids = request.GET.getlist('cards')
    if not card_ids:
        all_cards = Card.objects.all()
        return render(request, 'card/compare_card_select.html', {'all_cards': all_cards})

    cards = get_list_or_404(Card, id__in=card_ids)
    return render(request, 'card/compare.html', {'cards': cards})

def compare_card_select_view(request):
    all_cards = Card.objects.all()
    return render(request, 'card/compare_card_select.html', {'all_cards': all_cards})
