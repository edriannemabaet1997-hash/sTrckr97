import streamlit as st
from streamlit_option_menu import option_menu
import sqlite3
import pandas as pd
import streamlit.components.v1 as components
import plotly.express as px
import plotly.graph_objects as go

# --- 1. Page Configuration ---
st.set_page_config(page_title="SharpBet Analytics", page_icon="📈", layout="wide", initial_sidebar_state="expanded")

# --- 2. Custom Premium Dark Theme & Card CSS ---
st.markdown("""
<style>
    /* Main Background & Text */
    .stApp { background-color: #0B0E14; color: #E0E6ED; font-family: 'Inter', sans-serif; }
    [data-testid="stSidebar"] { background-color: #151A22 !important; border-right: 1px solid #2A3241; }
    h1, h2, h3 { color: #FFFFFF !important; font-weight: 600 !important; }
    
    /* Metric Cards */
    [data-testid="stMetric"] {
        background-color: #151A22; padding: 20px; border-radius: 12px;
        border: 1px solid #2A3241; box-shadow: 0 4px 10px rgba(0,0,0,0.4);
    }
    [data-testid="stMetricValue"] { color: #FFFFFF !important; font-size: 28px !important; font-weight: 700 !important; }
    
    /* Inputs */
    .stTextInput>div>div>input, .stSelectbox>div>div>div, .stNumberInput>div>div>input, .stSlider>div>div>div {
        background-color: #1E2532 !important; color: #FFFFFF !important;
        border-radius: 8px !important; border: 1px solid #2A3241 !important;
    }
    .stTextInput>div>div>input:focus, .stSelectbox>div>div>div:focus {
        border-color: #1E88E5 !important; box-shadow: 0 0 0 1px #1E88E5 !important;
    }
    
    /* Primary Buttons */
    .stButton>button {
        background-color: #1E88E5 !important; color: #FFFFFF !important;
        border-radius: 8px !important; border: none !important;
        box-shadow: 0 4px 6px rgba(30, 136, 229, 0.2) !important; font-weight: 600 !important;
        padding: 10px 24px !important; transition: all 0.2s ease;
    }
    .stButton>button:hover {
        background-color: #1565C0 !important; box-shadow: 0 6px 8px rgba(30, 136, 229, 0.3) !important;
        transform: translateY(-1px);
    }
    
    /* Dataframes */
    [data-testid="stDataFrame"] {
        background-color: #151A22; border-radius: 12px; padding: 10px;
        border: 1px solid #2A3241; box-shadow: 0 4px 6px rgba(0,0,0,0.2);
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] { background-color: transparent; border-bottom: 2px solid #2A3241; }
    .stTabs [data-baseweb="tab"] { color: #8B949E !important; font-weight: 600; }
    .stTabs [aria-selected="true"] { color: #1E88E5 !important; border-bottom-color: #1E88E5 !important; }
    
    /* Expanders */
    .streamlit-expanderHeader {
        background-color: #151A22 !important; border-radius: 8px !important;
        border: 1px solid #2A3241 !important; color: #FFFFFF !important; font-weight: 600 !important;
    }
    
    /* === BETTING CARDS & BET SLIP CSS === */
    .bet-card {
        background-color: #151A22; border: 1px solid #2A3241; border-radius: 12px;
        padding: 18px; margin-bottom: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
    }
    .bet-card:hover { transform: translateY(-4px); box-shadow: 0 10px 20px rgba(0,0,0,0.4); border-color: #1E88E5; }
    .card-badge { padding: 4px 10px; border-radius: 6px; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px; }
    .badge-pending { background-color: rgba(255, 193, 7, 0.15); color: #FFC107; border: 1px solid rgba(255, 193, 7, 0.3); }
    .badge-won { background-color: rgba(76, 175, 80, 0.15); color: #4CAF50; border: 1px solid rgba(76, 175, 80, 0.3); }
    .badge-lost { background-color: rgba(244, 67, 54, 0.15); color: #F44336; border: 1px solid rgba(244, 67, 54, 0.3); }
    
    /* Bet Slip Styling */
    .bet-slip-container {
        background-color: #151A22; border: 2px dashed #2A3241; border-radius: 16px;
        padding: 20px; box-shadow: 0 8px 24px rgba(0,0,0,0.5); position: sticky; top: 20px;
    }
    .slip-leg-row {
        padding: 10px 0; border-bottom: 1px solid #2A3241;
    }
    .slip-badge {
        font-size: 10px; padding: 2px 6px; border-radius: 4px; font-weight: 700; text-transform: uppercase;
    }
    .slip-complete { background-color: rgba(76, 175, 80, 0.15); color: #4CAF50; }
    .slip-incomplete { background-color: rgba(244, 67, 54, 0.15); color: #F44336; }
    
    hr { border-color: #2A3241 !important; }
</style>
""", unsafe_allow_html=True)

# --- TEAM DATA DICTIONARIES ---
NBA_TEAMS = ["Atlanta Hawks", "Boston Celtics", "Brooklyn Nets", "Charlotte Hornets", "Chicago Bulls", "Cleveland Cavaliers", "Dallas Mavericks", "Denver Nuggets", "Detroit Pistons", "Golden State Warriors", "Houston Rockets", "Indiana Pacers", "LA Clippers", "Los Angeles Lakers", "Memphis Grizzlies", "Miami Heat", "Milwaukee Bucks", "Minnesota Timberwolves", "New Orleans Pelicans", "New York Knicks", "Oklahoma City Thunder", "Orlando Magic", "Philadelphia 76ers", "Phoenix Suns", "Portland Trail Blazers", "Sacramento Kings", "San Antonio Spurs", "Toronto Raptors", "Utah Jazz", "Washington Wizards"]
WNBA_TEAMS = ["Atlanta Dream", "Chicago Sky", "Connecticut Sun", "Dallas Wings", "Golden State Valkyries", "Indiana Fever", "Las Vegas Aces", "Los Angeles Sparks", "Minnesota Lynx", "New York Liberty", "Phoenix Mercury", "Portland Fire", "Seattle Storm", "Toronto Tempo", "Washington Mystics"]
MLB_TEAMS = ["Arizona Diamondbacks", "Atlanta Braves", "Baltimore Orioles", "Boston Red Sox", "Chicago Cubs", "Chicago White Sox", "Cincinnati Reds", "Cleveland Guardians", "Colorado Rockies", "Detroit Tigers", "Houston Astros", "Kansas City Royals", "Los Angeles Angels", "Los Angeles Dodgers", "Miami Marlins", "Milwaukee Brewers", "Minnesota Twins", "New York Mets", "New York Yankees", "Oakland Athletics", "Philadelphia Phillies", "Pittsburgh Pirates", "San Diego Padres", "San Francisco Giants", "Seattle Mariners", "St. Louis Cardinals", "Tampa Bay Rays", "Texas Rangers", "Toronto Blue Jays", "Washington Nationals"]

