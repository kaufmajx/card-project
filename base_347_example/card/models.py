import datetime
from django.db import models
from django.urls import reverse
import uuid
from django.conf import settings

class LoungeOption(models.Model):  
    name = models.CharField(max_length=100, unique=True)
    
    class Meta:
        pass
        
    def __str__(self):
        return self.name


class HotelOption(models.Model):
    name = models.CharField(max_length=100, unique=True)
    
    class Meta:
        pass
        
    def __str__(self):
        return self.name


class RentalOption(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        pass
        
    def __str__(self):
        return self.name


class RewardCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_generic = models.BooleanField(default=True)  

    class Meta:
        pass
        
    def __str__(self):
        return self.name

class CardReward(models.Model):
    # card = models.ForeignKey(Card, on_delete=models.CASCADE, related_name="rewards")
    category = models.ForeignKey(RewardCategory, on_delete=models.CASCADE)
    multiplier = models.DecimalField(max_digits=4, decimal_places=2)
    notes = models.TextField(blank=True)

    # class Meta:
    #     unique_together = ('card', 'category')
    
    class Meta:
        pass
        

    def __str__(self):
        # return f"{self.card.name} - {self.multiplier}x on {self.category.name}"
        return f"{self.multiplier}x on {self.category.name}"

    
class Credit(models.Model):
    name = models.CharField(max_length=100, help_text="e.g., Streaming Credit, Hotel Credit")
    value = models.CharField(max_length=50, help_text='e.g., "$10/month", "$50/year"')
    # card = models.ForeignKey('Card', on_delete=models.CASCADE, related_name='credits')
    terms = models.TextField(blank=True, null=True)
    
    class Meta:
        pass
        
    def __str__(self):
        return f"{self.name}: {self.value}"

    
class Card(models.Model):
    """A typical class defining a model, derived from the Model class."""
    ISSUERS = (
    ('American Express', 'American Express'),
    ('Chase', 'Chase'),
    ('Citi', 'Citi'),
    ('Capital One', 'Capital One'),
    ('Discover', 'Discover'),
    ('Bank of America', 'Bank of America'),
    ('Wells Fargo', 'Wells Fargo'),
    ('U.S. Bank', 'U.S. Bank'),
    ('Barclays', 'Barclays'),
    ('PNC Bank', 'PNC Bank'),
    ('HSBC', 'HSBC'),
    ('TD Bank', 'TD Bank'),
    ('NavyFed', 'Navy Federal Credit Union'),
    ('USAA', 'USAA'),
    ('Synchrony', 'Synchrony Bank'),
    ('Elan', 'Elan Financial Services'),
    ('Comenity', 'Comenity Bank'),
    )
    
    TYPE = (
        ('p', 'Personal'),
        ('pc', 'Personal Charge'),
        ('b', 'Business'),
        ('bs', 'Business Sole Proprietorship'),
        ('au', 'Authorized User'),
    )
    CARD_TYPE = (
        ('m', 'Mastercard'),
        ('a', 'American Express'),
        ('d', 'Discover'),
        ('v', 'Visa'),
    )
    
    REWARDS = (
        ('c', 'Cashback'),
        ('p', 'Points'),
        ('m', 'Miles'),
    )
    
    POINT_TYPES = (
        ('Amex MR', 'American Exp Membership Rewards'),
        ('Bilt', 'Bilt Rewards'),
        ('Capital One', 'Capital One Miles'),
        ('Chase UR', 'Chase Ultimate Rewards'),
        ('Citi TY', 'Citi Thank You Points'),
        ('Wells Fargo', 'Wells Fargo'),

        # Airline Programs
        ('Aerolineas Argentinas', 'Aerolíneas Argentinas'),
        ('Aeromexico', 'Aeromexico Club Premier'),
        ('Air Canada', 'Air Canada Aeroplan'),
        ('Flying Blue', 'Air France/KLM Flying Blue'),
        ('Alaska', 'Alaska Airlines Mileage Plan'),
        ('American', 'American Airlines AAdvantage'),
        ('Avianca', 'Avianca LifeMiles'),
        ('Delta', 'Delta SkyMiles'),
        ('Emirates', 'Emirates Skywards'),
        ('Etihad', 'Etihad Guest'),
        ('Finnair', 'Finnair Plus Avios'),
        ('Iberia', 'Iberia Plus Avios'),
        ('JetBlue', 'JetBlue True Blue'),
        ('Miles & More', 'Miles & More'),
        ('Qantas', 'Qantas Frequent Flyer'),
        ('SAS', 'SAS EuroBonus'),
        ('Singapore', 'Singapore Airlines KrisFlyer'),
        ('Spirit', 'Spirit'),
        ('TAP', 'TAP Miles&Go'),
        ('Turkish', 'Turkish Miles & Smiles'),
        ('United', 'United MileagePlus'),
        ('Virgin Atlantic', 'Virgin Atlantic Flying Club'),
        ('Virgin Australia', 'Virgin Australia Velocity'),
    )
    
    

    # Fields
    name = models.CharField(max_length=120, help_text="Enter card name", null=True, blank=True)
    issuer = models.CharField(max_length=20, blank=True, default='', choices=ISSUERS,help_text="Choose issuer", null=True)
    type = models.CharField(max_length=28, null=True, blank=True, choices=TYPE,help_text="Please choose type")
    annual_fee = models.PositiveIntegerField(null=True, blank=True)
    rewards_type = models.CharField(max_length=10, choices=REWARDS, null=True, blank=True)
    transferable_point_program = models.CharField(
        max_length=50,
        choices=POINT_TYPES,
        blank=True,
        null=True,
        help_text="Select the point program this card earns."
    )
    spending_multipliers = models.ManyToManyField(CardReward, blank=True)
    foriegn_transaction_fee = models.BooleanField(default=True, blank=True, null=True)
    
    # Travel & Perks (Many-to-Many relationships)
    lounge_access = models.ManyToManyField(LoungeOption, blank=True)
    hotel_status = models.ManyToManyField(HotelOption, blank=True)
    rental_status = models.ManyToManyField(RentalOption, blank=True)
    credits = models.ManyToManyField(Credit, blank=True)

    # Larger fields
    protections_warranties = models.JSONField(default=dict, null=True, blank=True, help_text='Example format: {"Extended Warranty": {"Coverage": "$10,000", "Duration": "1 Year"}, "Price Protection": {"Coverage": "$500", "Period": "60 Days"}}') 
    travel_insurance = models.JSONField(default=dict, null=True, blank=True, help_text='Example format: {"Trip Cancellation": {"Coverage": "$5,000", "Reason": "Medical Emergency"}, "Baggage Delay": {"Min Delay": "6 hours", "Coverage": "$300"}}')
    protection_details = models.JSONField(default=dict, null=True, blank=True, help_text='Example format: {"Per Claim Limit": "$1,000", "Max Coverage": "$10,000"}')
    cell_protection = models.JSONField(default=dict, null=True, blank=True, help_text='Example format: {"Cell Phone Protection": {"Per Claim": "$600", "Period": "12 months"}}')  
    travel_delay_insurance = models.JSONField(default=dict, null=True, blank=True, help_text='Example format: {"Trip Delay Coverage": {"Coverage": "$500", "Min Delay": "6 hours"}}')
    
    class Meta:
        app_label = 'card'
        
    # Methods
    def get_absolute_url(self):
        """Returns the URL to access a particular instance of MyModelName."""
        return reverse('card-detail', args=[str(self.id)])

    def __str__(self):
        return f"{self.name} ({self.issuer})"

class CardInstance(models.Model):
    """A typical class defining a model, derived from the Model class."""
    
    STATUS = (
        ('a','Active'),
        ('c','Cancelled'),
        ('p','Application Pending'),
        ('d','Denied'),
        ('r','On Radar'),
    )
     
    # Fields
    id = models.UUIDField(primary_key=True, default=uuid.uuid4,
                          help_text="Unique ID for this particular book across whole library")
    card_holder = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True) 
    card = models.ForeignKey('Card', on_delete=models.RESTRICT, null=True, blank=True)
    status = models.CharField(max_length=120,choices=STATUS, default='a', null=True, blank=True)
    card_last_four = models.CharField(max_length=4, null=True, blank=True)  
    date_opened = models.DateField(null=True, blank=True, help_text="Format: YYYY-MM-DD", default=datetime.date.today)
    date_closed = models.DateField(null=True, blank=True, help_text="Format: YYYY-MM-DD")
    credit_limit = models.PositiveIntegerField(null=True, blank=True)
    
    # Bonus
    bonus_status = models.CharField(
        max_length=20,
        choices=[('Not Earned', 'Not Earned'), ('Earned', 'Earned'),],
        default='Not Earned',
        null=True, 
        blank=True
    )  
    date_bonus_earned = models.DateField(null=True, blank=True, help_text="Leave blank if not earned")
    bonus_spending = models.PositiveIntegerField(help_text='Spending requirement', null=True, blank=True)
    bonus_length_days = models.PositiveIntegerField(help_text='Enter your number of days to hit spending requirement', null=True, blank=True)
    bonus_amount = models.PositiveIntegerField(help_text='Either number of points or amount of cashback', null=True, blank=True)
    
    user_notes = models.TextField(null=True, blank=True)
    best_way_to_redeem_rewards = models.CharField(max_length=255, blank=True, null=True)
    recommended_use_case = models.TextField(blank=True, null=True)
    keep_card_after_1_year = models.BooleanField(default=False, null=True, blank=True)  
    

    # Metadata
    class Meta:
        verbose_name = 'Card Instance'
        verbose_name_plural = 'Card Instances'

    # Methods
    def get_absolute_url(self):
        return reverse('cardinstance-detail', kwargs={'pk': self.id})



    def __str__(self):
        """String for representing the MyModelName object (in Admin site etc.)."""
        return f"{self.card.name} (User: {self.card_holder.username})"