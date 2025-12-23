from flask import Flask, render_template, request
from db_config import get_db_connection

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    rank = int(request.form['rank'])
    category = request.form['category']
    gender = request.form['gender']
    iit = request.form['iit']
    branch = request.form['branch']

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT opening_rank, closing_rank
        FROM cutoffs
        WHERE iit_name=%s AND branch=%s
        AND category=%s AND gender=%s
    """, (iit, branch, category, gender))

    data = cursor.fetchone()
    cursor.close()
    conn.close()

    if data:
        opening, closing = data
        if rank <= closing:
            percentage = int(((closing - rank) / (closing - opening)) * 100)
            percentage = max(10, min(percentage, 95))
        else:
            percentage = 5
    else:
        percentage = 0

    return render_template(
        'result.html',
        percentage=percentage,
        iit=iit,
        branch=branch
    )

if __name__ == "__main__":
    app.run(debug=True)
