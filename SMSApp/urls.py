from django.urls import path, include
from SMSApp import views
urlpatterns = [
    path('', views.home, name = 'home'),
    path('about/', views.about, name = 'about'),
    path('expertise', views.expertise, name = 'expertise'),
    path('rooms/', views.rooms, name = 'rooms'),
    path('services/', views.services, name = 'services'),
    path('contact', views.contact, name = 'contact'),
    path('dynamoUrl/<int:ID>', views.DynamicUrl, name = "dynamoUrl"),
    
    # Room Dashboard and Booking URLs
    path('dashboard/', views.room_dashboard, name = 'room_dashboard'),
    path('book/<int:room_id>/', views.book_room, name = 'book_room'),
    path('payment/<int:booking_id>/', views.payment, name = 'payment'),
    path('confirmation/<int:booking_id>/', views.booking_confirmation, name = 'booking_confirmation'),
    
    # Review URLs
    path('reviews/', views.reviews, name = 'reviews'),
    path('submit-review/', views.submit_review, name = 'submit_review'),
]