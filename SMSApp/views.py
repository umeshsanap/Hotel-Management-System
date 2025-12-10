from django.shortcuts import render, redirect, get_object_or_404
from django.shortcuts import HttpResponse
from django.contrib import messages
from django.db.models import Q, Avg
from datetime import datetime, date

from SMSApp.models import Room, Booking, Review
# Create your views here.
def home(request):
    return render(request, 'smsapp/home.html')

def about(request):
    return render(request, 'smsapp/about.html')

def expertise(request):
    return render(request, 'smsapp/expertise.html')

def rooms(request):
    rooms_list = Room.objects.filter(status='available')
    return render(request, 'smsapp/rooms.html', {'rooms': rooms_list})

def services(request):
    return render(request, 'smsapp/services.html')

def contact(request):
    return render(request, 'smsapp/contact.html')

def index(request):
    data = {
        'title':'This is my index Page',
        'bdata':'Welcome To FBIS..!',
        'courselist':['python','java','genAI','c','c++','c#'],
        'number':[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16],
        'student':[
            {'name':'umesh','address':'niphad'},
            {'name':'rakesh','address':'nashik'},
            {'name':'radhika','address':'Bagalwadi'},
            {'name':'Aliyan','address':'Ugaon'}

        ]
    }  
    return render(request, 'smsapp/home.html', data)

def DynamicUrl(request, ID):
    return HttpResponse(ID)


