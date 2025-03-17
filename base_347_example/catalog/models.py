from django.db import models
from django.db import models
from django.urls import reverse
import uuid
from django.conf import settings

class LoungeOption(models.Model):
    name = models.CharField(max_length=100, choices=[(x, x) for x in [
        'Plaza Premium', 'Priority Pass', 'American Express Centurion', 'Capital One Lounge', 'Sapphire Lounge'
    ]])

    def __str__(self):
        return self.name


class HotelRentalOption(models.Model):
    name = models.CharField(max_length=100, choices=[(x, x) for x in [
        'Hertz Gold', 'Avis Preferred', 'National Emerald Club', 'Marriott Gold', 'Hilton Gold', 'Hyatt Explorist'
    ]])

    def __str__(self):
        return self.name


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
    )
    CARD_TYPE = (
        ('m', 'Mastercard'),
        ('a', 'American Express'),
        ('d', 'Discover'),
        ('vi', 'Visa Infinite'),
        ('vs', 'Visa Signature'),
    )
    
    REWARDS = (
        ('c', 'Cashback'),
        ('p', 'Points'),
        ('m', 'Miles'),
    )
    
    POINT_TYPES = (
        
    )
    
    

    # Fields
    name = models.CharField(max_length=120, help_text="Enter card name", null=True, blank=True)
    issuer = models.CharField(max_length=20, blank=True, default='', choices=ISSUERS,help_text="Choose issuer", null=True)
    type = models.CharField(max_length=28, null=True, blank=True, choices=TYPE,help_text="Please choose type")
    annual_fee = models.PositiveIntegerField(null=True, blank=True)
    rewards_type = models.CharField(max_length=10, choices=REWARDS, null=True, blank=True)
    
    # Travel & Perks
    annual_travel_credit = models.PositiveIntegerField(null=True, blank=True)
    annual_travel_credit_terms = models.CharField(max_length=255, null=True, blank=True)
    tsa_precheck_credit = models.PositiveIntegerField(null=True, blank=True)
    clear_credit = models.PositiveIntegerField(null=True, blank=True)
    
    # Travel & Perks (Many-to-Many relationships)
    lounge_access = models.ManyToManyField(LoungeOption, blank=True)
    hotel_rental_status = models.ManyToManyField(HotelRentalOption, blank=True)

    def get_lounge_access(self):
        return ', '.join([lounge.name for lounge in self.lounge_access.all()])

    def get_hotel_rental_status(self):
        return ', '.join([hotel.name for hotel in self.hotel_rental_status.all()])
    
    def __str__(self):
        return f"{self.name} ({self.issuer})"
    
    
    # Protections & Warranties (JSON field for dynamic entries)
    protections_warranties = models.JSONField(default=dict, null=True, blank=True)  
    # Example format: {"Extended Warranty": {"Coverage": "$10,000", "Duration": "1 Year"}, "Price Protection": {"Coverage": "$500", "Period": "60 Days"}}

    # Travel Insurance (JSON field for dynamic insurance options)
    travel_insurance = models.JSONField(default=dict, null=True, blank=True)  
    # Example format: {"Trip Cancellation": {"Coverage": "$5,000", "Reason": "Medical Emergency"}, "Baggage Delay": {"Min Delay": "6 hours", "Coverage": "$300"}}

    # Protection Details (JSON field for structured claims)
    protection_details = models.JSONField(default=dict, null=True, blank=True)
    # Example format: {"Per Claim Limit": "$1,000", "Max Coverage": "$10,000"}

    # Streaming & Cell Protection (JSON field for benefits)
    streaming_cell_protection = models.JSONField(default=dict, null=True, blank=True)  
    # Example format: {"Streaming Credit": "$10/month", "Cell Phone Protection": {"Per Claim": "$600", "Period": "12 months"}}

    # Travel Delay Insurance (JSON field for structured benefits)
    travel_delay_insurance = models.JSONField(default=dict, null=True, blank=True)
    # Example format: {"Trip Delay Coverage": {"Coverage": "$500", "Min Delay": "6 hours"}}

    class Meta:
        app_label = 'catalog'
        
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
    card_last_four = models.CharField(max_length=4, unique=True, help_text="Last four of the card", null=True, blank=True)  
    date_opened = models.DateField(null=True, blank=True)
    date_closed = models.DateField(null=True, blank=True)
    credit_limit = models.PositiveIntegerField(help_text='Enter your credit limit', null=True, blank=True)
    
    # Bonus
    bonus_spending = models.PositiveIntegerField(help_text='Enter the spending requirement', null=True, blank=True)
    bonus_length_days = models.PositiveIntegerField(help_text='Enter your number of days to hit spending requirement', null=True, blank=True)
    bonus_status = models.CharField(
        max_length=20,
        choices=[('Not Earned', 'Not Earned'), ('Earned', 'Earned'),],
        default='Not Earned',
        null=True, 
        blank=True
    )  
    bonus_earned = models.DateField(null=True, blank=True)
    
    
    user_notes = models.TextField(null=True, blank=True)
    best_way_to_redeem_rewards = models.CharField(max_length=255, blank=True, null=True)
    recommended_use_case = models.TextField(blank=True, null=True)
    keep_card_after_1_year = models.BooleanField(default=False, null=True, blank=True)  
    status = models.CharField(max_length=120,choices=STATUS, default='a', help_text="Choose status", null=True, blank=True)

    # Metadata
    class Meta:
        verbose_name = 'Card Instance'
        verbose_name_plural = 'Card Instances'

    # Methods
    def get_absolute_url(self):
        """Returns the URL to access a particular instance of MyModelName."""
        return reverse('card-detail', kwargs={'id': self.id})


    def __str__(self):
        """String for representing the MyModelName object (in Admin site etc.)."""
        return f"{self.card.name} (User: {self.card_holder.username})"