from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
import os
from datetime import datetime
from werkzeug.utils import secure_filename
from ai_analysis import TradingAI

app = Flask(__name__)
trading_ai = TradingAI()
app.config['UPLOAD_FOLDER'] = 'static/screenshots'
app.config['DATABASE'] = 'database.db'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB limit

# Ensure upload folder exists
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

def get_db_connection():
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            pair TEXT NOT NULL,
            direction TEXT NOT NULL,
            entry_price REAL NOT NULL,
            stop_loss REAL NOT NULL,
            take_profit REAL NOT NULL,
            risk_percentage REAL NOT NULL,
            risk_amount REAL NOT NULL,
            position_size REAL NOT NULL,
            outcome TEXT,
            profit_loss REAL,
            date_opened DATETIME NOT NULL,
            date_closed DATETIME,
            screenshot_path TEXT,
            notes TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS analysis_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            trade_id INTEGER NOT NULL,
            mss_detected BOOLEAN,
            fvg_detected BOOLEAN,
            liquidity_sweep BOOLEAN,
            htf_bias_aligned BOOLEAN,
            setup_quality REAL,
            emotional_warning BOOLEAN,
            journal_entry TEXT,
            analysis_date DATETIME NOT NULL,
            FOREIGN KEY (trade_id) REFERENCES trades(id)
        )
    ''')
    # Add a default user for now
    cursor.execute('INSERT OR IGNORE INTO users (id, username, password, email) VALUES (1, "default_user", "password", "user@example.com")')
    conn.commit()
    conn.close()

# Initialize database on app startup
with app.app_context():
    init_db()

@app.route('/')
def index():
    return render_template('index.html')

# Trade Management
@app.route('/api/trades', methods=['POST'])
def create_trade():
    data = request.form
    user_id = 1  # Using default user for now

    pair = data.get('pair')
    direction = data.get('direction')
    entry_price = float(data.get('entry_price'))
    stop_loss = float(data.get('stop_loss'))
    take_profit = float(data.get('take_profit'))
    risk_percentage = float(data.get('risk_percentage'))
    notes = data.get('notes')

    # Enforce 1% risk rule
    if risk_percentage > 1.0:
        return jsonify({'error': 'Risk percentage cannot exceed 1%'}), 400

    # Calculate risk amount and position size (assuming a fixed capital for now)
    capital = 10000  # Example capital
    risk_amount = capital * (risk_percentage / 100)
    price_risk = abs(entry_price - stop_loss)
    if price_risk == 0:
        return jsonify({'error': 'Stop loss cannot be the same as entry price'}), 400
    position_size = risk_amount / price_risk

    # Handle screenshot upload
    screenshot_path = None
    if 'screenshot' in request.files:
        file = request.files['screenshot']
        if file.filename != '':
            filename = secure_filename(f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
            screenshot_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(screenshot_path)

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO trades (user_id, pair, direction, entry_price, stop_loss, take_profit, 
                           risk_percentage, risk_amount, position_size, date_opened, screenshot_path, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, pair, direction, entry_price, stop_loss, take_profit, 
          risk_percentage, risk_amount, position_size, datetime.now(), screenshot_path, notes))
    trade_id = cursor.lastrowid
    conn.commit()
    conn.close()

    # Automatically trigger analysis
    analyze_trade_logic(trade_id)

    return jsonify({'message': 'Trade created successfully', 'trade_id': trade_id})

@app.route('/api/trades', methods=['GET'])
def get_trades():
    conn = get_db_connection()
    query = '''
        SELECT t.*, ar.mss_detected, ar.fvg_detected, ar.liquidity_sweep, 
               ar.htf_bias_aligned, ar.setup_quality, ar.emotional_warning, ar.journal_entry
        FROM trades t
        LEFT JOIN analysis_results ar ON t.id = ar.trade_id
        ORDER BY t.date_opened DESC
    '''
    trades = conn.execute(query).fetchall()
    conn.close()
    return jsonify([dict(trade) for trade in trades])

# AI Analysis Logic
def analyze_trade_logic(trade_id):
    conn = get_db_connection()
    trade = conn.execute('SELECT * FROM trades WHERE id = ?', (trade_id,)).fetchone()
    
    if trade:
        # Run AI analysis
        analysis_results = trading_ai.analyze_trade(dict(trade), trade['screenshot_path'])
        
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO analysis_results (trade_id, mss_detected, fvg_detected, liquidity_sweep, 
                                         htf_bias_aligned, setup_quality, emotional_warning, journal_entry, analysis_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (trade_id, 
              analysis_results['mss_detected'], 
              analysis_results['fvg_detected'], 
              analysis_results['liquidity_sweep'], 
              analysis_results['htf_bias_aligned'], 
              analysis_results['setup_quality'], 
              analysis_results['emotional_warning'], 
              analysis_results['journal_entry'], 
              datetime.now()))
        conn.commit()
    conn.close()

@app.route('/api/dashboard_data', methods=['GET'])
def get_dashboard_data():
    conn = get_db_connection()
    
    # Portfolio Growth (Simplified)
    trades_query = '''
        SELECT t.profit_loss, t.date_opened, ar.setup_quality 
        FROM trades t 
        LEFT JOIN analysis_results ar ON t.id = ar.trade_id 
        ORDER BY t.date_opened
    '''
    trades = conn.execute(trades_query).fetchall()
    
    growth_data = []
    current_balance = 10000
    growth_data.append({'date': datetime.now().isoformat(), 'balance': current_balance}) # Start point
    
    for trade in trades:
        if trade['profit_loss'] is not None:
            current_balance += trade['profit_loss']
        growth_data.append({'date': trade['date_opened'], 'balance': current_balance})
    
    # Win Rate
    total_trades = conn.execute('SELECT COUNT(*) FROM trades').fetchone()[0]
    wins = conn.execute('SELECT COUNT(*) FROM trades WHERE outcome = "win"').fetchone()[0]
    win_rate = (wins / total_trades * 100) if total_trades > 0 else 0
    
    # Consistent Pairs
    pairs_performance = conn.execute('''
        SELECT pair, COUNT(*) as count, SUM(profit_loss) as total_pl 
        FROM trades 
        GROUP BY pair 
        ORDER BY total_pl DESC
    ''').fetchall()
    
    conn.close()
    
    return jsonify({
        'growth_data': growth_data,
        'win_rate': win_rate,
        'total_trades': total_trades,
        'pairs_performance': [dict(p) for p in pairs_performance]
    })

if __name__ == '__main__':
    app.run(debug=True)
