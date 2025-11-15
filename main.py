import cv2
import numpy as np
import face_recognition
import os
import csv
from datetime import datetime
import time
import winsound
import pandas as pd
import tkinter as tk
from tkinter import messagebox

# === FUNCTION: Clear Attendance CSV ===
def clear_attendance():
    with open('Attendance.csv', 'w') as f:
        f.write("Name,Time\n")
    print("Attendance CSV cleared and ready for today!")

# === FUNCTION: Mark Attendance with Sound ===
def mark_attendance(name):
    with open('Attendance.csv', 'r') as f:
        data = f.readlines()
        nameList = [line.split(',')[0] for line in data[1:]]  # Skip header
        timeList = [line.split(',')[1].strip() for line in data[1:]]

    now = datetime.now()
    timeString = now.strftime('%Y-%m-%d %H:%M:%S')
    mark = True
    for i in range(len(nameList)):
        if nameList[i] == name:
            last_time = datetime.strptime(timeList[i], '%Y-%m-%d %H:%M:%S')
            if (now - last_time).total_seconds() < 30:  # 30 sec cooldown
                mark = False

    if mark:
        with open('Attendance.csv', 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([name, timeString])
        print(f"ATTENDANCE: {name} at {timeString}")
        # Play sound (1000 Hz, 500 ms)
        winsound.Beep(1000, 500)

# === FUNCTION: Export CSV to Excel & Auto-Open ===
def export_to_excel():
    try:
        # Check if CSV has data (more than just header)
        with open('Attendance.csv', 'r') as f:
            data = f.readlines()
            if len(data) <= 1:  # Only header
                print("No attendance data to export to Excel.")
                return

        # Read CSV and export to Excel
        df = pd.read_csv('Attendance.csv')
        df.to_excel('Attendance.xlsx', index=False, engine='openpyxl')
        print("Successfully exported to Attendance.xlsx")
        messagebox.showinfo("Success", "Attendance exported to Attendance.xlsx!")

        # === AUTO-OPEN EXCEL ===
        if os.path.exists('Attendance.xlsx'):
            os.startfile('Attendance.xlsx')  # Opens in Excel (Windows)
            print("Attendance.xlsx opened in Excel!")
        else:
            print("Error: Attendance.xlsx not found!")

    except Exception as e:
        print(f"Error exporting to Excel: {e}")
        messagebox.showerror("Error", f"Failed to export Excel: {e}")

# === FUNCTION: Find Face Encodings ===
def find_encodings(images):
    encodeList = []
    for img in images:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        encode = face_recognition.face_encodings(img)[0]
        encodeList.append(encode)
    return encodeList

# === GUI for Control ===
class AttendanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Biometric Attendance System")
        self.root.geometry("400x300")
        self.running = False

        # Title
        tk.Label(root, text="Biometric Attendance", font=("Arial", 16, "bold")).pack(pady=20)

        # Buttons
        tk.Button(root, text="Start Attendance", width=20, height=2, bg="green", fg="white",
                  command=self.start_attendance).pack(pady=10)
        tk.Button(root, text="Clear CSV", width=20, height=2, bg="orange", fg="white",
                  command=self.clear_csv).pack(pady=5)
        tk.Button(root, text="Export & Open Excel", width=20, height=2, bg="blue", fg="white",
                  command=export_to_excel).pack(pady=5)
        tk.Button(root, text="Exit", width=20, height=2, bg="red", fg="white",
                  command=self.exit_app).pack(pady=10)

    def start_attendance(self):
        if not self.running:
            self.running = True
            print("Starting attendance...")
            self.run_face_recognition()

    def clear_csv(self):
        clear_attendance()
        messagebox.showinfo("Success", "Attendance CSV cleared!")

    def exit_app(self):
        self.running = False
        self.root.quit()

    def run_face_recognition(self):
        # Load known faces
        path = 'TrainingImages'
        images = []
        classNames = []
        myList = os.listdir(path)
        print("Loading known faces:", myList)
        for cl in myList:
            curImg = cv2.imread(f'{path}/{cl}')
            images.append(curImg)
            classNames.append(os.path.splitext(cl)[0])
        print("Found:", classNames)

        # Encode faces
        encodeListKnown = find_encodings(images)
        print("Encoding Complete")

        # Clear CSV at start
        clear_attendance()

        # Start webcam
        cap = cv2.VideoCapture(0)
        start_time = time.time()
        print("Starting webcam... (Auto-stops in 30 seconds)")

        while self.running:
            success, img = cap.read()
            if not success:
                print("Camera failed!")
                break

            # Resize for speed
            imgS = cv2.resize(img, (0, 0), None, 0.25, 0.25)
            imgS = cv2.cvtColor(imgS, cv2.COLOR_BGR2RGB)

            # Find faces
            facesCurFrame = face_recognition.face_locations(imgS)
            encodesCurFrame = face_recognition.face_encodings(imgS, facesCurFrame)

            for encodeFace, faceLoc in zip(encodesCurFrame, facesCurFrame):
                matches = face_recognition.compare_faces(encodeListKnown, encodeFace)
                faceDis = face_recognition.face_distance(encodeListKnown, encodeFace)
                matchIndex = np.argmin(faceDis)

                if matches[matchIndex]:
                    name = classNames[matchIndex].upper()
                    y1, x2, y2, x1 = [i*4 for i in faceLoc]
                    cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    cv2.rectangle(img, (x1, y2-35), (x2, y2), (0, 255, 0), cv2.FILLED)
                    cv2.putText(img, name, (x1+6, y2-6), cv2.FONT_HERSHEY_COMPLEX, 1, (255, 255, 255), 2)
                    mark_attendance(name)

            cv2.imshow('Biometric Attendance System', img)
            cv2.waitKey(1)

            # Auto-stop after 30 seconds
            if time.time() - start_time > 30:
                print("30 seconds over. Auto-stopping...")
                break

        cap.release()
        cv2.destroyAllWindows()
        export_to_excel()  # Auto-export + open Excel
        print("Program finished!")
        self.running = False

# === Main Program ===
if __name__ == "__main__":
    root = tk.Tk()
    app = AttendanceApp(root)
    root.mainloop()