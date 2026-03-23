from tkinter import *
from PIL import Image, ImageTk
from pymongo import MongoClient   # ✅ ADDED

# ---------- MONGODB SETUP ----------
client = MongoClient("mongodb://localhost:27017/")
db = client["movie_booking"]
collection = db["seats"]

root = Tk()
root.title("Movie Ticket Booking System")
root.geometry("1200x720")
root.configure(bg="#121212")

TICKET_PRICE = 150

# ---------- SCROLL SYSTEM ----------

canvas = Canvas(root, bg="#121212")
scrollbar = Scrollbar(root, orient="vertical", command=canvas.yview)

scroll_frame = Frame(canvas, bg="#121212")

scroll_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
)

canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side=LEFT, fill=BOTH, expand=True)
scrollbar.pack(side=RIGHT, fill=Y)

# ---------- TITLE ----------

Label(scroll_frame,
      text="MOVIE TICKET BOOKING SYSTEM",
      font=("Arial",28,"bold"),
      bg="#121212",
      fg="gold").pack(pady=20)

# ---------- MAIN FRAMES ----------

main_frame = Frame(scroll_frame,bg="#121212")
main_frame.pack()

left_frame = Frame(main_frame,bg="#121212")
left_frame.pack(side=LEFT,padx=40)

right_frame = Frame(main_frame,bg="#121212")
right_frame.pack(side=RIGHT,padx=40)

# ---------- MOVIES ----------

movies = {
"Mankatha":{"rating":"⭐4.8","tickets":50},
"Good Bad Ugly":{"rating":"⭐4.7","tickets":40},
"Billa":{"rating":"⭐4.7","tickets":35},
"Vedalam":{"rating":"⭐4.6","tickets":45},
"Veeram":{"rating":"⭐4.5","tickets":42},
"Anjaan":{"rating":"⭐4.3","tickets":38}
}

shows = ["Morning Show (9:00 AM)","Afternoon Show (1:00 PM)","Evening Show (4:00 PM)","Night Show (9:00 PM)"]

# ---------- SEAT DATABASE (MOVIE + SHOW BASED) ----------

seat_database = {}

for movie in movies:
    seat_database[movie] = {}
    for show in shows:
        seat_database[movie][show] = []

# ---------- LOAD FROM MONGODB ----------
def load_from_db():
    for record in collection.find():
        movie = record["movie"]
        show = record["show"]
        seats = record["seats"]

        if movie in seat_database and show in seat_database[movie]:
            seat_database[movie][show] = seats

load_from_db()

# ---------- POSTERS ----------

poster_frame = Frame(left_frame,bg="#121212")
poster_frame.pack(pady=10)

def load_img(path):
    img = Image.open(path)
    img = img.resize((120,170))
    return ImageTk.PhotoImage(img)

mankatha = load_img("images/mankatha.jpg")
gba = load_img("images/goodbadugly.jpg")
billa = load_img("images/billa.jpg")
vedalam = load_img("images/vedalam.jpg")
veeram = load_img("images/veeram.jpg")
anjaan = load_img("images/anjaan.jpg")

Label(poster_frame,image=mankatha,bg="#121212").grid(row=0,column=0,padx=10)
Label(poster_frame,image=gba,bg="#121212").grid(row=0,column=1,padx=10)
Label(poster_frame,image=billa,bg="#121212").grid(row=0,column=2,padx=10)
Label(poster_frame,image=vedalam,bg="#121212").grid(row=0,column=3,padx=10)
Label(poster_frame,image=veeram,bg="#121212").grid(row=0,column=4,padx=10)
Label(poster_frame,image=anjaan,bg="#121212").grid(row=0,column=5,padx=10)

# ---------- MOVIE LIST ----------

Label(left_frame,text="NOW SHOWING",
font=("Arial",18,"bold"),
bg="#121212",fg="white").pack()

for m in movies:
    Label(left_frame,
    text=m+" | Rating:"+movies[m]["rating"]+" | Tickets:"+str(movies[m]["tickets"]),
    bg="#121212",fg="white").pack()

movie_var = StringVar()
show_var = StringVar()

Label(left_frame,text="Select Movie",bg="#121212",fg="white").pack()
OptionMenu(left_frame,movie_var,*movies.keys()).pack()

Label(left_frame,text="Select Show Time",bg="#121212",fg="white").pack()
OptionMenu(left_frame,show_var,*shows).pack()

# ---------- SCREEN ----------

Label(left_frame,
text="SCREEN THIS WAY",
font=("Arial",12,"bold"),
bg="gray",
fg="white",
width=30).pack(pady=(10,0))

Frame(left_frame,bg="white",height=3,width=300).pack(pady=(0,10))

# ---------- SEAT COUNT ----------

seat_count_label = Label(left_frame,
text="Number of Seats Selected: 0",
bg="#121212",
fg="yellow",
font=("Arial",12,"bold"))
seat_count_label.pack(pady=5)

# ---------- SEAT LAYOUT ----------

seat_frame = Frame(left_frame,bg="#121212")
seat_frame.pack()

seats = [
"A1","A2","A3","A4","A5",
"B1","B2","B3","B4","B5",
"C1","C2","C3","C4","C5"
]

selected=[]
buttons={}

def update_seat_count():
    seat_count_label.config(text="Number of Seats Selected: "+str(len(selected)))

def select_seat(seat,btn):

    movie = movie_var.get()
    show = show_var.get()

    if movie=="" or show=="":
        return

    booked = seat_database[movie][show]

    if seat in booked:
        return

    if seat not in selected:
        selected.append(seat)
        btn.config(bg="red")
    else:
        selected.remove(seat)
        btn.config(bg="#2ecc71")

    update_seat_count()

