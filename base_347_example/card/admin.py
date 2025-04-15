from django.contrib import admin
from .models import Card, CardInstance, LoungeOption, HotelOption, RentalOption
# Register your models here.


admin.site.register(Card)
admin.site.register(CardInstance)
admin.site.register(LoungeOption)
admin.site.register(HotelOption)
admin.site.register(RentalOption)

class CardAdmin(admin.ModelAdmin):
    list_display = ('name', 'issuer', 'get_lounge_access', 'get_hotel_rental_status')
