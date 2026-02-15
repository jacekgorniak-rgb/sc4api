# 📊 BTC Tracker avec Web Scraping

**Version avec scraping des pages web** pour récupérer les prix BTC des 4 exchanges.

---

## 🎯 Comment ça marche

### Backend Python (Vercel Serverless)

`/api/scrape` → Scrape les 4 sites web et extrait les prix BTC :

1. **Variational** : API REST (rapide, fiable)
2. **Extended** : Scraping HTML de `app.extended.exchange/perp/BTC-USD`
3. **Nado** : Scraping HTML de `www.nado.xyz`
4. **01.xyz** : Scraping HTML de `01.xyz/trade?market=BTCUSD`

### Frontend

Dashboard qui appelle `/api/scrape` toutes les 10 secondes et affiche :
- 4 cartes de prix
- Graphique temps réel
- 6 paires de spreads

---

## 🚀 Déploiement

### Structure requise

```
btc-scraper/
├── api/
│   └── scrape.py       ← API de scraping
├── index.html          ← Dashboard
├── requirements.txt    ← Dépendances Python
└── vercel.json         ← Config Vercel
```

### Via GitHub + Vercel

1. Uploadez **TOUT le contenu** du dossier `btc-scraper/` sur GitHub
2. Connectez le repo à Vercel
3. Deploy automatique

### Via CLI

```cmd
cd btc-scraper
vercel --prod
```

---

## ⚠️ Limites du scraping

### Avantages
✅ Contourne le CORS  
✅ Pas besoin d'API keys  
✅ Fonctionne même si l'API est bloquée  

### Inconvénients
❌ **Plus lent** (10s de refresh au lieu de 3s)  
❌ **Fragile** : si le site change son HTML, le scraper casse  
❌ **Peut être bloqué** par les sites (détection de bot)  
❌ **Consomme plus de ressources** Vercel  

---

## 🧪 Tester l'API

Une fois déployé, testez directement :
```
https://votre-site.vercel.app/api/scrape
```

Vous devriez voir :
```json
{
  "ok": true,
  "success_count": 2,
  "prices": {
    "variational": {"price": 68920.5, "success": true, "method": "api"},
    "extended": {"price": 68915.2, "success": true, "method": "scraping"},
    "nado": {"success": false, "error": "Price not found"},
    "zeroOne": {"price": 68918.0, "success": true, "method": "scraping"}
  }
}
```

---

## 🔧 Améliorer la précision du scraping

Si un site ne retourne pas de prix, ouvrez le site dans votre navigateur et :

1. **F12** → **Inspecteur**
2. Trouvez l'élément HTML qui contient le prix BTC
3. Notez la classe CSS ou l'ID
4. Modifiez `api/scrape.py` pour cibler cet élément précisément :

```python
# Au lieu de chercher dans tout le texte :
text = soup.get_text()

# Chercher dans un élément spécifique :
price_element = soup.find('div', class_='price-display')
if price_element:
    price_text = price_element.get_text()
```

---

## 💡 Alternative si le scraping échoue

Si trop de sites bloquent le scraping, vous pouvez :
1. Utiliser un service de scraping tiers (ScrapingBee, ScraperAPI)
2. Déployer un serveur Puppeteer (navigateur headless)
3. Contacter les exchanges pour avoir accès à leurs APIs

---

## 📊 Performance attendue

- **Variational** : ✅ 100% de réussite (API)
- **Extended** : ⚠️ 50-80% (scraping)
- **Nado** : ⚠️ 50-80% (scraping)
- **01.xyz** : ⚠️ 30-60% (scraping + site complexe)

Le scraping web n'est jamais 100% fiable, mais c'est la seule solution sans accès API.
