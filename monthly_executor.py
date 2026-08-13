import yfinance as yf
import requests
import time

API_KEY = 'INSERISCI_QUI_LA_TUA_API_KEY'
SECRET_KEY = 'INSERISCI_QUI_LA_TUA_SECRET_KEY'
BASE_URL = 'https://paper-api.alpaca.markets'

HEADERS = {
    "APCA-API-KEY-ID": API_KEY,
    "APCA-API-SECRET-KEY": SECRET_KEY
}

# --- 2. DEFINIZIONE UNIVERSO ---
tickers = ["AAPL", "MSFT", "NVDA", "GOOGL", "AMZN", "META", "TSLA", "NFLX", "AVGO", "TSM"]

def esegui_ribilanciamento():
    print("Avvio scansione mercato (Metodo REST Diretto)...")
    
    # --- 3. CALCOLO MOMENTUM (Ultimi 60 giorni) ---
    data = yf.download(tickers, period="4mo", interval="1d")["Close"]
    momentum_60 = data.pct_change(periods=60).iloc[-1].dropna()
    
    # --- 4. SELEZIONE E FILTRO RISCHIO ---
    classifica = momentum_60.sort_values(ascending=False)
    top_3 = classifica[classifica > 0].head(3).index.tolist()
    
    print(f"Top 3 del mese selezionati: {top_3}")
    
    # --- 5. ESECUZIONE SU ALPACA ---
    print("Chiusura vecchie posizioni...")
    requests.delete(f"{BASE_URL}/v2/positions", headers=HEADERS)
    time.sleep(3) # Pausa per permettere ai server di elaborare
    
    if not top_3:
        print("Nessun titolo ha momentum positivo. Resto in CASH.")
        return

    # Ottieni il saldo del conto
    account_resp = requests.get(f"{BASE_URL}/v2/account", headers=HEADERS).json()
    
    if 'equity' not in account_resp:
        print(f"Errore di connessione ad Alpaca: {account_resp}")
        print("Assicurati di aver incollato correttamente le tue API Key!")
        return
        
    equity = float(account_resp['equity'])
    budget_per_titolo = equity / len(top_3)
    
    print(f"Capitale totale: ${equity:.2f}. Acquisto ${budget_per_titolo:.2f} per ogni titolo.")
    
    # Invia gli ordini di acquisto frazionato
    for ticker in top_3:
        order_data = {
            "symbol": ticker,
            "notional": str(round(budget_per_titolo, 2)),
            "side": "buy",
            "type": "market",
            "time_in_force": "day"
        }
        res = requests.post(f"{BASE_URL}/v2/orders", json=order_data, headers=HEADERS)
        
        if res.status_code in [200, 201]:
            print(f"✅ Ordine Inviato: COMPRATO {ticker}")
        else:
            print(f"❌ Errore su {ticker}: {res.json()}")
            
    print("Ribilanciamento mensile completato con successo!")

if __name__ == "__main__":
    esegui_ribilanciamento()
