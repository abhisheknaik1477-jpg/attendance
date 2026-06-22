import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import sqlite3
from datetime import datetime

# ---------------- DATABASE ---------------- #

conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT,
    date TEXT,
    status TEXT
)
""")

conn.commit()

# ---------------- FUNCTIONS ---------------- #

def add_student():
    name = student_name_var.get()

    if name == "":
        messagebox.showerror("Error", "Enter Student Name")
        return

    cursor.execute("INSERT INTO students(name) VALUES(?)", (name,))
    conn.commit()

    student_name_var.set("")
    load_students()

    messagebox.showinfo("Success", "Student Added Successfully")


def load_students():
    student_list.delete(*student_list.get_children())

    cursor.execute("SELECT * FROM students")
    rows = cursor.fetchall()

    for row in rows:
        student_list.insert("", tk.END, values=row)


def mark_attendance():
    selected = student_list.focus()

    if not selected:
        messagebox.showerror("Error", "Select a Student")
        return

    values = student_list.item(selected, "values")

    student_name = values[1]
    status = attendance_var.get()

    today = datetime.now().strftime("%Y-%m-%d")

    cursor.execute("""
    INSERT INTO attendance(student_name,date,status)
    VALUES(?,?,?)
    """, (student_name, today, status))

    conn.commit()

    messagebox.showinfo(
        "Success",
        f"Attendance Marked: {student_name} - {status}"
    )


def show_attendance():
    attendance_window = tk.Toplevel(root)
    attendance_window.title("Attendance Records")
    attendance_window.geometry("700x400")

    tree = ttk.Treeview(
        attendance_window,
        columns=("ID", "Name", "Date", "Status"),
        show="headings"
    )

    tree.heading("ID", text="ID")
    tree.heading("Name", text="Student Name")
    tree.heading("Date", text="Date")
    tree.heading("Status", text="Status")

    tree.pack(fill=tk.BOTH, expand=True)

    cursor.execute("SELECT * FROM attendance")
    records = cursor.fetchall()

    for record in records:
        tree.insert("", tk.END, values=record)


#---------GUI Using Tkinter----------#
root = tk.Tk()
root.title("Student Attendance Management System")
root.geometry("700x500")
root.resizable(False, False)

title = tk.Label(
    root,
    text="Student Attendance Management System",
    font=("Arial", 18, "bold")
)
title.pack(pady=10)

# Student Entry

frame1 = tk.Frame(root)
frame1.pack(pady=10)

tk.Label(frame1, text="Student Name:",
         font=("Arial", 12)).grid(row=0, column=0)

student_name_var = tk.StringVar()

entry = tk.Entry(
    frame1,
    textvariable=student_name_var,
    width=30,
    font=("Arial", 12)
)
entry.grid(row=0, column=1, padx=10)

tk.Button(
    frame1,
    text="Add Student",
    command=add_student,
    bg="lightgreen"
).grid(row=0, column=2)

# Student List

student_list = ttk.Treeview(root,columns=("ID", "Name"),show="headings",height=10)


student_list.heading("ID", text="ID")
student_list.heading("Name", text="Student Name")

student_list.column("ID", width=100)
student_list.column("Name", width=400)

student_list.pack(pady=20)

# Attendance Options

frame2 = tk.Frame(root)
frame2.pack()

attendance_var = tk.StringVar(value="Present")

tk.Radiobutton(
    frame2,
    text="Present",
    variable=attendance_var,
    value="Present"
).grid(row=0, column=0, padx=20)

tk.Radiobutton(
    frame2,
    text="Absent",
    variable=attendance_var,
    value="Absent"
).grid(row=0, column=1, padx=20)

# Buttons

button_frame = tk.Frame(root)
button_frame.pack(pady=20)

tk.Button(
    button_frame,
    text="Mark Attendance",
    command=mark_attendance,
    bg="skyblue",
    width=20
).grid(row=0, column=0, padx=10)

tk.Button(
    button_frame,
    text="View Attendance Records",
    command=show_attendance,
    bg="orange",
    width=20
).grid(row=0, column=1, padx=10)

load_students()

root.mainloop()

conn.close()
