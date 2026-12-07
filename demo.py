"""Примеры выполнения всех запросов."""
from datetime import date
from sqlmodel import Session
from database import engine
from requests import available_rooms, current_stays, guest_bookings, payments_for_booking, services_for_stay


def main():
    with Session(engine) as session:
        print("Свободные номера 11-12 декабря 2026:")
        for room, category in available_rooms(session, date(2026, 12, 11), date(2026, 12, 12)):
            print(f"  {room.room_number}: {category.name}, {category.base_price} руб./сутки")
        print("Бронирования гостя 1:")
        for booking, room in guest_bookings(session, 1):
            print(f"  №{booking.id}: номер {room.room_number}, {booking.check_in_date} - {booking.check_out_date}, {booking.status}")
        print("Текущие проживания:")
        for stay, guest, room in current_stays(session):
            print(f"  №{stay.id}: {guest.last_name} {guest.first_name}, номер {room.room_number}")
        print("Оказанные услуги проживания 1:")
        for provided, service in services_for_stay(session, 1):
            print(f"  {service.name}: {provided.quantity} × {provided.unit_price} руб.")
        print("Платежи бронирования 1:")
        for payment in payments_for_booking(session, 1):
            print(f"  {payment.paid_at}: {payment.amount} руб., {payment.method}")


if __name__ == "__main__":
    main()
