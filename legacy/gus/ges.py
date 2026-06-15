import time
import Booking
import menu
from datetime import date
import mysql.connector
import random

con = mysql.connector.connect(host='localhost', user='root',password='Soorya', database='hotel')
cur = con.cursor()
query = 'select * from room'
cur.execute(query)

def simulate_gesture():
    gesture=input('''Gesture
b to book for others
m to book for myself''')
    return gesture

def main():
    while True:
        gesture=simulate_gesture()
        if gesture=='b':
            Booking.roomselect()
        elif gesture=='m':
            name = 'XYZ'
            code = random.randint(1000,9999)
            regdate = date.today()
            Booking.searchroom()
            Booking.bookingRecord()
            status = 'Not Checked in'
            sql = "insert into guest values ('"+str(code)+"','"+name+"','"+regdate+"','"+room+"','"+checkin+"','"+checkout+"','"+status+"','"+str(days)+"','"+str(Total)+"')"
            sql2 = "update room set Status = 'Occupied' where Roomno = '"+str(room)+"'"
            cur.execute(sql)
            cur.execute(sql2)
            con.commit()
            print("booking code is:",code)
            search.search()

    command = input("Enter 'q' to quit or any key to continue: ").strip().lower()
    while True:
        if command == 'q':
            break
        else:
            menu.main()

if __name__ == "__main__":
    main()
