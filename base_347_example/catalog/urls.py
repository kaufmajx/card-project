from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='base'),
    path('cards/', views.CardListView.as_view(), name='cards'),
    path('card/<int:pk>', views.CardDetailView.as_view(), name='card-detail'),
    path('mycards/', views.CardsByUserListView.as_view(), name='my-cards'),
]