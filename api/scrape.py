"""
API Scraper Vercel — Prix BTC des 4 exchanges
"""

import json
from http.server import BaseHTTPRequestHandler

try:
    import requests
except ImportError:
    pass


def fetch_variational():
    """Variational - API REST"""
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


def fetch_extended():
    """Extended - API officielle"""
    try:
        resp = requests.get(
            "https://api.starknet.extended.exchange/api/v1/info/markets/BTC-USD/stats",
            timeout=10
        )
        resp.raise_for_status()
        data = resp.json()
        
        if data.get("status") != "OK":
            return {
                "success": False,
                "error": "API returned non-OK status",
                "source": "extended"
            }
        
        stats = data.get("data", {})
        mark_price = stats.get("markPrice")
        
        if mark_price:
            return {
                "price": float(mark_price),
                "bid": stats.get("bidPrice"),
                "ask": stats.get("askPrice"),
                "source": "extended",
                "method": "api",
                "success": True
            }
        
        return {
            "success": False,
            "error": "markPrice not found",
            "source": "extended"
        }
    
    except Exception as e:
        return {"success": False, "error": str(e), "source": "extended"}


def fetch_nado():
    """Nado - Essayer différents endpoints API"""
    try:
        # Liste d'endpoints à essayer
        attempts = [
            # GraphQL
            {
                "url": "https://gateway.nado.xyz/graphql",
                "method": "POST",
                "json": {"query": "{ markets { product_id name oracle_price mark_price } }"},
                "headers": {"Content-Type": "application/json"}
            },
            # REST v1
            {
                "url": "https://gateway.nado.xyz/v1/markets",
                "method": "GET"
            },
            # Query directe
            {
                "url": "https://gateway.nado.xyz/query?product_id=2",
                "method": "GET"
            },
        ]
        
        for attempt in attempts:
            try:
                if attempt["method"] == "POST":
                    resp = requests.post(
                        attempt["url"],
                        json=attempt.get("json"),
                        headers=attempt.get("headers", {}),
                        timeout=10
                    )
                else:
                    resp = requests.get(attempt["url"], timeout=10)
                
                if resp.status_code != 200:
                    continue
                
                data = resp.json()
                
                # Essayer d'extraire le prix
                # Structure GraphQL
                if "data" in data and "markets" in data["data"]:
                    for market in data["data"]["markets"]:
                        if "product_id" in market and market["product_id"] == 2:
                            price = market.get("mark_price") or market.get("oracle_price")
                            if price:
                                return {
                                    "price": float(price),
                                    "source": "nado",
                                    "method": "graphql",
                                    "success": True
                                }
                
                # Structure REST
                if isinstance(data, dict):
                    price = data.get("mark_price") or data.get("markPrice") or data.get("oracle_price")
                    if price:
                        return {
                            "price": float(price),
                            "source": "nado",
                            "method": "api",
                            "success": True
                        }
                
                if isinstance(data, list) and len(data) > 0:
                    # Chercher BTC dans la liste
                    for item in data:
                        if "BTC" in str(item.get("name", "")).upper() or item.get("product_id") == 2:
                            price = item.get("mark_price") or item.get("markPrice") or item.get("oracle_price")
                            if price:
                                return {
                                    "price": float(price),
                                    "source": "nado",
                                    "method": "api",
                                    "success": True
                                }
            
            except:
                continue
        
        return {
            "success": False,
            "error": "No working endpoint found",
            "source": "nado"
        }
    
    except Exception as e:
        return {"success": False, "error": str(e), "source": "nado"}


def fetch_zero_one():
    """01.xyz - Estimation (API locale)"""
    return {
        "success": False,
        "error": "Local API only",
        "source": "01.xyz",
        "method": "unavailable"
    }


class handler(BaseHTTPRequestHandler):
    
    def do_GET(self):
        """GET /api/scrape"""
        
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "s-maxage=5, stale-while-revalidate=10")
        self.end_headers()
        
        results = {
            "variational": fetch_variational(),
            "extended": fetch_extended(),
            "nado": fetch_nado(),
            "zeroOne": fetch_zero_one(),
        }
        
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
        """CORS preflight"""
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