# --- 3. Database Initialization ---
def init_db():
    with sqlite3.connect("bet_tracker.db") as conn:
        cursor = conn.cursor()
        
        cursor.execute("CREATE TABLE IF NOT EXISTS wallet (id INTEGER PRIMARY KEY, budget REAL, winnings REAL, total_deposits REAL DEFAULT 0.0)")
        cursor.execute("PRAGMA table_info(wallet)")
        wallet_cols = [col[1] for col in cursor.fetchall()]
        if 'total_deposits' not in wallet_cols:
            cursor.execute("ALTER TABLE wallet ADD COLUMN total_deposits REAL DEFAULT 0.0")
            cursor.execute("UPDATE wallet SET total_deposits = budget - winnings WHERE total_deposits = 0.0 OR total_deposits IS NULL")
            
        cursor.execute("SELECT COUNT(*) FROM wallet")
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO wallet (budget, winnings, total_deposits) VALUES (0.0, 0.0, 0.0)")

        for table in ["nba_bets", "wnba_bets", "mlb_bets"]:
            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {table} (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, player TEXT, team TEXT, bet_type TEXT, 
                    line REAL, odds REAL, stake REAL, notes TEXT, status TEXT DEFAULT 'Pending', created_at TIMESTAMP
                )
            """)
            cursor.execute(f"PRAGMA table_info({table})")
            columns = [col[1] for col in cursor.fetchall()]
            if 'created_at' not in columns:
                cursor.execute(f"ALTER TABLE {table} ADD COLUMN created_at TIMESTAMP")
                cursor.execute(f"UPDATE {table} SET created_at = CURRENT_TIMESTAMP WHERE created_at IS NULL")
            
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS parlay_bets (
                id INTEGER PRIMARY KEY AUTOINCREMENT, sport TEXT, num_legs INTEGER, details TEXT, 
                total_odds REAL, stake REAL, status TEXT DEFAULT 'Pending', created_at TIMESTAMP
            )
        """)
        cursor.execute("PRAGMA table_info(parlay_bets)")
        if 'created_at' not in [col[1] for col in cursor.fetchall()]:
            cursor.execute("ALTER TABLE parlay_bets ADD COLUMN created_at TIMESTAMP")
            cursor.execute("UPDATE parlay_bets SET created_at = CURRENT_TIMESTAMP WHERE created_at IS NULL")
            
        conn.commit()

init_db()

# --- 4. CORE ENGINE & HELPERS ---
def calculate_payout(stake, odds):
    if odds is None or odds == 0: return stake, 0.0
    profit = stake * (odds / 100.0) if odds > 0 else stake / (abs(odds) / 100.0)
    return round(stake + profit, 2), round(profit, 2)

def process_grade_change(table_name, bet_id, old_status, new_status, stake, odds):
    if old_status == new_status: return
    payout, profit = calculate_payout(stake, odds)
    
    with sqlite3.connect("bet_tracker.db") as conn:
        cursor = conn.cursor()
        cursor.execute(f"UPDATE {table_name} SET status=? WHERE id=?", (new_status, bet_id))
        
        # Revert the old effect from the wallet
        if old_status == 'Won':
            cursor.execute("UPDATE wallet SET budget = budget - ?, winnings = winnings - ? WHERE id = 1", (payout, profit))
        
        # Apply the new effect to the wallet
        if new_status == 'Won':
            cursor.execute("UPDATE wallet SET budget = budget + ?, winnings = winnings + ? WHERE id = 1", (payout, profit))
        conn.commit()

def display_bet_grid(df, show_management=True):
    if df.empty:
        st.info("No records found.")
        return
        
    cols = st.columns(3)
    for i, (_, row) in enumerate(df.iterrows()):
        with cols[i % 3]:
            status_lower = str(row['status']).lower()
            sport = row.get('sport', 'Unknown')
            bet_type = row.get('bet_type', 'N/A')
            player = row.get('player', 'Unknown Entity')
            team = row.get('team', '')
            team_str = 'Parlay / No Team' if pd.isna(team) or team == 'N/A' else team
            stake = float(row.get('stake', 0.0))
            odds = row.get('odds', 0)
            line = row.get('line', 'N/A')
            line_str = 'N/A' if pd.isna(line) else str(line)
            notes = row.get('notes', '')
            notes_str = '' if pd.isna(notes) else str(notes)
            
            # --- FIXED HTML STRING BLOCK ---
            # We wrap it neatly and ensure no hidden control characters break the parsing engine
            html_card = f"""
            <div class="bet-card">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                    <span style="font-size: 11px; color: #8B949E; text-transform: uppercase; font-weight: 700; letter-spacing: 0.5px;">{sport} • {bet_type}</span>
                    <span class="card-badge badge-{status_lower}">{row['status']}</span>
                </div>
                <div style="font-size: 18px; font-weight: 700; color: #FFFFFF; margin-bottom: 4px; line-height: 1.2;">{player}</div>
                <div style="font-size: 13px; color: #8B949E; margin-bottom: 16px;">{team_str}</div>
                
                <div style="display: flex; justify-content: space-between; border-top: 1px solid #2A3241; padding-top: 12px; margin-bottom: 12px;">
                    <div>
                        <div style="font-size: 11px; color: #8B949E; text-transform: uppercase; margin-bottom: 2px;">Stake</div>
                        <div style="font-size: 15px; color: #FFFFFF; font-weight: 600;">${stake:,.2f}</div>
                    </div>
                    <div>
                        <div style="font-size: 11px; color: #8B949E; text-transform: uppercase; margin-bottom: 2px;">Odds</div>
                        <div style="font-size: 15px; color: #FFFFFF; font-weight: 600;">{odds}</div>
                    </div>
                    <div>
                        <div style="font-size: 11px; color: #8B949E; text-transform: uppercase; margin-bottom: 2px;">Line</div>
                        <div style="font-size: 15px; color: #FFFFFF; font-weight: 600;">{line_str}</div>
                    </div>
                </div>
                <div style="font-size: 12px; color: #8B949E; font-style: italic; min-height: 18px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="{notes_str}">{notes_str}</div>
            </div>
            """
            
            # Use st.html directly (Available in Streamlit 1.30.0+) 
            # Or use a container fallback to force clean DOM insertion
            st.html(html_card)
            
            if show_management:
                with st.expander("⚙️ Manage Order"):
                    new_status = st.selectbox(
                        "Change Status", 
                        ["Pending", "Won", "Lost"], 
                        index=["Pending", "Won", "Lost"].index(row['status']), 
                        key=f"status_{row['table_name']}_{row['id']}"
                    )
                    if st.button("Save Updates", key=f"btn_{row['table_name']}_{row['id']}", use_container_width=True):
                        if row.get('table_name'):
                            process_grade_change(row['table_name'], row['id'], row['status'], new_status, stake, odds)
                            st.rerun()
                        else:
                            st.error("Error: Database link severed.")
