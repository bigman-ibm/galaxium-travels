from datetime import UTC, datetime, timezone

from sqlalchemy.orm import Session

from models import Booking, Flight, User
from schemas import (
    BookingOut,
    CancellationPreviewOut,
    CancellationTier,
    ErrorResponse,
    SeatClass,
)

# Price multipliers for each seat class
SEAT_CLASS_MULTIPLIERS = {
    'economy': 1.0,
    'business': 2.5,
    'galaxium': 5.0
}

# Cancellation policy, as (minimum whole days to departure, tier, label, refund %, fee %, credit %, policy text).
# Checked top to bottom; the first row whose minimum is met applies.
CANCELLATION_POLICY: list[tuple[int, CancellationTier, str, int, int, int, str]] = [
    (7, 'full_refund', 'Full Refund', 100, 0, 0,
     "Cancelling 7 or more days before departure earns a full refund."),
    (3, 'partial_refund', 'Partial Refund', 75, 10, 15,
     "Cancelling 3 to 6 days before departure refunds 75%, charges a 10% fee and returns 15% as travel credit."),
    (1, 'minimal_credit', 'Non-refundable', 0, 25, 25,
     "Cancelling 1 to 2 days before departure is non-refundable. A 25% fee applies and 25% is returned as travel credit."),
    (0, 'forfeit', 'Non-refundable', 0, 0, 0,
     "Cancelling on the day of departure is non-refundable. No refund or travel credit is given."),
]


def parse_departure_time(value: str) -> datetime:
    """Parse a flight departure time. Accepts 'YYYY-MM-DD HH:MM' and ISO 8601 with a 'Z' suffix.

    Values without a UTC offset are treated as UTC.
    """
    parsed = datetime.fromisoformat(value.strip())
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed


def calculate_cancellation_breakdown(
    booking_id: int, price_paid: int, days_until_departure: int
) -> CancellationPreviewOut:
    """Apply the cancellation policy to a booking price for the given whole days to departure."""
    # A flight that has already left (negative days) matches no row and keeps the last one: total forfeit.
    for min_days, tier, label, refund_pct, fee_pct, credit_pct, text in CANCELLATION_POLICY:
        if days_until_departure >= min_days:
            break
    refund = price_paid * refund_pct // 100
    fee = price_paid * fee_pct // 100
    credit = price_paid * credit_pct // 100
    return CancellationPreviewOut(
        booking_id=booking_id,
        tier=tier,
        tier_label=label,
        policy_text=text,
        days_until_departure=max(days_until_departure, 0),
        price_paid=price_paid,
        refund_amount=refund,
        fee_amount=fee,
        credit_amount=credit,
        forfeited_amount=price_paid - refund - fee - credit,
    )


def get_cancellation_preview(
    db: Session, booking_id: int, now: datetime | None = None
) -> CancellationPreviewOut | ErrorResponse:
    """Show what the traveller would get back if they cancelled this booking now.

    `now` can be injected for testing; it defaults to the current UTC time.
    """
    booking = db.query(Booking).filter(Booking.booking_id == booking_id).first()
    if not booking:
        return ErrorResponse(
            error="Booking not found",
            error_code="BOOKING_NOT_FOUND",
            details=f"Booking with ID {booking_id} not found. Please verify the booking_id."
        )

    if booking.status != "booked":
        return ErrorResponse(
            error="Booking cannot be cancelled",
            error_code="ALREADY_CANCELLED" if booking.status == "cancelled" else "NOT_CANCELLABLE",
            details=f"Booking {booking_id} has status '{booking.status}', so there is nothing to cancel."
        )

    flight = db.query(Flight).filter(Flight.flight_id == booking.flight_id).first()
    if not flight:
        return ErrorResponse(
            error="Flight not found",
            error_code="FLIGHT_NOT_FOUND",
            details=f"The flight for booking {booking_id} could not be found, so the cancellation terms cannot be worked out."
        )

    try:
        departure = parse_departure_time(flight.departure_time)
    except ValueError:
        return ErrorResponse(
            error="Invalid departure time",
            error_code="INVALID_DEPARTURE_TIME",
            details=f"The departure time of flight {flight.flight_id} is not in a recognised format."
        )

    current = now or datetime.now(tz=UTC)
    days_until_departure = (departure - current).days  # whole days, rounded down
    return calculate_cancellation_breakdown(booking_id, booking.price_paid, days_until_departure)


