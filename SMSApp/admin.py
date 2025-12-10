from django.contrib import admin
from .models import Room, Booking, Review

# Register your models here.


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['room_number', 'title', 'room_type', 'price_per_night', 'capacity', 'status', 'created_at']
    list_filter = ['room_type', 'status', 'created_at']
    search_fields = ['room_number', 'title', 'description']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('room_number', 'title', 'room_type', 'description')
        }),
        ('Pricing & Capacity', {
            'fields': ('price_per_night', 'capacity')
        }),
        ('Details', {
            'fields': ('amenities', 'image_url', 'status')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['id', 'guest_name', 'room', 'check_in', 'check_out', 'total_amount', 'payment_status', 'booking_date']
    list_filter = ['payment_status', 'check_in', 'check_out', 'booking_date']
    search_fields = ['guest_name', 'guest_email', 'guest_phone', 'room__room_number']
    readonly_fields = ['booking_date', 'total_amount']
    date_hierarchy = 'booking_date'
    fieldsets = (
        ('Guest Information', {
            'fields': ('guest_name', 'guest_email', 'guest_phone')
        }),
        ('Booking Details', {
            'fields': ('room', 'check_in', 'check_out', 'number_of_guests', 'special_requests')
        }),
        ('Payment', {
            'fields': ('total_amount', 'payment_status', 'payment_date')
        }),
        ('Timestamps', {
            'fields': ('booking_date',),
            'classes': ('collapse',)
        }),
    )


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['guest_name', 'rating', 'room', 'is_approved', 'created_at']
    list_filter = ['rating', 'is_approved', 'created_at']
    search_fields = ['guest_name', 'guest_email', 'review_text']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Guest Information', {
            'fields': ('guest_name', 'guest_email')
        }),
        ('Review Details', {
            'fields': ('rating', 'review_text', 'room')
        }),
        ('Moderation', {
            'fields': ('is_approved',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )