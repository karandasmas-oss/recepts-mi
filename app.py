# app.py - веб-сервер

from flask import Flask, render_template, request
from csp_solver import generate_full_menu

app = Flask(__name__)
app.secret_key = 'secret'

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        stock = request.form.get('stock', '').lower().split(',')
        stock = [s.strip() for s in stock if s.strip()]
        max_time = int(request.form.get('max_time', 60))
        diet = request.form.get('diet', '')
        allergies = request.form.get('allergies', '').lower().split(',')
        allergies = [a.strip() for a in allergies if a.strip() if a.strip()]
        include_dessert = request.form.get('include_dessert') == 'on'
        
        menu, shopping_list, calories = generate_full_menu(
            stock, max_time, diet, allergies, include_dessert
        )
        
        return render_template('result.html',
                             menu=menu,
                             stock=stock,
                             shopping_list=shopping_list,
                             total_calories=calories)
    
    return render_template('index.html')

if __name__ == '__main__':
    app.run()