r=0
c=0

for seat in seats:

    b=Button(seat_frame,text=seat,width=6,height=2,bg="#2ecc71",fg="white")
    b.grid(row=r,column=c,padx=5,pady=5)

    buttons[seat]=b
    b.config(command=lambda s=seat,b=b:select_seat(s,b))

    c+=1
    if c==5:
        c=0
        r+=1

# ---------- REFRESH SEATS ----------

def refresh_seats(*args):

    movie = movie_var.get()
    show = show_var.get()

    if movie=="" or show=="":
        return

    booked = seat_database[movie][show]

    for seat in seats:

        if seat in booked:
            buttons[seat].config(bg="black",state=DISABLED)
        else:
            buttons[seat].config(bg="#2ecc71",state=NORMAL)

    selected.clear()
    update_seat_count()

movie_var.trace("w",refresh_seats)
show_var.trace("w",refresh_seats)

# ---------- FOOD ----------

food_frame = Frame(right_frame,bg="#121212")
food_frame.pack(pady=10)

Label(food_frame,
text="FOOD & BEVERAGES",
font=("Arial",16,"bold"),
bg="#121212",fg="gold").pack()

food_items={
"Popcorn":120,
"Nachos":150,
"Burger":200,
"Pizza":180,
"Coke":90
}

food_vars={}

for item in food_items:

    var=IntVar()

    Checkbutton(food_frame,
    text=item+" ₹"+str(food_items[item]),
    variable=var,
    bg="#121212",
    fg="white",
    selectcolor="#121212").pack(anchor="w")

    food_vars[item]=var

# ---------- MOVIE DETAILS ----------

details_frame = Frame(right_frame,bg="#121212")
details_frame.pack(pady=20)

Label(details_frame,
text="Movie Details",
font=("Arial",16,"bold"),
bg="#121212",
fg="gold").pack()

Frame(details_frame,bg="white",height=2,width=250).pack(pady=5)

details_text = Text(details_frame,height=12,width=35,bg="#121212",fg="white")
details_text.pack()

movie_details={
"Mankatha":
"""Genre : Action / Crime
Cast : Ajith Kumar
Duration : 2h 35m

Gist:
A suspended cop forms a gang
to rob IPL betting money.""",

"Good Bad Ugly":
"""Genre : Action
Cast : Ajith Kumar
Duration : 2h 20m

Gist:
A gangster rises again
after betrayal.""",

"Billa":
"""Genre : Action
Cast : Ajith Kumar
Duration : 2h 10m

Gist:
A thief replaces a
dead gangster.""",

"Vedalam":
"""Genre : Action
Cast : Ajith Kumar
Duration : 2h 25m

Gist:
A man hides his dark past
for his sister.""",

"Veeram":
"""Genre : Action / Family
Cast : Ajith Kumar
Duration : 2h 35m

Gist:
A fearless man fights
for love and honour.""",

"Anjaan":
"""Genre : Action / Crime
Cast : Suriya
Duration : 2h 45m

Gist:
A man searches for his
missing brother."""
}

def update_details(*args):
    details_text.delete("1.0",END)
    m=movie_var.get()
    if m in movie_details:
        details_text.insert(END,movie_details[m])

movie_var.trace("w",update_details)

# ---------- BOOK FUNCTION ----------

def book_ticket():

    movie = movie_var.get()
    show = show_var.get()

    seat_total=len(selected)*TICKET_PRICE

    food_total=0
    food_list=[]

    for f in food_items:
        if food_vars[f].get()==1:
            food_total+=food_items[f]
            food_list.append(f)

    total=seat_total+food_total

    receipt=Toplevel(root)
    receipt.title("Cinema Receipt")
    receipt.geometry("350x420")
    receipt.configure(bg="#121212")

    Label(receipt,
    text="CINEMA BOOKING RECEIPT",
    font=("Arial",16,"bold"),
    bg="#121212",
    fg="gold").pack(pady=10)

    Label(receipt,text="Movie : "+movie,bg="#121212",fg="white").pack()
    Label(receipt,text="Show : "+show,bg="#121212",fg="white").pack()
    Label(receipt,text="Seats : "+",".join(selected),bg="#121212",fg="white").pack()

    Label(receipt,text="Seat Price : ₹"+str(seat_total),bg="#121212",fg="white").pack()

    Label(receipt,text="Food : "+",".join(food_list),bg="#121212",fg="white").pack()
    Label(receipt,text="Food Price : ₹"+str(food_total),bg="#121212",fg="white").pack()

    Label(receipt,text="---------------------------",bg="#121212",fg="white").pack()

    Label(receipt,
    text="TOTAL : ₹"+str(total),
    font=("Arial",14,"bold"),
    bg="#121212",
    fg="lightgreen").pack(pady=10)

    Label(receipt,
    text="Enjoy your show!",
    font=("Arial",14,"bold"),
    bg="#121212",
    fg="lightgreen").pack(pady=10)

    for s in selected:
        seat_database[movie][show].append(s)

    # ---------- SAVE TO MONGODB ----------
    collection.update_one(
        {"movie": movie, "show": show},
        {"$set": {"seats": seat_database[movie][show]}},
        upsert=True
    )

    selected.clear()
    update_seat_count()
    refresh_seats()

Button(left_frame,
text="BOOK TICKET",
font=("Arial",16,"bold"),
bg="orange",
fg="black",
command=book_ticket).pack(pady=20)

root.mainloop()