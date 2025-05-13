from django.contrib import admin
from .models import Card, CardInstance, LoungeOption, HotelOption, RentalOption, RewardCategory, CardReward,Credit,Protection
# Register your models here.


admin.site.register(Card)
admin.site.register(CardInstance)
admin.site.register(LoungeOption)
admin.site.register(HotelOption)
admin.site.register(RentalOption)
admin.site.register(RewardCategory)
admin.site.register(CardReward)
admin.site.register(Credit)
admin.site.register(Protection)

class CardAdmin(admin.ModelAdmin):
    list_display = ('name', 'issuer', 'get_lounge_access', 'get_hotel_rental_status')
