from django import forms
from .models import CardInstance

class CardInstanceForm(forms.ModelForm):
    class Meta:
        model = CardInstance
        fields = [
            'card', 'status', 'card_last_four', 'date_opened', 'date_closed',
            'credit_limit', 'bonus_status', 'bonus_spending', 'bonus_length_days', 'date_bonus_earned',
            'user_notes', 'best_way_to_redeem_rewards', 'recommended_use_case',
            'keep_card_after_1_year',
        ]
        
        