def book_flight(db: Session, user_id: int, name: str, flight_id: int, seat_class: SeatClass = 'economy') -> BookingOut | ErrorResponse:
    """Book a seat on a specific flight for a user in the specified seat class."""
    # Validate seat class
    if seat_class not in SEAT_CLASS_MULTIPLIERS:
        return ErrorResponse(
            error="Invalid seat class",
            error_code="INVALID_SEAT_CLASS",
            details=f"Seat class '{seat_class}' is not valid. Valid options are: economy, business, galaxium."
        )
    
    # Check flight exists
    flight = db.query(Flight).filter(Flight.flight_id == flight_id).first()
    if not flight:
        return ErrorResponse(
            error="Flight not found",
            error_code="FLIGHT_NOT_FOUND",
            details=f"The specified flight_id {flight_id} does not exist in our system. Please check the flight_id or use list_flights to see available flights."
        )

    # Check seats available for the specific class
    if seat_class == 'economy':
        seats_available = flight.economy_seats_available
    elif seat_class == 'business':
        seats_available = flight.business_seats_available
    else:  # galaxium
        seats_available = flight.galaxium_seats_available
    
    if seats_available < 1:
        return ErrorResponse(
            error=f"No {seat_class} seats available",
            error_code="NO_SEATS_AVAILABLE",
            details=f"The flight has no available seats in {seat_class} class. Please try a different class or check other flights."
        )

    # Check user exists and name matches
    user = db.query(User).filter(User.user_id == user_id, User.name == name).first()
    if not user:
        existing_user = db.query(User).filter(User.user_id == user_id).first()
        if existing_user:
            return ErrorResponse(
                error="Name mismatch",
                error_code="NAME_MISMATCH",
                details=f"User ID {user_id} exists but the name '{name}' does not match the registered name '{existing_user.name}'. Please verify the user's name or use the correct name for this user ID."
            )
        else:
            return ErrorResponse(
                error="User not found",
                error_code="USER_NOT_FOUND",
                details=f"User with ID {user_id} is not registered in our system. The user might need to register first, or you may need to check if the user_id is correct."
            )

    # Calculate price based on seat class
    price_paid = int(flight.base_price * SEAT_CLASS_MULTIPLIERS[seat_class])

    # Decrement the correct seat class counter
    if seat_class == 'economy':
        flight.economy_seats_available -= 1
    elif seat_class == 'business':
        flight.business_seats_available -= 1
    else:  # galaxium
        flight.galaxium_seats_available -= 1

    # Create booking
    new_booking = Booking(
        user_id=user_id,
        flight_id=flight_id,
        status="booked",
        booking_time=datetime.now(tz=timezone.utc).isoformat(),
        seat_class=seat_class,
        price_paid=price_paid
    )
    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)
    return BookingOut.model_validate(new_booking)


def cancel_booking(db: Session, booking_id: int) -> BookingOut | ErrorResponse:
    """Cancel an existing booking by its booking_id and restore seat to correct class."""
    booking = db.query(Booking).filter(Booking.booking_id == booking_id).first()
    if not booking:
        return ErrorResponse(
            error="Booking not found",
            error_code="BOOKING_NOT_FOUND",
            details=f"Booking with ID {booking_id} not found. The booking may have been deleted or the booking_id may be incorrect. Please verify the booking_id or check if the booking exists."
        )

    if booking.status == "cancelled":
        return ErrorResponse(
            error="Booking already cancelled",
            error_code="ALREADY_CANCELLED",
            details=f"Booking {booking_id} is already cancelled and cannot be cancelled again. The booking status is currently '{booking.status}'. If you need to make changes, please contact support."
        )

    # Restore seat to the correct class
    flight = db.query(Flight).filter(Flight.flight_id == booking.flight_id).first()
    if flight:
        if booking.seat_class == 'economy':
            flight.economy_seats_available += 1
        elif booking.seat_class == 'business':
            flight.business_seats_available += 1
        elif booking.seat_class == 'galaxium':
            flight.galaxium_seats_available += 1

    booking.status = "cancelled"
    db.commit()
    db.refresh(booking)
    return BookingOut.model_validate(booking)


def get_bookings(db: Session, user_id: int) -> list[BookingOut]:
    """Retrieve all bookings for a specific user."""
    bookings = db.query(Booking).filter(Booking.user_id == user_id).all()
    return [BookingOut.model_validate(b) for b in bookings]
