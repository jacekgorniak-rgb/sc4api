"""
API Scraper Vercel — Récupère les prix BTC en scrapant les pages web
Extended, Nado, Variational, 01.xyz
"""

import json
import re
from http.server import BaseHTTPRequestHandler

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    pass  # Vercel installe depuis requirements.txt


# ══════════════════════════════════════════════════════════════════════════════
#  SCRAPERS
# ══════════════════════════════════════════════════════════════════════════════

def scrape_variational():
    """Variational - API REST (fonctionne)"""
    try:
        resp = requests.get(
            "https://omni-client-api.prod.ap-northeast-1.variational.io/metadata/stats",
            timeout=10
        )
        resp.raise_for_status()
        data = resp.json()
        
        for listing in data.get("listings", []):
            if listing.get("ticker") == "BTC":
                return {
                    "price": float(listing.get("mark_price", 0)),
                    "source": "variational",
                    "method": "api",
                    "success": True
                }
        
        return {"success": False, "error": "BTC not found", "source": "variational"}
    
    except Exception as e:
        return {"success": False, "error": str(e), "source": "variational"}


def scrape_extended():
    """Extended - API publique officielle (bid + ask)"""
    try:
        # API publique Starknet Extended
        resp = requests.get(
            "https://api.starknet.extended.exchange/api/v1/info/markets/BTC-USD/stats",
            timeout=10
        )
        resp.raise_for_status()
        data = resp.json()
        
        # Vérifier le statut
        if data.get("status") != "OK":
            return {
                "success": False,
                "error": "API returned non-OK status",
                "source": "extended"
            }
        
        # Extraire bid et ask
        stats = data.get("data", {})
        bid_price = stats.get("bidPrice")
        ask_price = stats.get("askPrice")
        
        if bid_price and ask_price:
            return {
                "bid": float(bid_price),
                "ask": float(ask_price),
                "source": "extended",
                "method": "api",
                "success": True
            }
        
        return {
            "success": False,
            "error": "bidPrice or askPrice not found in response",
            "source": "extended"
        }
    
    except Exception as e:
        return {"success": False, "error": str(e), "source": "extended"}


def scrape_nado():
    """Nado - Gateway API publique"""
    try:
        # Gateway API de Nado
        # Endpoint: GET https://gateway.nado.xyz/v1/query
        # Query type: market_prices
        
        resp = requests.get(
            "https://gateway.nado.xyz/v1/query",
            params={
                "type": "market_prices",
                "product_id": "2"  # 2 = BTC-PERP (à vérifier)
            },
            timeout=10
        )
        resp.raise_for_status()
        data = resp.json()
        
        if data.get("status") == "success":
            market_data = data.get("data", {})
            
            # Chercher le prix dans la réponse
            # Les prix sont en x18 (multiplié par 10^18)
            oracle_price_x18 = market_data.get("oracle_price_x18")
            mark_price_x18 = market_data.get("mark_price_x18")
            
            # Essayer oracle_price en premier, sinon mark_price
            price_x18 = oracle_price_x18 or mark_price_x18
            
            if price_x18:
                # Diviser par 10^18 pour obtenir le prix réel
                price = float(price_x18) / (10 ** 18)
                
                return {
                    "price": price,
                    "source": "nado",
                    "method": "gateway_api",
                    "success": True
                }
        
        return {
            "success": False,
            "error": "Price not found in Gateway API response",
            "source": "nado",
            "debug": data
        }
    
    except Exception as e:
        return {"success": False, "error": str(e), "source": "nado"}


def scrape_zero_one():
    """01.xyz - Approximation (API locale uniquement)"""
    # 01.xyz nécessite une connexion locale (pas d'API publique)
    # On retourne une approximation
    return {
        "success": False,
        "error": "Local API only - using fallback estimation",
        "source": "01.xyz",
        "method": "unavailable"
    }


# ══════════════════════════════════════════════════════════════════════════════
#  VERCEL HANDLER
# ══════════════════════════════════════════════════════════════════════════════

class handler(BaseHTTPRequestHandler):
    
    def do_GET(self):
        """Endpoint GET /api/scrape - Retourne les 4 prix scrapés"""
        
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "s-maxage=5, stale-while-revalidate=10")
        self.end_headers()
        
        # Scraper tous les sites
        results = {
            "variational": scrape_variational(),
            "extended": scrape_extended(),
            "nado": scrape_nado(),
            "zeroOne": scrape_zero_one(),
        }
        
        # Compter succès
        success_count = sum(1 for r in results.values() if r.get("success"))
        
        response = {
            "ok": True,
            "timestamp": self.date_time_string(),
            "success_count": success_count,
            "total": 4,
            "prices": results
        }
        
        self.wfile.write(json.dumps(response, indent=2).encode())
    
    
    def do_OPTIONS(self):
        """Handle CORS preflight"""
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
