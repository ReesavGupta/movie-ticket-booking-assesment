# Movie Ticket Booking System

 movie ticket booking system that allows admins to manage movies, theatres, screens, and shows, and enables users to browse, select seats, and book tickets. This system includes authentication and role-based access control.

 Two roles:
    - Admin: Full access to theatre, movie, and show management.
    - User: Can browse and book tickets.
 Protect endpoints based on roles:
    Admin-only routes (prefixed with /admin) should be accessible only to admins.
 User routes are accessible only to authenticated users.


 ## Admin Capabilities

    Create, update, and delete theatres.
    Add multiple screens under each theatre.
    Define seats for each screen (e.g., A1–A10, B1–B10).
    Create, update, and delete movies.
    Schedule shows by assigning a movie to a specific screen with date, time, and price.
    View all user bookings for management and analytics.

## User Capabilities
    Register and log in.
    View available movies and shows.
    View theatre and screen details with seat layout.
    Check seat availability for a selected showtime.
    Select specific seats and book tickets.
    View their booking history and details.
    Cancel their bookings (if allowed by policy).

