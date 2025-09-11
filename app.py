# Krrish Gayash
# Age: 11
# Airacer Trading Corporation

from flask import Flask , render_template , request
import yfinance as yf
from flask_sqlalchemy import SQLAlchemy
import json

app = Flask(__name__)

# Configure SQLite database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///portfolio.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Define the database/model
class Investment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    company = db.Column(db.String(10))
    shares = db.Column(db.Float)
    total = db.Column(db.Float)

# Create the table(s)
with app.app_context():
    db.create_all()

@app.route('/stock_exchange',methods = ['GET','POST'])
def stock_exchange(): # Function to process data from frontend
    print("In stock")
    if request.method == "GET":
        return render_template('index.html',name="Krrish Gayash",company="AAPL",invest=10)
    if request.method == "POST":

        top_stocks = ['AAPL', 'GOOGL', 'AMZN', 'TSLA', 'MSFT']

        stock_info = {}

        for ticker in top_stocks: # Formatting company stock data and sending to frontend to put in stock info column
            stock = yf.Ticker(ticker)
            info = stock.info
            stock_info[ticker] = {
                'name': info.get('longName','N/A'),
                'price': info.get('currentPrice','N/A'),
                'market_cap': info.get('marketCap',0),
                'volume': info.get('volume','N/A'),
            }
         
        data = request.get_json()  # this turns the raw JSON into a Python dict

        # Storing user frontend data in variables

        name = data.get('name')
        company = data.get('company')
        invest = float(data.get('invest'))  # convert to float if needed
        ticker = yf.Ticker(company)
        price = ticker.info['regularMarketPrice']
        shares = invest/price
        total = shares*price    
        # r = {"name":str(name),"company":str(company),"invest":str(invest),"shares":str(shares),"total":str(total)}
        # print(investors)
        news = ticker.news
        headlines = [item['content']['title'] for item in news]

        # Adding these variables into database

        existing = Investment.query.filter_by(name=name, company=company).first()

        if existing:
            existing.total += total
            existing.shares += shares
        else:
            new_investment = Investment(name=name, company=company, shares=shares, total=total)
            db.session.add(new_investment)
    
        db.session.commit()

        all_investments = Investment.query.all()

        all_data = [
        {
            "name": row.name,
            "company": row.company,
            "shares": round(row.shares, 2),
            "total": round(row.total, 2)
        }
        for row in all_investments
    ]

    # Return both this result and the full history
    history = all_data
      


    r = {"name":str(name),"company":str(company),"invest":str(invest),"headlines":headlines,"stock_info":stock_info,"history":history} # Storing all processed data in a dictionary

    return r # Returning data to frontend for display



if __name__ == '__main__':
    app.run(debug=True)