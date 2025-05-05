from django.urls import path
from . import views
from django.urls import include

urlpatterns = [
    path('', views.base, name='base'),
    path('cards/', views.CardListView.as_view(), name='cards'),
    path('card/<int:pk>', views.CardDetailView.as_view(), name='card-detail'),
    path('mycards/', views.CardsByUserListView.as_view(), name='my-cards'),
    path("about/", views.credit_metrics, name="about",),
    path('add/', views.create_card_instance, name='create-card-instance'),
    path('<uuid:pk>', views.CardInstanceView.as_view(), name='cardinstance-detail'),
    path('<uuid:pk>/delete/', views.CardInstanceDeleteView.as_view(), name='cardinstance-delete'),
    path('<uuid:pk>/update/', views.CardInstanceUpdateView.as_view(), name='cardinstance-update'),
    path('compare/', views.compare_cards, name='compare-cards'),   
]   