# Room Dashboard (Read-only)
def room_dashboard(request):
    """Read-only dashboard to display all room information"""
    # Get all rooms for statistics (before filtering)
    all_rooms = Room.objects.all()
    
    # Get statistics from all rooms
    total_rooms = all_rooms.count()
    available_rooms = all_rooms.filter(status='available').count()
    occupied_rooms = all_rooms.filter(status='occupied').count()
    maintenance_rooms = all_rooms.filter(status='maintenance').count()
    
    # Start with all rooms for filtering
    rooms = Room.objects.all().order_by('room_number')
    
    # Filter by room type if provided
    room_type_filter = request.GET.get('room_type', '')
    if room_type_filter:
        rooms = rooms.filter(room_type=room_type_filter)
    
    # Filter by status if provided
    status_filter = request.GET.get('status', '')
    if status_filter:
        rooms = rooms.filter(status=status_filter)
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        rooms = rooms.filter(
            Q(room_number__icontains=search_query) |
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    context = {
        'rooms': rooms,
        'total_rooms': total_rooms,
        'available_rooms': available_rooms,
        'occupied_rooms': occupied_rooms,
        'maintenance_rooms': maintenance_rooms,
        'room_type_filter': room_type_filter,
        'status_filter': status_filter,
        'search_query': search_query,
    }
    
    return render(request, 'smsapp/room_dashboard.html', context)


# Room Booking Views
def book_room(request, room_id):
    """Display booking form for a specific room"""
    room = get_object_or_404(Room, id=room_id, status='available')
    
    # Get today's date for min date in form
    today = date.today()
    
    if request.method == 'POST':
        guest_name = request.POST.get('guest_name')
        guest_email = request.POST.get('guest_email')
        guest_phone = request.POST.get('guest_phone')
        check_in = request.POST.get('check_in')
        check_out = request.POST.get('check_out')
        number_of_guests = int(request.POST.get('number_of_guests', 1))
        special_requests = request.POST.get('special_requests', '')
        
        # Validate dates
        try:
            check_in_date = datetime.strptime(check_in, '%Y-%m-%d').date()
            check_out_date = datetime.strptime(check_out, '%Y-%m-%d').date()
            
            if check_in_date < date.today():
                messages.error(request, 'Check-in date cannot be in the past.')
                return redirect('book_room', room_id=room_id)
            
            if check_out_date <= check_in_date:
                messages.error(request, 'Check-out date must be after check-in date.')
                return redirect('book_room', room_id=room_id)
            
            # Calculate total amount
            nights = (check_out_date - check_in_date).days
            total_amount = room.price_per_night * nights
            
            # Check if room is available for the selected dates
            conflicting_bookings = Booking.objects.filter(
                room=room,
                payment_status__in=['pending', 'completed'],
                check_in__lt=check_out_date,
                check_out__gt=check_in_date
            )
            
            if conflicting_bookings.exists():
                messages.error(request, 'Room is not available for the selected dates.')
                return redirect('book_room', room_id=room_id)
            
            # Create booking
            booking = Booking.objects.create(
                room=room,
                guest_name=guest_name,
                guest_email=guest_email,
                guest_phone=guest_phone,
                check_in=check_in_date,
                check_out=check_out_date,
                number_of_guests=number_of_guests,
                total_amount=total_amount,
                special_requests=special_requests,
                payment_status='pending'
            )
            
            # Redirect to payment page
            return redirect('payment', booking_id=booking.id)
            
        except ValueError:
            messages.error(request, 'Invalid date format.')
            return redirect('book_room', room_id=room_id)
    
    context = {
        'room': room,
        'today': today,
    }
    return render(request, 'smsapp/book_room.html', context)


def payment(request, booking_id):
    """Payment processing page"""
    booking = get_object_or_404(Booking, id=booking_id)
    
    if request.method == 'POST':
        # Simulate payment processing
        payment_method = request.POST.get('payment_method')
        card_number = request.POST.get('card_number', '')
        card_name = request.POST.get('card_name', '')
        expiry_date = request.POST.get('expiry_date', '')
        cvv = request.POST.get('cvv', '')
        
        # In a real application, you would integrate with a payment gateway here
        # For now, we'll just mark it as completed
        booking.payment_status = 'completed'
        booking.payment_date = datetime.now()
        booking.room.status = 'occupied'
        booking.room.save()
        booking.save()
        
        messages.success(request, 'Payment completed successfully! Your booking is confirmed.')
        return redirect('booking_confirmation', booking_id=booking.id)
    
    # Calculate number of nights
    nights = (booking.check_out - booking.check_in).days
    
    context = {
        'booking': booking,
        'nights': nights,
    }
    return render(request, 'smsapp/payment.html', context)


def booking_confirmation(request, booking_id):
    """Display booking confirmation"""
    booking = get_object_or_404(Booking, id=booking_id)
    
    # Calculate number of nights
    nights = (booking.check_out - booking.check_in).days
    
    context = {
        'booking': booking,
        'nights': nights,
    }
    return render(request, 'smsapp/booking_confirmation.html', context)


# Review Views
def submit_review(request):
    """Handle review submission"""
    if request.method == 'POST':
        guest_name = request.POST.get('guest_name')
        guest_email = request.POST.get('guest_email')
        rating = int(request.POST.get('rating', 5))
        review_text = request.POST.get('review_text')
        room_id = request.POST.get('room')
        
        # Validate required fields
        if not guest_name or not guest_email or not review_text:
            messages.error(request, 'Please fill in all required fields.')
            return redirect('submit_review')
        
        # Create review
        review = Review.objects.create(
            guest_name=guest_name,
            guest_email=guest_email,
            rating=rating,
            review_text=review_text,
            room_id=room_id if room_id else None,
            is_approved=False  # Reviews need admin approval
        )
        
        messages.success(request, 'Thank you for your review! It will be published after admin approval.')
        return redirect('reviews')
    
    # GET request - show review form
    rooms = Room.objects.all().order_by('room_number')
    context = {
        'rooms': rooms,
    }
    return render(request, 'smsapp/submit_review.html', context)


def reviews(request):
    """Display all approved reviews"""
    # Show all reviews (both approved and pending for admin to see)
    # In production, you might want to filter only approved: Review.objects.filter(is_approved=True)
    reviews_list = Review.objects.all().order_by('-created_at')
    
    # Get statistics for approved reviews only
    approved_reviews = Review.objects.filter(is_approved=True)
    total_reviews = approved_reviews.count()
    avg_rating = approved_reviews.aggregate(Avg('rating'))['rating__avg'] or 0
    
    context = {
        'reviews': reviews_list,
        'total_reviews': total_reviews,
        'avg_rating': round(avg_rating, 1),
    }
    return render(request, 'smsapp/reviews.html', context)