def render_analytics_ledger(df, sport_name):
    if df.empty:
        st.info(f"No {sport_name} wagers on file.")
        return
        
    t_pend, t_won, t_lost = st.tabs([f"🟡 Pending ({len(df[df['status']=='Pending'])})", f"🟢 Won ({len(df[df['status']=='Won'])})", f"🔴 Lost ({len(df[df['status']=='Lost'])})"])
    with t_pend: display_bet_grid(df[df['status'] == 'Pending'])
    with t_won: display_bet_grid(df[df['status'] == 'Won'])
    with t_lost: display_bet_grid(df[df['status'] == 'Lost'])

def render_sport_statistics(sport_name, df, odds_col='odds'):
    if df.empty:
        st.info(f"No bets recorded yet for {sport_name}.")
        return

    total_bets, wins, losses, pending = len(df), len(df[df['status'] == 'Won']), len(df[df['status'] == 'Lost']), len(df[df['status'] == 'Pending'])
    resolved = wins + losses
    win_rate = (wins / resolved * 100) if resolved > 0 else 0.0
    total_risked = df['stake'].sum()
    avg_stake = df['stake'].mean() if total_bets > 0 else 0.0
    
    df_odds = pd.to_numeric(df[odds_col], errors='coerce')
    avg_odds = df_odds.mean() if not df_odds.isna().all() else 0.0

    def get_pl(row):
        if row['status'] == 'Won':
            try:
                _, profit = calculate_payout(float(row['stake']) if pd.notna(row['stake']) else 0.0, float(row[odds_col]) if pd.notna(row[odds_col]) else 0.0)
                return profit
            except: return 0.0
        elif row['status'] == 'Lost': return -float(row['stake']) if pd.notna(row['stake']) else 0.0
        return 0.0

    df['pnl'] = df.apply(get_pl, axis=1)
    total_pnl = df['pnl'].sum()
    resolved_risked = df[df['status'] != 'Pending']['stake'].sum()
    roi = (total_pnl / resolved_risked * 100) if resolved_risked > 0 else 0.0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Bets", total_bets)
    col2.metric("Wins - Losses (Pending)", f"{wins} - {losses} ({pending})")
    col3.metric("Win Rate", f"{win_rate:.1f}%")
    col4.metric("ROI", f"{roi:.1f}%")

    st.divider()

    col5, col6, col7, col8 = st.columns(4)
    col5.metric("Total Risked", f"${total_risked:,.2f}")
    col6.metric("Total Profit / Loss", f"${total_pnl:,.2f}", delta=f"${total_pnl:,.2f}", delta_color="normal")
    col7.metric("Average Stake", f"${avg_stake:,.2f}")
    col8.metric("Average Odds", f"{avg_odds:+.0f}" if avg_odds > 0 else f"{avg_odds:.0f}")

def calculate_player_rankings(df, odds_col='odds'):
    if df.empty: return pd.DataFrame()
    def get_pl(row):
        if row['status'] == 'Won':
            try:
                _, profit = calculate_payout(float(row['stake']), float(row[odds_col]))
                return profit
            except: return 0.0
        elif row['status'] == 'Lost': return -float(row['stake'])
        return 0.0
    df['pnl'] = df.apply(get_pl, axis=1)
    grouped = df.groupby('player').agg(Total_Bets=('id', 'count'), Wins=('status', lambda x: (x == 'Won').sum()), Losses=('status', lambda x: (x == 'Lost').sum()), Avg_Stake=('stake', 'mean'), Total_PnL=('pnl', 'sum')).reset_index()
    grouped['Resolved'] = grouped['Wins'] + grouped['Losses']
    grouped['Win_Rate'] = (grouped['Wins'] / grouped['Resolved'] * 100).fillna(0)
    return grouped[['player', 'Total_Bets', 'Wins', 'Losses', 'Win_Rate', 'Avg_Stake', 'Total_PnL']]

# Helper to automatically compute parlay math from individual American odds
def calculate_combined_american_odds(odds_list):
    if not odds_list: return 100
    decimal_multiplier = 1.0
    for odds in odds_list:
        if odds == 0: continue
        if odds > 0: decimal_multiplier *= ((odds / 100.0) + 1.0)
        else: decimal_multiplier *= ((100.0 / abs(odds)) + 1.0)
    
    if decimal_multiplier >= 2.0: return round((decimal_multiplier - 1.0) * 100)
    else: return round(-100 / (decimal_multiplier - 1.0))

# --- 5. Sidebar Navigation ---
with st.sidebar:
    st.markdown("<h2 style='text-align: center; color: #FFFFFF;'>⚡ SharpBet</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #8B949E; margin-top:-15px;'>Professional Tracker</p>", unsafe_allow_html=True)
    st.divider()
    
    selected = option_menu(
        menu_title=None,
        options=["Dashboard", "Search", "NBA", "WNBA", "MLB", "Bucket to Bucks", "Parlays", "Wallet", "Analytics", "Statistics", "Player Rankings", "Player Analytics", "Visualizations"],
        icons=["house-door", "search", "basketball", "dribbble", "diamond", "bucket", "receipt-cutoff", "wallet2", "bar-chart-line", "percent", "trophy", "person-vcard", "graph-up-arrow"],
        menu_icon="cast", default_index=0,
        styles={
            "container": {"padding": "0!important", "background-color": "transparent"},
            "icon": {"color": "#8B949E", "font-size": "16px"}, 
            "nav-link": {"font-size": "15px", "text-align": "left", "margin":"5px 0", "color": "#E0E6ED", "border-radius": "8px"},
            "nav-link-selected": {"background-color": "#1E88E5", "color": "#FFFFFF", "font-weight": "600"},
        }
    )

# --- 6. Data Pipeline Engine ---
with sqlite3.connect("bet_tracker.db") as conn:
    df_nba = pd.read_sql_query("SELECT id, player, team, bet_type, line, odds, stake, notes, status, created_at, 'NBA' as sport, 'nba_bets' as table_name FROM nba_bets", conn)
    df_wnba = pd.read_sql_query("SELECT id, player, team, bet_type, line, odds, stake, notes, status, created_at, 'WNBA' as sport, 'wnba_bets' as table_name FROM wnba_bets", conn)
    df_mlb = pd.read_sql_query("SELECT id, player, team, bet_type, line, odds, stake, notes, status, created_at, 'MLB' as sport, 'mlb_bets' as table_name FROM mlb_bets", conn)
    df_parlays = pd.read_sql_query("SELECT id, details as player, 'N/A' as team, 'Parlay' as bet_type, NULL as line, total_odds as odds, stake, '' as notes, status, created_at, sport, 'parlay_bets' as table_name FROM parlay_bets", conn)
    wallet_df = pd.read_sql_query("SELECT budget, winnings, total_deposits FROM wallet WHERE id=1", conn)

dfs_all = [df for df in [df_nba, df_wnba, df_mlb, df_parlays] if not df.empty]
master_df = pd.concat(dfs_all, ignore_index=True) if dfs_all else pd.DataFrame(columns=['id', 'player', 'team', 'bet_type', 'line', 'odds', 'stake', 'notes', 'status', 'created_at', 'sport', 'table_name'])

# --- 7. Page Routing ---

if selected == "Dashboard":
    st.title("🏠 Executive Dashboard")
    
    budget = wallet_df.iloc[0]['budget'] if not wallet_df.empty else 0.0
    total_risked = master_df['stake'].sum() if not master_df.empty else 0.0
    pending_count = len(master_df[master_df['status'] == 'Pending']) if not master_df.empty else 0
    won_count = len(master_df[master_df['status'] == 'Won']) if not master_df.empty else 0
    lost_count = len(master_df[master_df['status'] == 'Lost']) if not master_df.empty else 0
    
    resolved_count = won_count + lost_count
    win_rate = (won_count / resolved_count * 100) if resolved_count > 0 else 0.0

    def get_actual_pl(row):
        if row['status'] == 'Won':
            try: return calculate_payout(float(row['stake']), float(row['odds']))[1]
            except: return 0.0
        elif row['status'] == 'Lost': return -float(row['stake'])
        return 0.0

    if not master_df.empty:
        master_df['pnl'] = master_df.apply(get_actual_pl, axis=1)
        net_pnl = master_df['pnl'].sum()
        resolved_risked = master_df[master_df['status'] != 'Pending']['stake'].sum()
        roi = (net_pnl / resolved_risked * 100) if resolved_risked > 0 else 0.0
    else:
        net_pnl, roi = 0.0, 0.0

    st.markdown("### Portfolio Metrics")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Available Liquidity", f"${budget:,.2f}")
    m2.metric("Net Profit / Loss", f"${net_pnl:,.2f}", delta=f"${net_pnl:,.2f}", delta_color="normal") 
    m3.metric("Win Rate", f"{win_rate:.1f}%")
    m4.metric("ROI", f"{roi:.1f}%")

    st.divider()
    st.markdown("### Action Summary")
    m5, m6, m7, m8 = st.columns(4)
    m5.metric("Total Risked Amount", f"${total_risked:,.2f}")
    m6.metric("🟢 Won Bets", won_count)
    m7.metric("🔴 Lost Bets", lost_count)
    m8.metric("🟡 Pending Bets", pending_count)

    st.divider()
    col_left, col_right = st.columns([1.5, 1])

    with col_left:
        st.markdown("### 🕒 Recent Activity")
        if not master_df.empty:
            recent_bets = master_df.sort_values(by='created_at', ascending=False).head(5)
            for _, row in recent_bets.iterrows():
                status_color = "#4CAF50" if row['status'] == 'Won' else ("#F44336" if row['status'] == 'Lost' else "#FFC107")
                status_bg = "rgba(76, 175, 80, 0.1)" if row['status'] == 'Won' else ("rgba(244, 67, 54, 0.1)" if row['status'] == 'Lost' else "rgba(255, 193, 7, 0.1)")
                
                st.markdown(f"""
                <div style="background-color: {status_bg}; border: 1px solid #2A3241; border-left: 5px solid {status_color}; padding: 15px; margin-bottom: 12px; border-radius: 8px; display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <p style="margin: 0; font-size: 13px; color: #8B949E; text-transform: uppercase; letter-spacing: 1px;"><strong>{row['sport']}</strong> &bull; {row['bet_type']}</p>
                        <p style="margin: 4px 0 0 0; font-size: 17px; color: #FFFFFF;"><strong>{row['player']}</strong> {f"<span style='color: #8B949E; font-size: 14px;'>({row['team']})</span>" if row['team'] != 'N/A' else ""}</p>
                    </div>
                    <div style="text-align: right;">
                        <p style="margin: 0; font-size: 15px; color: #FFFFFF;">${row['stake']} &bull; {row['odds']}</p>
                        <p style="margin: 4px 0 0 0; font-size: 13px; color: {status_color}; font-weight: 700; text-transform: uppercase;">{row['status']}</p>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No bets placed yet. Your recent activity will appear here!")

    with col_right:
        st.markdown("### 🏆 Breakdown by Sport")
        if not master_df.empty:
            sport_stats = master_df.groupby('sport').agg(Total_Bets=('id', 'count'), Risked=('stake', 'sum'), Net_PnL=('pnl', 'sum')).reset_index()
            sport_stats['Risked'] = sport_stats['Risked'].apply(lambda x: f"${x:,.2f}")
            sport_stats['Net_PnL'] = sport_stats['Net_PnL'].apply(lambda x: f"${x:,.2f}")
            sport_stats.rename(columns={"sport": "Sport", "Total_Bets": "Bets", "Net_PnL": "Net P/L"}, inplace=True)
            st.dataframe(sport_stats, hide_index=True, use_container_width=True)

elif selected == "Search":
    st.title("🔍 Global Search")
    st.write("Instantly search and filter across all your bets in real-time. Manage outcomes directly from the results.")

    col1, col2, col3 = st.columns([2, 1, 1])
    with col1: search_query = st.text_input("Search Query", placeholder="Player, Team, Sport...").lower()
    with col2: sport_filter = st.selectbox("Sport Filter", ["All", "NBA", "WNBA", "MLB", "Parlays"])
    with col3: status_filter = st.selectbox("Status Filter", ["All", "Pending", "Won", "Lost"])

    if not master_df.empty:
        filtered_df = master_df.copy()
        
        if search_query:
            mask = (
                filtered_df['player'].fillna('').astype(str).str.lower().str.contains(search_query) |
                filtered_df['team'].fillna('').astype(str).str.lower().str.contains(search_query) |
                filtered_df['sport'].fillna('').astype(str).str.lower().str.contains(search_query) |
                filtered_df['bet_type'].fillna('').astype(str).str.lower().str.contains(search_query)
            )
            filtered_df = filtered_df[mask]

        if sport_filter != "All":
            if sport_filter == "Parlays": filtered_df = filtered_df[filtered_df['table_name'] == 'parlay_bets']
            else: filtered_df = filtered_df[(filtered_df['sport'] == sport_filter) & (filtered_df['table_name'] != 'parlay_bets')]
        
        if status_filter != "All":
            filtered_df = filtered_df[filtered_df['status'] == status_filter]

        st.markdown(f"<p style='color:#8B949E;'><strong>Found {len(filtered_df)} result(s)</strong></p>", unsafe_allow_html=True)
        if not filtered_df.empty:
            filtered_df = filtered_df.sort_values(by='created_at', ascending=False)
            display_bet_grid(filtered_df)
        else:
            st.info("No matching bets found.")
    else:
        st.info("No bets recorded yet. Start placing bets to use the search functionality!")

elif selected in ["NBA", "WNBA", "MLB"]:
    st.title(f"{'🏀' if selected in ['NBA', 'WNBA'] else '⚾'} {selected} Tracker")
    st.markdown(f"<p style='color:#8B949E;'>Place a new {selected} bet and deduct the stake directly from your bankroll.</p>", unsafe_allow_html=True)
    
    url = "https://www.baseball-reference.com/" if selected == "MLB" else ("https://www.basketball-reference.com/wnba/" if selected == "WNBA" else "https://www.basketball-reference.com/")
    with st.expander(f"📊 View {selected} Stats Database"): components.iframe(url, height=500, scrolling=True)
    st.divider()

    teams = NBA_TEAMS if selected == "NBA" else (WNBA_TEAMS if selected == "WNBA" else MLB_TEAMS)
    m_types = ["Points", "Rebounds", "Assists", "Threes", "Pts+Reb+Ast"] if selected == "NBA" else (["Points", "Rebounds", "Assists", "Threes Made"] if selected == "WNBA" else ["Hits", "Home Runs", "Strikeouts (Pitcher)"])
    
    col1, col2 = st.columns(2)
    with col1:
        selected_team = st.selectbox("Select Team", teams)
        selected_player = st.text_input("Player Name", placeholder="e.g., LEBRON JAMES").upper()
        bet_type = st.selectbox("Market Type", m_types)
    with col2:
        if selected == "NBA": lines = [f"Over {x}.5" for x in range(7, 40)] if bet_type == "Points" else [f"Over {x}.5" for x in range(2, 20)]
        elif selected == "WNBA": lines = [f"Over {x}.5" for x in range(2, 35)] if bet_type in ["Points", "Rebounds", "Assists"] else [f"Over {x}.5" for x in range(0, 10)]
        else: lines = [f"Over {x}.5" for x in range(2, 12)] if bet_type == "Strikeouts (Pitcher)" else [f"Over 0.5", "Over 1.5", "Over 2.5", "Over 3.5"]
        selected_line = st.selectbox("Line Options", lines)
        odds = st.number_input("American Odds", value=-110, step=10)
        stake = st.number_input("Stake Amount ($)", min_value=0.0, step=10.0)
    
    notes = st.text_input("Investment Thesis / Notes", placeholder="Why is this a good edge?")

    if st.button("Submit Order", use_container_width=True):
        if not selected_player: st.error("Please enter a Player name.")
        else:
            line_number = float(selected_line.replace("Over ", ""))
            table = f"{selected.lower()}_bets"
            with sqlite3.connect("bet_tracker.db") as conn:
                cursor = conn.cursor()
                cursor.execute(f"INSERT INTO {table} (player, team, bet_type, line, odds, stake, notes, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)", (selected_player, selected_team, bet_type, line_number, odds, stake, notes))
                cursor.execute("UPDATE wallet SET budget = budget - ? WHERE id = 1", (stake,))
                conn.commit()
            st.success(f"✅ Executed: Pending Order saved for {selected_player}. Bankroll updated.")

elif selected == "Bucket to Bucks":
    st.title("🪣 Bucket to Bucks Platform")
    st.markdown("<p style='color:#8B949E;'>Direct embedded access to your external resources.</p>", unsafe_allow_html=True)
    components.iframe("https://bucketstobucks.com/", height=800, scrolling=True)

elif selected == "Parlays":
    st.title("🎫 Modern Sportsbook Parlay Builder")
    st.markdown("<p style='color:#8B949E;'>Build a custom multi-leg ticket with custom markets. Your True Slip calculations apply automatically.</p>", unsafe_allow_html=True)
    
    # Configuration setup for dropdown maps
    sport_market_map = {
        "NBA": ["Points", "Rebounds", "Assists", "Threes", "Pts+Reb+Ast"],
        "WNBA": ["Points", "Rebounds", "Assists", "Threes Made"],
        "MLB": ["Hits", "Home Runs", "Strikeouts (Pitcher)"]
    }
    sport_team_map = {"NBA": NBA_TEAMS, "WNBA": WNBA_TEAMS, "MLB": MLB_TEAMS}

    # Ticket Layout Columns (Left: Builder Cards, Right: Persistent Bet Slip)
    col_builder, col_slip = st.columns([1.8, 1.2])

    with col_builder:
        st.markdown("### 🛠️ Step 1: Ticket Configuration")
        num_legs = st.selectbox("Select Ticket Leg Count", [3, 4, 5, 6], index=0)
        
        st.markdown("### 🏃‍♂️ Step 2: Configure Selections")
        legs_data = []
        
        # Iteratively generate clean cards for every leg inside the scope
        for i in range(num_legs):
            with st.container(border=True):
                st.markdown(f"##### 🎯 Leg #{i+1} Selection")
                
                c1, c2, c3 = st.columns(3)
                with c1: 
                    l_sport = st.selectbox(f"Sport", ["NBA", "WNBA", "MLB"], key=f"p_sport_{i}")
                with c2: 
                    l_team = st.selectbox(f"Team Base", sport_team_map[l_sport], key=f"p_team_{i}")
                with c3: 
                    l_player = st.text_input(f"Player Target", key=f"p_player_{i}", placeholder="e.g., LUKA DONCIC").upper().strip()
                
                c4, c5, c6 = st.columns(3)
                with c4: 
                    l_market = st.selectbox(f"Market Metric", sport_market_map[l_sport], key=f"p_market_{i}")
                with c5: 
                    l_line = st.text_input(f"Target Line Value", key=f"p_line_{i}", placeholder="e.g., O 27.5")
                with c6: 
                    l_odds = st.number_input(f"American Odds Value", value=-110, step=10, key=f"p_odds_{i}")
                
                l_notes = st.text_input(f"Thesis Note (Optional)", key=f"p_notes_{i}", placeholder="Structural market inefficiencies...")
                
                # Check validation parameters to see if row is fully constructed
                is_complete = bool(l_player and l_line and l_odds != 0)
                legs_data.append({
                    "index": i + 1, "sport": l_sport, "team": l_team, "player": l_player,
                    "market": l_market, "line": l_line, "odds": l_odds, "notes": l_notes, "complete": is_complete
                })

    with col_slip:
        st.markdown("### 🧾 Persistent Bet Slip")
        
        # Render a stylized HTML betting receipt layout
        slip_html_top = """
        <div class="bet-slip-container">
            <div style="text-align: center; margin-bottom: 15px;">
                <h4 style='margin: 0; color: #FFFFFF; font-weight: 700; letter-spacing: 1px;'>SHARPBET TICKET</h4>
                <p style='margin: 3px 0 0 0; color: #8B949E; font-size: 11px; text-transform: uppercase;'>Sportsbook Execution Ledger</p>
            </div>
        """
        st.markdown(slip_html_top, unsafe_allow_html=True)
        
        valid_odds = []
        parlay_details_str = ""
        all_legs_ready = True
        
        # Populate the live list of elements inside the ticket mockup
        for leg in legs_data:
            badge_class = "slip-complete" if leg["complete"] else "slip-incomplete"
            badge_text = "READY" if leg["complete"] else "MISSING INFO"
            
            if not leg["complete"]:
                all_legs_ready = False
            else:
                valid_odds.append(leg["odds"])
                parlay_details_str += f"[Leg {leg['index']}: {leg['player']} ({leg['team']}) - {leg['line']} {leg['market']} @ {leg['odds']:+}] "
            
            leg_row_html = f"""
            <div class="slip-leg-row">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="font-size: 13px; font-weight: 700; color: #FFFFFF;">Leg {leg['index']}: {leg['player'] if leg['player'] else 'Empty Player Entry'}</span>
                    <span class="slip-badge {badge_class}">{badge_text}</span>
                </div>
                <div style="font-size: 12px; color: #8B949E; margin-top: 2px;">
                    {leg['sport']} • {leg['team']} • {leg['line'] if leg['line'] else '---'} {leg['market']} ({leg['odds']:+})
                </div>
            </div>
            """
            st.markdown(leg_row_html, unsafe_allow_html=True)
            
        # Compute calculations dynamically based on compiled numbers
        calculated_total_odds = calculate_combined_american_odds(valid_odds) if valid_odds else +100
        
        st.markdown("<br>", unsafe_allow_html=True)
        col_slip_stake = st.number_input("Risk Stake ($)", min_value=0.0, step=10.0, value=10.0, key="slip_stake_val")
        
        est_payout, est_profit = calculate_payout(col_slip_stake, calculated_total_odds)
        
        summary_html = f"""
            <div style="background-color: #1E2532; padding: 15px; border-radius: 8px; margin-top: 15px; border: 1px solid #2A3241;">
                <div style="display: flex; justify-content: space-between; margin-bottom: 6px;">
                    <span style="font-size: 13px; color: #8B949E;">Combined Ticket Odds:</span>
                    <span style="font-size: 14px; color: #1E88E5; font-weight: 700;">{calculated_total_odds:+}</span>
                </div>
                <div style="display: flex; justify-content: space-between; margin-bottom: 6px;">
                    <span style="font-size: 13px; color: #8B949E;">Potential Profit:</span>
                    <span style="font-size: 14px; color: #4CAF50; font-weight: 700;">${est_profit:,.2f}</span>
                </div>
                <div style="display: flex; justify-content: space-between;">
                    <span style="font-size: 13px; color: #FFFFFF; font-weight: 600;">Total Return Payout:</span>
                    <span style="font-size: 15px; color: #FFFFFF; font-weight: 700;">${est_payout:,.2f}</span>
                </div>
            </div>
        </div>
        """
        st.markdown(summary_html, unsafe_allow_html=True)
        st.write("")
        
        # Order processing button sub-assembly
        classification = st.selectbox("Primary Portfolio Classification", ["Mixed", "NBA", "WNBA", "MLB"], key="slip_class")
        
        if all_legs_ready:
            if st.button("🚀 Lock & Submit Parlay Ticket", use_container_width=True, type="primary"):
                if col_slip_stake <= 0:
                    st.error("Error: Risk capital assignment must scale above $0.00.")
                else:
                    with sqlite3.connect("bet_tracker.db") as conn:
                        cursor = conn.cursor()
                        cursor.execute(
                            "INSERT INTO parlay_bets (sport, num_legs, details, total_odds, stake, status, created_at) VALUES (?, ?, ?, ?, ?, 'Pending', CURRENT_TIMESTAMP)",
                            (classification, num_legs, parlay_details_str, calculated_total_odds, col_slip_stake)
                        )
                        cursor.execute("UPDATE wallet SET budget = budget - ? WHERE id = 1", (col_slip_stake,))
                        conn.commit()
                    st.success("🎫 Slip Locked! Order transmitted to accounting ledger.")
                    st.rerun()
        else:
            st.button("❌ Leg Criteria Unfinished", disabled=True, use_container_width=True)

elif selected == "Wallet":
    st.title("🏦 Bankroll Management System")
    st.markdown("<p style='color:#8B949E;'>Advanced liquidity metrics, exposure tracking, and professional bet sizing tools.</p>", unsafe_allow_html=True)
    
    budget = wallet_df.iloc[0]['budget'] if not wallet_df.empty else 0.0
    winnings = wallet_df.iloc[0]['winnings'] if not wallet_df.empty else 0.0
    total_deposits = wallet_df.iloc[0]['total_deposits'] if not wallet_df.empty else 0.0

    total_exposure = master_df[master_df['status'] == 'Pending']['stake'].sum() if not master_df.empty else 0.0
    resolved_risked = master_df[master_df['status'] != 'Pending']['stake'].sum() if not master_df.empty else 0.0
    win_rate = (len(master_df[master_df['status'] == 'Won']) / len(master_df[master_df['status'] != 'Pending']) * 100) if not master_df.empty and len(master_df[master_df['status'] != 'Pending']) > 0 else 0.0
    roi = (winnings / resolved_risked * 100) if resolved_risked > 0 else 0.0

    true_bankroll = budget + total_exposure
    exposure_pct = (total_exposure / true_bankroll * 100) if true_bankroll > 0 else 0.0

    st.markdown("### 📊 Capital Overview")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("True Bankroll (Total Net Worth)", f"${true_bankroll:,.2f}")
    col2.metric("Available Liquidity", f"${budget:,.2f}")
    col3.metric("Total Risk Exposure", f"${total_exposure:,.2f}")
    col4.metric("All-Time Profit / Loss", f"${winnings:,.2f}", delta=f"{roi:.1f}% ROI", delta_color="normal")

    st.markdown("### 📈 Efficiency Metrics")
    col5, col6, col7 = st.columns(3)
    col5.metric("Total Lifetime Deposits", f"${total_deposits:,.2f}")
    col6.metric("Total Capital Resolved", f"${resolved_risked:,.2f}")
    col7.metric("Lifetime Win Rate", f"{win_rate:.1f}%")

    st.write(f"**Risk Exposure Threshold:** {exposure_pct:.1f}% of True Bankroll currently in play")
    st.progress(min(int(exposure_pct) / 100.0, 1.0))

    st.divider()
    st.markdown("### 📐 Professional Bet Sizing Engine")
    col_slide, col_calc1, col_calc2, col_calc3 = st.columns([2, 1, 1, 1])
    with col_slide:
        target_pct = st.slider("Select Custom Unit Size (%)", min_value=0.5, max_value=10.0, value=2.0, step=0.5)
        st.info(f"Target Unit Size: **${(true_bankroll * (target_pct / 100.0)):,.2f}**")
    for col, title, pct, color in zip([col_calc1, col_calc2, col_calc3], ["Conservative (1%)", "Standard (2%)", "Aggressive (3%)"], [0.01, 0.02, 0.03], ["#4CAF50", "#1E88E5", "#F44336"]):
        with col:
            st.markdown(f'<div style="background-color: #1E2532; padding: 15px; border-radius: 8px; border: 1px solid {color if pct==0.02 else "#2A3241"}; text-align: center;"><p style="margin: 0; font-size: 14px; color: #8B949E;">{title}</p><h3 style="margin: 5px 0 0 0; color: {color};">${(true_bankroll * pct):,.2f}</h3></div>', unsafe_allow_html=True)

    st.divider()
    st.markdown("### 📥 Capital Injection")
    col_dep, _ = st.columns(2) 
    with col_dep:
        deposit_amount = st.number_input("Deposit Amount ($):", min_value=0.0, step=50.0)
        if st.button("Process Deposit", type="primary", use_container_width=True):
            if deposit_amount > 0:
                with sqlite3.connect("bet_tracker.db") as conn:
                    cursor = conn.cursor()
                    cursor.execute("UPDATE wallet SET budget = budget + ?, total_deposits = total_deposits + ? WHERE id=1", (deposit_amount, deposit_amount))
                    conn.commit()
                st.success(f"✅ Successfully processed ${deposit_amount:,.2f} into treasury.")
                st.rerun() 

elif selected == "Analytics":
    st.title("📊 Settlement & Ledger")
    st.markdown("<p style='color:#8B949E;'>Grade pending wagers and review historical ledger by sport via interactive cards.</p>", unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["🏀 NBA Ledger", "🏀 WNBA Ledger", "⚾ MLB Ledger", "🎫 Parlay Ledger"])
    with tab1: render_analytics_ledger(df_nba, "NBA")
    with tab2: render_analytics_ledger(df_wnba, "WNBA")
    with tab3: render_analytics_ledger(df_mlb, "MLB")
    with tab4: render_analytics_ledger(df_parlays, "Parlay")

elif selected == "Statistics":
    st.title("📈 Detailed Performance Statistics")
    tab1, tab2, tab3, tab4 = st.tabs(["🏀 NBA", "🏀 WNBA", "⚾ MLB", "🎫 Parlays"])
    with tab1: render_sport_statistics("NBA", df_nba)
    with tab2: render_sport_statistics("WNBA", df_wnba)
    with tab3: render_sport_statistics("MLB", df_mlb)
    with tab4: render_sport_statistics("Parlays", df_parlays)

elif selected == "Player Rankings":
    st.title("🏆 Player Edge Rankings")
    def render_leaderboards(df, sport_name):
        if df.empty:
            st.info(f"No {sport_name} data available to rank.")
            return
        ranked_df = calculate_player_rankings(df)
        if ranked_df.empty: return
        most_profitable = ranked_df[ranked_df['Total_PnL'] > 0].sort_values(by='Total_PnL', ascending=False)
        least_profitable = ranked_df[ranked_df['Total_PnL'] < 0].sort_values(by='Total_PnL', ascending=True)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### 🟢 Top Yield Players")
            if not most_profitable.empty:
                display_most = most_profitable.copy()
                display_most.rename(columns={'player': 'Entity', 'Total_Bets': 'Volume', 'Win_Rate': 'Win %', 'Avg_Stake': 'Avg Stake', 'Total_PnL': 'Net Yield'}, inplace=True)
                st.dataframe(display_most, column_config={"Avg Stake": st.column_config.NumberColumn(format="$%.2f"), "Net Yield": st.column_config.NumberColumn(format="$%.2f"), "Win %": st.column_config.NumberColumn(format="%.1f%%")}, hide_index=True, use_container_width=True)
            else: st.markdown("<p style='color:#8B949E;'>Awaiting profitable resolutions.</p>", unsafe_allow_html=True)

        with col2:
            st.markdown("### 🔴 Capital Drainers")
            if not least_profitable.empty:
                display_least = least_profitable.copy()
                display_least.rename(columns={'player': 'Entity', 'Total_Bets': 'Volume', 'Win_Rate': 'Win %', 'Avg_Stake': 'Avg Stake', 'Total_PnL': 'Net Loss'}, inplace=True)
                st.dataframe(display_least, column_config={"Avg Stake": st.column_config.NumberColumn(format="$%.2f"), "Net Loss": st.column_config.NumberColumn(format="$%.2f"), "Win %": st.column_config.NumberColumn(format="%.1f%%")}, hide_index=True, use_container_width=True)
            else: st.markdown("<p style='color:#8B949E;'>No unprofitable entities currently.</p>", unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["🏀 NBA Edge", "🏀 WNBA Edge", "⚾ MLB Edge"])
    with tab1: render_leaderboards(df_nba, "NBA")
    with tab2: render_leaderboards(df_wnba, "WNBA")
    with tab3: render_leaderboards(df_mlb, "MLB")

elif selected == "Player Analytics":
    st.title("👤 Player Analytics & Scouting")
    st.markdown("<p style='color:#8B949E;'>Deep dive into individual player performance, profitability, and historical trends.</p>", unsafe_allow_html=True)

    player_dfs = pd.concat([df_nba, df_wnba, df_mlb], ignore_index=True) if not all(df.empty for df in [df_nba, df_wnba, df_mlb]) else pd.DataFrame()
    
    if player_dfs.empty:
        st.info("No player data available. Start placing bets!")
    else:
        player_dfs['player'] = player_dfs['player'].astype(str).str.upper().str.strip()
        player_dfs = player_dfs[player_dfs['player'] != '']
        unique_players = sorted(player_dfs['player'].unique())
        
        selected_player = st.selectbox("🔍 Search / Select Player to Generate Scouting Report", ["-- Select a Player --"] + unique_players)
        
        if selected_player and selected_player != "-- Select a Player --":
            player_df = player_dfs[player_dfs['player'] == selected_player].copy().sort_values(by='created_at')
            
            total_bets, wins, losses, pending = len(player_df), len(player_df[player_df['status'] == 'Won']), len(player_df[player_df['status'] == 'Lost']), len(player_df[player_df['status'] == 'Pending'])
            resolved = wins + losses
            win_rate = (wins / resolved * 100) if resolved > 0 else 0.0
            avg_stake = player_df['stake'].mean()
            numeric_odds = pd.to_numeric(player_df['odds'], errors='coerce').dropna()
            avg_odds = numeric_odds.mean() if not numeric_odds.empty else 0.0
            
            def get_pl(row):
                if row['status'] == 'Won':
                    try: return calculate_payout(float(row['stake']), float(row['odds']))[1]
                    except: return 0.0
                elif row['status'] == 'Lost': return -float(row['stake'])
                return 0.0
            
            player_df['PnL'] = player_df.apply(get_pl, axis=1)
            total_pnl = player_df['PnL'].sum()
            
            st.markdown(f"### 📈 {selected_player} Financial Overview")
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Total Wagers", total_bets)
            m2.metric("Record (W-L-P)", f"{wins}-{losses}-{pending}")
            m3.metric("Historical Win Rate", f"{win_rate:.1f}%")
            m4.metric("Total Lifetime Profit / Loss", f"${total_pnl:,.2f}", delta=f"${total_pnl:,.2f}", delta_color="normal")
            
            st.divider()
            m5, m6, m7, m8 = st.columns(4)
            m5.metric("Average Stake", f"${avg_stake:,.2f}")
            m6.metric("Average Odds", f"{avg_odds:+.0f}" if avg_odds > 0 else f"{avg_odds:.0f}")
            m7.metric("Total Capital Risked", f"${player_df['stake'].sum():,.2f}")
            m8.metric("Primary Sport", player_df['sport'].mode()[0] if not player_df['sport'].empty else "N/A")
            
            st.divider()
            tab1, tab2 = st.tabs(["📊 Performance Trajectory", "🧾 Full Betting Ledger"])
            
            with tab1:
                resolved_player_df = player_df[player_df['status'] != 'Pending'].copy()
                if not resolved_player_df.empty:
                    resolved_player_df['Cumulative_PnL'] = resolved_player_df['PnL'].cumsum()
                    fig = px.line(resolved_player_df, x='created_at', y='Cumulative_PnL', markers=True, title=f"Cumulative Profit/Loss Trajectory: {selected_player}", labels={'created_at': 'Date', 'Cumulative_PnL': 'Net P/L ($)'}, hover_data={'bet_type': True, 'odds': True, 'status': True, 'PnL': ':.2f'})
                    fig.update_traces(line_color='#4CAF50' if resolved_player_df['Cumulative_PnL'].iloc[-1] >= 0 else '#F44336')
                    fig.update_layout(template="plotly_dark", plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#8B949E'), margin=dict(l=20, r=20, t=40, b=20))
                    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='#2A3241')
                    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='#2A3241')
                    st.plotly_chart(fig, use_container_width=True)
                else: st.info(f"No resolved bets available to chart performance for {selected_player}.")
                    
            with tab2:
                display_df = player_df.sort_values(by='created_at', ascending=False)
                display_bet_grid(display_df, show_management=True)

elif selected == "Visualizations":
    st.title("📈 Advanced Analytics Visualizations")
    if master_df.empty:
        st.info("No betting data available to visualize. Start placing bets!")
    else:
        master_df['created_at'] = pd.to_datetime(master_df['created_at'])
        st.markdown("### 📅 Date Range Filter")
        col1, col2 = st.columns(2)
        min_date, max_date = master_df['created_at'].min().date(), master_df['created_at'].max().date()
        
        with col1: start_date = st.date_input("Start Boundary", min_date, min_value=min_date, max_value=max_date)
        with col2: end_date = st.date_input("End Boundary", max_date, min_value=min_date, max_value=max_date)
            
        filtered_bets = master_df[(master_df['created_at'].dt.date >= start_date) & (master_df['created_at'].dt.date <= end_date)].copy()
        
        if filtered_bets.empty: st.warning("No bets found in the selected date range.")
        else:
            filtered_bets = filtered_bets.sort_values('created_at')
            def get_actual_pl(row):
                if row['status'] == 'Won':
                    try: return calculate_payout(float(row['stake']), float(row['odds']))[1]
                    except: return 0.0
                elif row['status'] == 'Lost': return -float(row['stake'])
                return 0.0
            
            filtered_bets['PnL'] = filtered_bets.apply(get_actual_pl, axis=1)
            resolved_bets = filtered_bets[filtered_bets['status'] != 'Pending'].copy()
            
            if not resolved_bets.empty:
                resolved_bets['Cumulative_PnL'] = resolved_bets['PnL'].cumsum()
                base_bankroll = (wallet_df.iloc[0]['budget'] if not wallet_df.empty else 0.0) - master_df.apply(get_actual_pl, axis=1).sum() 
                resolved_bets['Bankroll'] = base_bankroll + resolved_bets['Cumulative_PnL']

                st.divider()
                col_chart1, col_chart2 = st.columns(2)
                chart_layout = dict(template="plotly_dark", plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#8B949E'), margin=dict(l=20, r=20, t=30, b=20))

                with col_chart1:
                    st.markdown("### 💵 Cumulative Profit/Loss")
                    fig_pnl = px.line(resolved_bets, x='created_at', y='Cumulative_PnL', markers=True, labels={'created_at': 'Date', 'Cumulative_PnL': 'Net P/L ($)'}, hover_data={'sport': True, 'player': True, 'status': True, 'PnL': ':.2f'})
                    fig_pnl.update_traces(line_color='#4CAF50' if resolved_bets['Cumulative_PnL'].iloc[-1] >= 0 else '#F44336')
                    fig_pnl.update_layout(**chart_layout)
                    fig_pnl.update_xaxes(showgrid=True, gridwidth=1, gridcolor='#2A3241')
                    fig_pnl.update_yaxes(showgrid=True, gridwidth=1, gridcolor='#2A3241')
                    st.plotly_chart(fig_pnl, use_container_width=True)

                with col_chart2:
                    st.markdown("### 🏦 Bankroll Trajectory")
                    fig_bankroll = px.area(resolved_bets, x='created_at', y='Bankroll', labels={'created_at': 'Date', 'Bankroll': 'Liquidity ($)'})
                    fig_bankroll.update_traces(line_color='#1E88E5', fillcolor='rgba(30, 136, 229, 0.2)')
                    fig_bankroll.update_layout(**chart_layout)
                    fig_bankroll.update_xaxes(showgrid=True, gridwidth=1, gridcolor='#2A3241')
                    fig_bankroll.update_yaxes(showgrid=True, gridwidth=1, gridcolor='#2A3241')
                    st.plotly_chart(fig_bankroll, use_container_width=True)
            
            st.divider()
            col_chart3, col_chart4 = st.columns(2)

            with col_chart3:
                st.markdown("### 📊 Daily Settlement Trends")
                if not resolved_bets.empty:
                    resolved_bets['DateOnly'] = resolved_bets['created_at'].dt.date
                    fig_trend = px.bar(resolved_bets.groupby(['DateOnly', 'status']).size().reset_index(name='Count'), x='DateOnly', y='Count', color='status', barmode='group', labels={'DateOnly': 'Date', 'Count': 'Volume'}, color_discrete_map={'Won': '#4CAF50', 'Lost': '#F44336'})
                    fig_trend.update_layout(**chart_layout)
                    fig_trend.update_xaxes(showgrid=False)
                    fig_trend.update_yaxes(showgrid=True, gridwidth=1, gridcolor='#2A3241')
                    st.plotly_chart(fig_trend, use_container_width=True)

            with col_chart4:
                st.markdown("### 🥧 Capital Allocation")
                fig_pie = px.pie(filtered_bets, names='sport', values='stake', hole=0.5, color_discrete_sequence=['#1E88E5', '#4CAF50', '#FFC107', '#9C27B0'])
                fig_pie.update_traces(textposition='inside', textinfo='percent+label', marker=dict(line=dict(color='#0B0E14', width=2)))
                fig_pie.update_layout(**chart_layout)
                st.plotly_chart(fig_pie, use_container_width=True)