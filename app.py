from flask import Flask, render_template
import pandas as pd
import os

app = Flask(__name__)

@app.route('/')
def show_attendance():
    csv_path = 'Attendance.csv'
    if not os.path.exists(csv_path):
        return "<h2>No attendance data yet. Run main.py first!</h2>"

    try:
        df = pd.read_csv(csv_path)
        records = df.to_dict('records')
        return render_template('attendance.html', records=records, count=len(records))
    except Exception as e:
        return f"<h2>Error reading data: {e}</h2>"

if __name__ == '__main__':
    print("Website running at: http://127.0.0.1:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)